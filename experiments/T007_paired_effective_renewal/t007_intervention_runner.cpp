// T007 event-only scout and (later) paired intervention runner.
// This source deliberately contains no dynamical-outcome calculation in --scout mode.

#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <queue>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/stat.h>
#include <utility>
#include <vector>

struct Config {
    int m = 200, tau = 100, gamma = 1, run = 1, steps = 2000, burn_in = 2000;
    int n_walkers = 64, seed_base = 7, classifier_stride = 256;
    double p = 0.38;
    std::string output;
    bool scout = false, self_test_classifier = false;
};

enum class EventClass { Gain, Loss, Neutral };

static int eidx(int i, int j, int direction, int m) { return i * m * 2 + j * 2 + direction; }
static int site(int i, int j, int m) { return i * m + j; }

static void mkdir_p(const std::string& path) {
    for (std::size_t i = 1; i <= path.size(); ++i) {
        if (i == path.size() || path[i] == '/') {
            std::string prefix = path.substr(0, i);
            if (!prefix.empty()) mkdir(prefix.c_str(), 0755);
        }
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

static std::vector<uint8_t> component(const std::vector<uint8_t>& edges, int m, int start_i, int start_j) {
    std::vector<uint8_t> in_component(m * m, 0);
    std::queue<int> todo;
    const int start = site(start_i, start_j, m);
    in_component[start] = 1; todo.push(start);
    while (!todo.empty()) {
        const int here = todo.front(); todo.pop();
        const int i = here / m, j = here % m;
        const int west = (j - 1 + m) % m, north = (i - 1 + m) % m;
        const int neighbour_ids[4] = {site(i, (j + 1) % m, m), site(i, west, m), site((i + 1) % m, j, m), site(north, j, m)};
        const int edge_ids[4] = {eidx(i, j, 0, m), eidx(i, west, 0, m), eidx(i, j, 1, m), eidx(north, j, 1, m)};
        for (int direction = 0; direction < 4; ++direction) {
            if (edges[edge_ids[direction]] && !in_component[neighbour_ids[direction]]) {
                in_component[neighbour_ids[direction]] = 1;
                todo.push(neighbour_ids[direction]);
            }
        }
    }
    return in_component;
}

static EventClass classify_transition(const std::vector<uint8_t>& before, const std::vector<uint8_t>& after,
                                      int m, int walker_i, int walker_j) {
    const std::vector<uint8_t> c_minus = component(before, m, walker_i, walker_j);
    const std::vector<uint8_t> c_plus = component(after, m, walker_i, walker_j);
    bool gain = false, loss = false;
    for (std::size_t n = 0; n < c_minus.size(); ++n) {
        gain = gain || (!c_minus[n] && c_plus[n]);
        loss = loss || (c_minus[n] && !c_plus[n]);
    }
    if (gain && loss) throw std::runtime_error("single-edge transition unexpectedly has both gain and loss");
    if (gain) return EventClass::Gain;
    if (loss) return EventClass::Loss;
    return EventClass::Neutral;
}

static bool classifier_self_test() {
    constexpr int m = 3;
    std::vector<uint8_t> before(2 * m * m, 0), after = before;
    after[eidx(0, 0, 0, m)] = 1;
    if (classify_transition(before, after, m, 0, 0) != EventClass::Gain) return false;
    if (classify_transition(after, before, m, 0, 0) != EventClass::Loss) return false;
    std::vector<uint8_t> neutral = before;
    neutral[eidx(1, 1, 1, m)] = 1;
    if (classify_transition(before, neutral, m, 0, 0) != EventClass::Neutral) return false;
    return true;
}

static void init_walkers(std::vector<int>& pi, std::vector<int>& pj, const std::vector<uint8_t>& edges,
                         const Config& c, std::mt19937_64& rng) {
    std::vector<std::pair<int, int> > valid;
    for (int i = 0; i < c.m; ++i) for (int j = 0; j < c.m; ++j) {
        const int west = (j - 1 + c.m) % c.m, north = (i - 1 + c.m) % c.m;
        if (edges[eidx(i, j, 0, c.m)] || edges[eidx(i, west, 0, c.m)] ||
            edges[eidx(i, j, 1, c.m)] || edges[eidx(north, j, 1, c.m)]) valid.push_back({i, j});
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
        const int east_open = edges[eidx(i, j, 0, c.m)], west_open = edges[eidx(i, west, 0, c.m)];
        const int south_open = edges[eidx(i, j, 1, c.m)], north_open = edges[eidx(north, j, 1, c.m)];
        const int degree = east_open + west_open + south_open + north_open;
        if (!degree) continue;
        const double draw = uni(rng) * degree;
        if (draw < east_open) pj[a] = (j + 1) % c.m;
        else if (draw < east_open + west_open) pj[a] = west;
        else if (draw < east_open + west_open + south_open) pi[a] = (i + 1) % c.m;
        else pi[a] = north;
    }
}

struct Counts { int64_t selected = 0, flips = 0, classified_flips = 0, gain = 0, loss = 0, neutral = 0; };

static Counts scout(const Config& c) {
    std::mt19937_64 rng(build_seed(c));
    std::vector<uint8_t> edges = build_edges(c, rng);
    std::vector<int> pi(c.n_walkers), pj(c.n_walkers);
    init_walkers(pi, pj, edges, c, rng);
    Counts counts;
    const int n_edges = c.m * c.m * 2;
    std::uniform_int_distribution<int> edge_pick(0, n_edges - 1);
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int t = 0; t < c.burn_in + c.steps; ++t) {
        const int n = std::poisson_distribution<int>(static_cast<double>(n_edges) / c.tau)(rng);
        for (int update = 0; update < n; ++update) {
            const int index = edge_pick(rng);
            const double draw = uni(rng);
            const uint8_t old = edges[index];
            const uint8_t proposed = old ? static_cast<uint8_t>(draw >= c.gamma * (1.0 - c.p))
                                          : static_cast<uint8_t>(draw < c.gamma * c.p);
            if (t >= c.burn_in) ++counts.selected;
            if (proposed == old) continue;
            if (t >= c.burn_in) {
                ++counts.flips;
                const uint64_t selector = static_cast<uint64_t>(t) * 11400714819323198485ULL
                                        ^ static_cast<uint64_t>(update) * 14029467366897019727ULL;
                if (selector % static_cast<uint64_t>(c.classifier_stride) != 0) {
                    edges[index] = proposed;
                    continue;
                }
                ++counts.classified_flips;
                const int target = static_cast<int>((static_cast<int64_t>(t) * 1315423911LL + update) % c.n_walkers);
                std::vector<uint8_t> before = edges;
                edges[index] = proposed;
                const EventClass event = classify_transition(before, edges, c.m, pi[target], pj[target]);
                if (event == EventClass::Gain) ++counts.gain;
                else if (event == EventClass::Loss) ++counts.loss;
                else ++counts.neutral;
            } else {
                edges[index] = proposed;
            }
        }
        walkers_step(pi, pj, edges, c, rng);
    }
    return counts;
}

static Config parse(int argc, char** argv) {
    Config c;
    for (int i = 1; i < argc; ++i) {
        const std::string flag = argv[i];
        if (flag == "--scout") { c.scout = true; continue; }
        if (flag == "--self-test-classifier") { c.self_test_classifier = true; continue; }
        if (++i >= argc) throw std::runtime_error("missing value for " + flag);
        const std::string value = argv[i];
        if (flag == "--output") c.output = value;
        else if (flag == "--m") c.m = std::stoi(value); else if (flag == "--p") c.p = std::stod(value);
        else if (flag == "--tau") c.tau = std::stoi(value); else if (flag == "--gamma") c.gamma = std::stoi(value);
        else if (flag == "--run") c.run = std::stoi(value); else if (flag == "--steps") c.steps = std::stoi(value);
        else if (flag == "--burn-in") c.burn_in = std::stoi(value); else if (flag == "--n-walkers") c.n_walkers = std::stoi(value);
        else if (flag == "--seed-base") c.seed_base = std::stoi(value); else if (flag == "--classifier-stride") c.classifier_stride = std::stoi(value);
        else throw std::runtime_error("unknown flag " + flag);
    }
    if (!c.self_test_classifier && (!c.scout || c.output.empty() || c.m <= 0 || c.tau <= 0 || c.steps <= 0 || c.n_walkers <= 0 || c.classifier_stride <= 0))
        throw std::runtime_error("usage: --scout --output DIR [--m 200 --p 0.38 --tau 100 --gamma 1 --run 1 --burn-in 2000 --steps 2000 --n-walkers 64 --seed-base 7 --classifier-stride 256]");
    return c;
}

int main(int argc, char** argv) {
    try {
        const Config c = parse(argc, argv);
        if (c.self_test_classifier) {
            if (!classifier_self_test()) throw std::runtime_error("classifier self test failed");
            std::cout << "classifier_self_test=PASS\n";
            return 0;
        }
        if (exists(c.output)) throw std::runtime_error("refusing to overwrite output directory: " + c.output);
        mkdir_p(c.output);
        const Counts counts = scout(c);
        std::ofstream output(c.output + "/event_counts.json");
        output << "{\n"
               << "  \"mode\": \"effect_blind_event_count_scout\",\n"
               << "  \"M\": " << c.m << ",\n  \"p\": " << c.p << ",\n  \"tau_bond\": " << c.tau << ",\n"
               << "  \"gamma\": " << c.gamma << ",\n  \"run_id\": " << c.run << ",\n"
               << "  \"burn_in_steps\": " << c.burn_in << ",\n  \"scout_steps\": " << c.steps << ",\n"
               << "  \"n_walkers\": " << c.n_walkers << ",\n  \"seed\": " << build_seed(c) << ",\n"
               << "  \"selected_updates\": " << counts.selected << ",\n  \"successful_flips\": " << counts.flips << ",\n"
               << "  \"classifier_stride\": " << c.classifier_stride << ",\n  \"classified_successful_flips\": " << counts.classified_flips << ",\n"
               << "  \"gain_events\": " << counts.gain << ",\n  \"loss_events\": " << counts.loss << ",\n"
               << "  \"neutral_events\": " << counts.neutral << "\n}\n";
        if (!output) throw std::runtime_error("failed to write scout output");
    } catch (const std::exception& error) {
        std::cerr << "T007 runner error: " << error.what() << "\n";
        return 1;
    }
    return 0;
}
