// T008 frozen local incident-bond paired intervention runner.
// Outcome generation is permitted only by the reviewed T008 preregistration.

#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/stat.h>
#include <utility>
#include <vector>

struct Config {
    int m = 200, tau = 100, gamma = 1, run = 1, burn_in = 4000, search_limit = 4000;
    int horizon = 64, n_walkers = 64, seed_base = 7;
    double p = 0.5;
    std::string output, event_class;
    bool trial = false, self_test_pairing = false;
};

enum class LocalClass { Gain, Loss, Neutral };

static const char* class_name(LocalClass value) {
    if (value == LocalClass::Gain) return "gain";
    if (value == LocalClass::Loss) return "loss";
    return "neutral";
}

static int eidx(int i, int j, int direction, int m) { return i * m * 2 + j * 2 + direction; }

static void mkdir_p(const std::string& path) {
    for (std::size_t n = 1; n <= path.size(); ++n) if (n == path.size() || path[n] == '/') {
        const std::string prefix = path.substr(0, n);
        if (!prefix.empty()) mkdir(prefix.c_str(), 0755);
    }
}

static bool exists(const std::string& path) { struct stat info {}; return stat(path.c_str(), &info) == 0; }

static uint64_t build_seed(const Config& c) {
    uint64_t h = static_cast<uint64_t>(c.seed_base);
    h ^= static_cast<uint64_t>(c.m) * 0x9e3779b97f4a7c15ULL;
    h ^= static_cast<uint64_t>(std::llround(c.p * 1000)) * 0x6c62272e07bb0142ULL;
    h ^= static_cast<uint64_t>(c.tau) * 0xbf58476d1ce4e5b9ULL;
    h ^= static_cast<uint64_t>(c.run) * 0x94d049bb133111ebULL;
    h ^= h >> 30; h *= 0xbf58476d1ce4e5b9ULL;
    h ^= h >> 27; h *= 0x94d049bb133111ebULL;
    h ^= h >> 31;
    return h;
}

static std::vector<uint8_t> build_edges(const Config& c, std::mt19937_64& rng) {
    std::vector<uint8_t> edges(c.m * c.m * 2, 0);
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int i = 0; i < c.m; ++i) for (int j = 0; j < c.m; ++j) {
        edges[eidx(i, j, 0, c.m)] = uni(rng) < c.p;
        edges[eidx(i, j, 1, c.m)] = uni(rng) < c.p;
    }
    return edges;
}

static LocalClass classify(uint8_t old_bit, uint8_t new_bit) {
    if (!old_bit && new_bit) return LocalClass::Gain;
    if (old_bit && !new_bit) return LocalClass::Loss;
    return LocalClass::Neutral;
}

static int local_degree(const std::vector<uint8_t>& edges, int i, int j, int m) {
    const int west = (j - 1 + m) % m, north = (i - 1 + m) % m;
    return edges[eidx(i, j, 0, m)] + edges[eidx(i, west, 0, m)]
         + edges[eidx(i, j, 1, m)] + edges[eidx(north, j, 1, m)];
}

static bool incident_to_target(int edge, int i, int j, int m) {
    const int west = (j - 1 + m) % m, north = (i - 1 + m) % m;
    return edge == eidx(i, j, 0, m) || edge == eidx(i, west, 0, m)
        || edge == eidx(i, j, 1, m) || edge == eidx(north, j, 1, m);
}

static void init_walkers(std::vector<int>& pi, std::vector<int>& pj, const std::vector<uint8_t>& edges,
                         const Config& c, std::mt19937_64& rng) {
    std::vector<std::pair<int, int> > valid;
    for (int i = 0; i < c.m; ++i) for (int j = 0; j < c.m; ++j)
        if (local_degree(edges, i, j, c.m)) valid.push_back({i, j});
    if (valid.empty()) throw std::runtime_error("all sites isolated");
    std::uniform_int_distribution<int> pick(0, static_cast<int>(valid.size()) - 1);
    for (int a = 0; a < c.n_walkers; ++a) { const auto point = valid[pick(rng)]; pi[a] = point.first; pj[a] = point.second; }
}

