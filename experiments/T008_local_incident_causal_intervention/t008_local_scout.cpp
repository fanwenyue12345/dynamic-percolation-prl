// Outcome-blind T008 local incident-bond feasibility scout.
// It deliberately has no paired arms, displacement arrays, or trajectory output.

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
    int m = 200, tau = 100, gamma = 1, run = 1, burn_in = 4000, steps = 4000;
    int n_walkers = 64, seed_base = 7;
    double p = 0.5;
    bool scout = false, self_test = false;
    std::string output;
};

enum class LocalClass { Gain, Loss, Neutral };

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

static LocalClass classify_incident(uint8_t old_bit, uint8_t new_bit) {
    if (!old_bit && new_bit) return LocalClass::Gain;
    if (old_bit && !new_bit) return LocalClass::Loss;
    return LocalClass::Neutral;
}

static bool classifier_self_test() {
    return classify_incident(0, 1) == LocalClass::Gain
        && classify_incident(1, 0) == LocalClass::Loss
        && classify_incident(0, 0) == LocalClass::Neutral
        && classify_incident(1, 1) == LocalClass::Neutral;
}

static void init_walkers(std::vector<int>& pi, std::vector<int>& pj, const std::vector<uint8_t>& edges,
                         const Config& c, std::mt19937_64& rng) {
    std::vector<std::pair<int, int> > valid;
    for (int i = 0; i < c.m; ++i) for (int j = 0; j < c.m; ++j) {
        const int west = (j - 1 + c.m) % c.m, north = (i - 1 + c.m) % c.m;
        if (edges[eidx(i, j, 0, c.m)] || edges[eidx(i, west, 0, c.m)] || edges[eidx(i, j, 1, c.m)] || edges[eidx(north, j, 1, c.m)]) valid.push_back({i, j});
    }
    if (valid.empty()) throw std::runtime_error("all sites isolated");
    std::uniform_int_distribution<int> pick(0, static_cast<int>(valid.size()) - 1);
    for (int a = 0; a < c.n_walkers; ++a) { const auto point = valid[pick(rng)]; pi[a] = point.first; pj[a] = point.second; }
}

static void walkers_step(std::vector<int>& pi, std::vector<int>& pj, const std::vector<uint8_t>& edges,
                         const Config& c, std::mt19937_64& rng) {
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int a = 0; a < c.n_walkers; ++a) {
        const int i = pi[a], j = pj[a], west = (j - 1 + c.m) % c.m, north = (i - 1 + c.m) % c.m;
        const int east = edges[eidx(i, j, 0, c.m)], west_open = edges[eidx(i, west, 0, c.m)];
        const int south = edges[eidx(i, j, 1, c.m)], north_open = edges[eidx(north, j, 1, c.m)];
        const int degree = east + west_open + south + north_open;
        if (!degree) continue;
        const double draw = uni(rng) * degree;
        if (draw < east) pj[a] = (j + 1) % c.m;
        else if (draw < east + west_open) pj[a] = west;
        else if (draw < east + west_open + south) pi[a] = (i + 1) % c.m;
        else pi[a] = north;
    }
}

static bool incident_to_target(int edge, int i, int j, int m) {
    const int west = (j - 1 + m) % m, north = (i - 1 + m) % m;
    return edge == eidx(i, j, 0, m) || edge == eidx(i, west, 0, m)
        || edge == eidx(i, j, 1, m) || edge == eidx(north, j, 1, m);
}

struct Counts { int64_t selected = 0, incident = 0, gain = 0, loss = 0, neutral = 0; };

