// Minimal raw recorder for the preregistered T003 fixed-probe test.
// Dynamics and seed hashing match simulation/dynamic_pbc/main_localmc_pbc_t002.cpp.

#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/stat.h>
#include <sys/types.h>
#include <utility>
#include <vector>

#ifndef T003_SOURCE_COMMIT
#define T003_SOURCE_COMMIT "unversioned-build"
#endif

struct Config {
    int m = 100, tau = 100, gamma = 1, run = 1, burn_in = 512, record_length = 1024;
    int n_walkers = 64, probe_spacing = 10, seed_base = 7;
    double p = 0.38;
    bool static_lattice = false;
    std::string output;
};

static int eidx(int i, int j, int direction, int m) { return i * m * 2 + j * 2 + direction; }

static void mkdir_p(const std::string& path) {
    for (std::size_t i = 1; i <= path.size(); ++i) {
        if (i == path.size() || path[i] == '/') {
            const char saved = path[i];
            std::string prefix = path.substr(0, i);
            if (!prefix.empty()) mkdir(prefix.c_str(), 0755);
            (void)saved;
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

static int renew(std::vector<uint8_t>& edges, const Config& c, std::mt19937_64& rng) {
    const int n_edges = c.m * c.m * 2;
    const int n = std::poisson_distribution<int>(static_cast<double>(n_edges) / c.tau)(rng);
    std::uniform_int_distribution<int> edge_pick(0, n_edges - 1);
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int count = 0; count < n; ++count) {
        const int index = edge_pick(rng);
        const double draw = uni(rng);
        if (edges[index] && draw < c.gamma * (1.0 - c.p)) edges[index] = 0;
        else if (!edges[index] && draw < c.gamma * c.p) edges[index] = 1;
    }
    return n;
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
                         const Config& c, std::mt19937_64& rng, std::vector<int8_t>& velocity) {
    std::uniform_real_distribution<double> uni(0.0, 1.0);
    for (int a = 0; a < c.n_walkers; ++a) {
        const int i = pi[a], j = pj[a], west = (j - 1 + c.m) % c.m, north = (i - 1 + c.m) % c.m;
        const int east_open = edges[eidx(i, j, 0, c.m)], west_open = edges[eidx(i, west, 0, c.m)];
        const int south_open = edges[eidx(i, j, 1, c.m)], north_open = edges[eidx(north, j, 1, c.m)];
        const int degree = east_open + west_open + south_open + north_open;
        int8_t dx = 0, dy = 0;
        if (degree) {
            const double draw = uni(rng) * degree;
            if (draw < east_open) { pj[a] = (j + 1) % c.m; dx = 1; }
            else if (draw < east_open + west_open) { pj[a] = west; dx = -1; }
            else if (draw < east_open + west_open + south_open) { pi[a] = (i + 1) % c.m; dy = 1; }
            else { pi[a] = north; dy = -1; }
        }
        velocity[2 * a] = dx; velocity[2 * a + 1] = dy;
    }
}

static uint8_t probe_mask(const std::vector<uint8_t>& edges, int i, int j, int m) {
    const int west = (j - 1 + m) % m, north = (i - 1 + m) % m;
    return static_cast<uint8_t>((edges[eidx(i, j, 0, m)] ? 1 : 0) |
                                (edges[eidx(i, j, 1, m)] ? 2 : 0) |
                                (edges[eidx(i, west, 0, m)] ? 4 : 0) |
                                (edges[eidx(north, j, 1, m)] ? 8 : 0));
}

static Config parse(int argc, char** argv) {
    Config c;
    for (int i = 1; i < argc; ++i) {
        const std::string flag = argv[i];
        if (flag == "--static") { c.static_lattice = true; continue; }
        if (flag == "--help") throw std::runtime_error("usage: t003_probe_runner --output DIR [--static] [--m N --p P --tau N --gamma N --run N --burn-in N --record-length N --n-walkers N --probe-spacing N --seed-base N]");
        if (++i >= argc) throw std::runtime_error("missing value for " + flag);
        const std::string value = argv[i];
        if (flag == "--output") c.output = value;
        else if (flag == "--m") c.m = std::stoi(value); else if (flag == "--p") c.p = std::stod(value);
        else if (flag == "--tau") c.tau = std::stoi(value); else if (flag == "--gamma") c.gamma = std::stoi(value);
        else if (flag == "--run") c.run = std::stoi(value); else if (flag == "--burn-in") c.burn_in = std::stoi(value);
        else if (flag == "--record-length") c.record_length = std::stoi(value); else if (flag == "--n-walkers") c.n_walkers = std::stoi(value);
        else if (flag == "--probe-spacing") c.probe_spacing = std::stoi(value); else if (flag == "--seed-base") c.seed_base = std::stoi(value);
        else throw std::runtime_error("unknown flag " + flag);
    }
    if (c.output.empty() || c.m <= 0 || c.m % c.probe_spacing || c.tau <= 0 || c.record_length <= 512 || c.n_walkers <= 0)
        throw std::runtime_error("invalid output or numerical arguments");
    return c;
}

int main(int argc, char** argv) {
    try {
        const Config c = parse(argc, argv);
        if (exists(c.output)) throw std::runtime_error("refusing to overwrite raw directory: " + c.output);
        mkdir_p(c.output);
        const uint64_t seed = build_seed(c);
        std::mt19937_64 rng(seed);
        std::vector<uint8_t> edges = build_edges(c, rng);
        std::vector<int> pi(c.n_walkers), pj(c.n_walkers);
        init_walkers(pi, pj, edges, c, rng);
        const int probes_per_side = c.m / c.probe_spacing, n_probes = probes_per_side * probes_per_side;
        std::ofstream masks(c.output + "/probe_masks.bin", std::ios::binary);
        std::ofstream velocities(c.output + "/velocities.bin", std::ios::binary);
        int64_t renewal_attempts = 0;
        std::vector<uint8_t> frame(n_probes); std::vector<int8_t> velocity(2 * c.n_walkers);
        for (int t = 1; t <= c.burn_in + c.record_length; ++t) {
            if (!c.static_lattice) renewal_attempts += renew(edges, c, rng);
            if (t > c.burn_in) {
                int index = 0;
                for (int i = 0; i < c.m; i += c.probe_spacing) for (int j = 0; j < c.m; j += c.probe_spacing)
                    frame[index++] = probe_mask(edges, i, j, c.m);
                masks.write(reinterpret_cast<const char*>(frame.data()), static_cast<std::streamsize>(frame.size()));
                walkers_step(pi, pj, edges, c, rng, velocity);
                velocities.write(reinterpret_cast<const char*>(velocity.data()), static_cast<std::streamsize>(velocity.size()));
            } else {
                walkers_step(pi, pj, edges, c, rng, velocity);
            }
        }
        if (!masks || !velocities) throw std::runtime_error("raw write failure");
        std::ofstream metadata(c.output + "/metadata.json");
        metadata << "{\n  \"source_commit\": \"" << T003_SOURCE_COMMIT << "\",\n"
                 << "  \"seed\": " << seed << ",\n  \"M\": " << c.m << ",\n  \"p\": " << c.p
                 << ",\n  \"tau_bond\": " << c.tau << ",\n  \"gamma\": " << c.gamma << ",\n  \"run_id\": " << c.run
                 << ",\n  \"burn_in_steps\": " << c.burn_in << ",\n  \"record_length\": " << c.record_length
                 << ",\n  \"n_walkers\": " << c.n_walkers << ",\n  \"n_probes\": " << n_probes
                 << ",\n  \"probe_spacing\": " << c.probe_spacing
                 << ",\n  \"mode\": \"" << (c.static_lattice ? "static" : "dynamic") << "\""
                 << ",\n  \"update_order\": \"" << (c.static_lattice ? "probe_then_walker" : "renew_then_probe_then_walker") << "\""
                 << ",\n  \"bond_update_attempts\": " << renewal_attempts << "\n}\n";
        if (!metadata) throw std::runtime_error("metadata write failure");
    } catch (const std::exception& error) {
        std::cerr << "T003 runner error: " << error.what() << "\n";
        return 1;
    }
    return 0;
}