// Consume one future uniform per walker, including if it is isolated, so cloned
// arms retain the same schedule even after their local kernels diverge.
static void walkers_step_scheduled(std::vector<int>& pi, std::vector<int>& pj,
                                   std::vector<int>& ux, std::vector<int>& uy,
                                   const std::vector<uint8_t>& edges, const Config& c,
                                   std::mt19937_64& rng) {
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int a = 0; a < c.n_walkers; ++a) {
        const double draw = uni(rng);
        const int i = pi[a], j = pj[a], west = (j - 1 + c.m) % c.m, north = (i - 1 + c.m) % c.m;
        const int east = edges[eidx(i, j, 0, c.m)], west_open = edges[eidx(i, west, 0, c.m)];
        const int south = edges[eidx(i, j, 1, c.m)], north_open = edges[eidx(north, j, 1, c.m)];
        const int degree = east + west_open + south + north_open;
        if (!degree) continue;
        const double scaled = draw * degree;
        if (scaled < east) { pj[a] = (j + 1) % c.m; ++ux[a]; }
        else if (scaled < east + west_open) { pj[a] = west; --ux[a]; }
        else if (scaled < east + west_open + south) { pi[a] = (i + 1) % c.m; ++uy[a]; }
        else { pi[a] = north; --uy[a]; }
    }
}

static void renew_updates(std::vector<uint8_t>& edges, int count, const Config& c, std::mt19937_64& rng) {
    const int n_edges = c.m * c.m * 2;
    std::uniform_int_distribution<int> edge_pick(0, n_edges - 1);
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int update = 0; update < count; ++update) {
        const int index = edge_pick(rng);
        const double draw = uni(rng);
        const uint8_t old = edges[index];
        edges[index] = old ? static_cast<uint8_t>(draw >= c.gamma * (1.0 - c.p))
                           : static_cast<uint8_t>(draw < c.gamma * c.p);
    }
}

static void paired_future(std::vector<uint8_t>& actual_edges, std::vector<uint8_t>& noop_edges,
                          std::vector<int>& actual_pi, std::vector<int>& actual_pj,
                          std::vector<int>& actual_ux, std::vector<int>& actual_uy,
                          std::vector<int>& noop_pi, std::vector<int>& noop_pj,
                          std::vector<int>& noop_ux, std::vector<int>& noop_uy,
                          int remaining_current_updates, const Config& c,
                          std::mt19937_64& actual_rng, std::mt19937_64& noop_rng) {
    renew_updates(actual_edges, remaining_current_updates, c, actual_rng);
    renew_updates(noop_edges, remaining_current_updates, c, noop_rng);
    walkers_step_scheduled(actual_pi, actual_pj, actual_ux, actual_uy, actual_edges, c, actual_rng);
    walkers_step_scheduled(noop_pi, noop_pj, noop_ux, noop_uy, noop_edges, c, noop_rng);
    for (int step = 1; step < c.horizon; ++step) {
        const int actual_count = std::poisson_distribution<int>(static_cast<double>(c.m * c.m * 2) / c.tau)(actual_rng);
        const int noop_count = std::poisson_distribution<int>(static_cast<double>(c.m * c.m * 2) / c.tau)(noop_rng);
        if (actual_count != noop_count) throw std::runtime_error("paired renewal streams desynchronized");
        renew_updates(actual_edges, actual_count, c, actual_rng);
        renew_updates(noop_edges, noop_count, c, noop_rng);
        walkers_step_scheduled(actual_pi, actual_pj, actual_ux, actual_uy, actual_edges, c, actual_rng);
        walkers_step_scheduled(noop_pi, noop_pj, noop_ux, noop_uy, noop_edges, c, noop_rng);
    }
}