static Counts scout(const Config& c) {
    std::mt19937_64 rng(build_seed(c));
    std::vector<uint8_t> edges = build_edges(c, rng);
    std::vector<int> pi(c.n_walkers), pj(c.n_walkers);
    init_walkers(pi, pj, edges, c, rng);
    const int n_edges = c.m * c.m * 2;
    std::uniform_int_distribution<int> edge_pick(0, n_edges - 1);
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    Counts counts;
    for (int t = 0; t < c.burn_in + c.steps; ++t) {
        const int attempts = std::poisson_distribution<int>(static_cast<double>(n_edges) / c.tau)(rng);
        for (int update = 0; update < attempts; ++update) {
            const int edge = edge_pick(rng);
            const double draw = uni(rng);
            const uint8_t old = edges[edge];
            const uint8_t proposed = old ? static_cast<uint8_t>(draw >= c.gamma * (1.0 - c.p)) : static_cast<uint8_t>(draw < c.gamma * c.p);
            if (t >= c.burn_in) {
                ++counts.selected;
                const int target = static_cast<int>((static_cast<int64_t>(t) * 1315423911LL + update) % c.n_walkers);
                if (incident_to_target(edge, pi[target], pj[target], c.m)) {
                    ++counts.incident;
                    const LocalClass label = classify_incident(old, proposed);
                    if (label == LocalClass::Gain) ++counts.gain;
                    else if (label == LocalClass::Loss) ++counts.loss;
                    else ++counts.neutral;
                }
            }
            edges[edge] = proposed;
        }
        walkers_step(pi, pj, edges, c, rng);
    }
    return counts;
}

static Config parse(int argc, char** argv) {
    Config c;
    for (int arg = 1; arg < argc; ++arg) {
        const std::string flag = argv[arg];
        if (flag == "--scout") { c.scout = true; continue; }
        if (flag == "--self-test-local-classifier") { c.self_test = true; continue; }
        if (++arg >= argc) throw std::runtime_error("missing value for " + flag);
        const std::string value = argv[arg];
        if (flag == "--output") c.output = value; else if (flag == "--m") c.m = std::stoi(value);
        else if (flag == "--p") c.p = std::stod(value); else if (flag == "--tau") c.tau = std::stoi(value);
        else if (flag == "--gamma") c.gamma = std::stoi(value); else if (flag == "--run") c.run = std::stoi(value);
        else if (flag == "--burn-in") c.burn_in = std::stoi(value); else if (flag == "--steps") c.steps = std::stoi(value);
        else if (flag == "--n-walkers") c.n_walkers = std::stoi(value); else if (flag == "--seed-base") c.seed_base = std::stoi(value);
        else throw std::runtime_error("unknown flag " + flag);
    }
    if (!c.self_test && (!c.scout || c.output.empty() || c.m <= 0 || c.tau <= 0 || c.burn_in < 0 || c.steps <= 0 || c.n_walkers <= 0)) throw std::runtime_error("invalid outcome-blind scout configuration");
    return c;
}

int main(int argc, char** argv) {
    try {
        const Config c = parse(argc, argv);
        if (c.self_test) {
            if (!classifier_self_test()) throw std::runtime_error("local classifier self test failed");
            std::cout << "local_classifier_self_test=PASS\n";
            return 0;
        }
        if (exists(c.output)) throw std::runtime_error("refusing to overwrite scout output: " + c.output);
        mkdir_p(c.output);
        const Counts counts = scout(c);
        std::ofstream stream(c.output + "/local_event_counts.json");
        stream << "{\n  \"mode\": \"outcome_blind_local_event_scout\",\n"
               << "  \"M\": " << c.m << ",\n  \"p\": " << c.p << ",\n  \"gamma\": " << c.gamma << ",\n  \"tau_bond\": " << c.tau << ",\n"
               << "  \"run_id\": " << c.run << ",\n  \"seed\": " << build_seed(c) << ",\n  \"burn_in_steps\": " << c.burn_in << ",\n  \"search_steps\": " << c.steps << ",\n"
               << "  \"selected_updates\": " << counts.selected << ",\n  \"incident_selected_updates\": " << counts.incident << ",\n"
               << "  \"local_gain_events\": " << counts.gain << ",\n  \"local_loss_events\": " << counts.loss << ",\n  \"local_neutral_events\": " << counts.neutral << "\n}\n";
        if (!stream) throw std::runtime_error("failed to write local event counts");
    } catch (const std::exception& error) {
        std::cerr << "T008 local scout error: " << error.what() << "\n";
        return 1;
    }
    return 0;
}