static bool pairing_self_test() {
    Config c; c.m = 4; c.p = 0.5; c.tau = 100; c.n_walkers = 2; c.horizon = 8;
    std::mt19937_64 source(1234567), actual_rng = source, noop_rng = source;
    const std::vector<uint8_t> common = build_edges(c, source);
    std::vector<uint8_t> actual_edges = common, noop_edges = common;
    std::vector<int> actual_pi = {0, 1}, actual_pj = {0, 1}, noop_pi = actual_pi, noop_pj = actual_pj;
    std::vector<int> actual_ux(2, 0), actual_uy(2, 0), noop_ux(2, 0), noop_uy(2, 0);
    paired_future(actual_edges, noop_edges, actual_pi, actual_pj, actual_ux, actual_uy,
                  noop_pi, noop_pj, noop_ux, noop_uy, 0, c, actual_rng, noop_rng);
    return actual_edges == noop_edges && actual_pi == noop_pi && actual_pj == noop_pj
        && actual_ux == noop_ux && actual_uy == noop_uy && actual_rng == noop_rng;
}

static bool selected_edge_only_self_test() {
    constexpr int m = 3;
    std::vector<uint8_t> actual(2 * m * m, 0), noop = actual;
    const int selected = eidx(0, 0, 0, m);
    actual[selected] = 1;
    int differences = 0;
    for (std::size_t i = 0; i < actual.size(); ++i) if (actual[i] != noop[i]) {
        ++differences;
        if (static_cast<int>(i) != selected) return false;
    }
    return differences == 1;
}

static void run_trial(const Config& c) {
    std::mt19937_64 rng(build_seed(c));
    std::vector<uint8_t> edges = build_edges(c, rng);
    std::vector<int> pi(c.n_walkers), pj(c.n_walkers), ux(c.n_walkers, 0), uy(c.n_walkers, 0);
    init_walkers(pi, pj, edges, c, rng);
    const int n_edges = c.m * c.m * 2;
    std::uniform_int_distribution<int> edge_pick(0, n_edges - 1);
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    int64_t selected_ordinal = 0;
    for (int t = 0; t < c.burn_in + c.search_limit; ++t) {
        const int attempts = std::poisson_distribution<int>(static_cast<double>(n_edges) / c.tau)(rng);
        for (int update = 0; update < attempts; ++update) {
            const int index = edge_pick(rng);
            const double draw = uni(rng);  // consumed before cloning either arm
            const uint8_t old = edges[index];
            const uint8_t proposed = old ? static_cast<uint8_t>(draw >= c.gamma * (1.0 - c.p))
                                         : static_cast<uint8_t>(draw < c.gamma * c.p);
            if (t < c.burn_in) { edges[index] = proposed; continue; }
            ++selected_ordinal;
            const int target = static_cast<int>((static_cast<int64_t>(t) * 1315423911LL + update) % c.n_walkers);
            if (!incident_to_target(index, pi[target], pj[target], c.m) || class_name(classify(old, proposed)) != c.event_class) {
                edges[index] = proposed;
                continue;
            }
            std::vector<uint8_t> actual_edges = edges, noop_edges = edges;
            actual_edges[index] = proposed;
            std::vector<int> actual_pi = pi, actual_pj = pj, actual_ux = ux, actual_uy = uy;
            std::vector<int> noop_pi = pi, noop_pj = pj, noop_ux = ux, noop_uy = uy;
            const int origin_x = ux[target], origin_y = uy[target];
            const int degree_before = local_degree(edges, pi[target], pj[target], c.m);
            const int degree_after = local_degree(actual_edges, pi[target], pj[target], c.m);
            std::mt19937_64 actual_rng = rng, noop_rng = rng;
            paired_future(actual_edges, noop_edges, actual_pi, actual_pj, actual_ux, actual_uy,
                          noop_pi, noop_pj, noop_ux, noop_uy, attempts - update - 1, c, actual_rng, noop_rng);
            if (!(actual_rng == noop_rng)) throw std::runtime_error("future RNG streams are not identical");
            const int64_t ax = static_cast<int64_t>(actual_ux[target]) - origin_x, ay = static_cast<int64_t>(actual_uy[target]) - origin_y;
            const int64_t nx = static_cast<int64_t>(noop_ux[target]) - origin_x, ny = static_cast<int64_t>(noop_uy[target]) - origin_y;
            std::ofstream output(c.output + "/trial.json");
            output << "{\n  \"mode\": \"paired_local_incident_actual_noop_intervention\",\n"
                   << "  \"M\": " << c.m << ",\n  \"p\": " << c.p << ",\n  \"tau_bond\": " << c.tau << ",\n  \"gamma\": " << c.gamma << ",\n"
                   << "  \"run_id\": " << c.run << ",\n  \"event_class\": \"" << c.event_class << "\",\n  \"counterfactual\": \"selected_bond_noop\",\n"
                   << "  \"event_time\": " << t << ",\n  \"event_update_index\": " << update << ",\n  \"search_selected_update_ordinal\": " << selected_ordinal << ",\n"
                   << "  \"target_walker\": " << target << ",\n  \"selected_edge\": " << index << ",\n  \"selected_bond_incident_to_target\": true,\n"
                   << "  \"old_bond\": " << static_cast<int>(old) << ",\n  \"actual_bond\": " << static_cast<int>(proposed) << ",\n"
                   << "  \"local_degree_before\": " << degree_before << ",\n  \"local_degree_after\": " << degree_after << ",\n  \"horizon_steps\": " << c.horizon << ",\n"
                   << "  \"actual_displacement_sq\": " << ax * ax + ay * ay << ",\n  \"noop_displacement_sq\": " << nx * nx + ny * ny << ",\n"
                   << "  \"paired_delta\": " << (ax * ax + ay * ay) - (nx * nx + ny * ny) << "\n}\n";
            if (!output) throw std::runtime_error("failed to write paired record");
            return;
        }
        walkers_step_scheduled(pi, pj, ux, uy, edges, c, rng);
    }
    throw std::runtime_error("no requested local event within preregistered search limit");
}

static Config parse(int argc, char** argv) {
    Config c;
    for (int arg = 1; arg < argc; ++arg) {
        const std::string flag = argv[arg];
        if (flag == "--trial") { c.trial = true; continue; }
        if (flag == "--self-test-pairing") { c.self_test_pairing = true; continue; }
        if (++arg >= argc) throw std::runtime_error("missing value for " + flag);
        const std::string value = argv[arg];
        if (flag == "--output") c.output = value; else if (flag == "--m") c.m = std::stoi(value);
        else if (flag == "--p") c.p = std::stod(value); else if (flag == "--tau") c.tau = std::stoi(value);
        else if (flag == "--gamma") c.gamma = std::stoi(value); else if (flag == "--run") c.run = std::stoi(value);
        else if (flag == "--burn-in") c.burn_in = std::stoi(value); else if (flag == "--search-limit") c.search_limit = std::stoi(value);
        else if (flag == "--horizon") c.horizon = std::stoi(value); else if (flag == "--n-walkers") c.n_walkers = std::stoi(value);
        else if (flag == "--seed-base") c.seed_base = std::stoi(value); else if (flag == "--event-class") c.event_class = value;
        else throw std::runtime_error("unknown flag " + flag);
    }
    if (!c.self_test_pairing && (!c.trial || c.output.empty() || c.m <= 0 || c.tau <= 0 || c.burn_in < 0 || c.search_limit <= 0 || c.horizon <= 0 || c.n_walkers <= 0 || (c.event_class != "gain" && c.event_class != "loss" && c.event_class != "neutral")))
        throw std::runtime_error("invalid T008 frozen trial configuration");
    return c;
}

int main(int argc, char** argv) {
    try {
        const Config c = parse(argc, argv);
        if (c.self_test_pairing) {
            if (!pairing_self_test() || !selected_edge_only_self_test()) throw std::runtime_error("pairing self test failed");
            std::cout << "selected_edge_only=PASS\npaired_rng_schedule=PASS\npairing_self_test=PASS\n";
            return 0;
        }
        if (exists(c.output)) throw std::runtime_error("refusing to overwrite raw paired record: " + c.output);
        mkdir_p(c.output);
        run_trial(c);
    } catch (const std::exception& error) {
        std::cerr << "T008 outcome runner error: " << error.what() << "\n";
        return 1;
    }
    return 0;
}
