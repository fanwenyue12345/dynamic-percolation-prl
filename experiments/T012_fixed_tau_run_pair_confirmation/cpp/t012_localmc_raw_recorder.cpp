// T012 source-faithful raw recorder.
//
// This is deliberately an extension translation unit: it includes the frozen
// canonical local-MC PBC source below and calls its build_run_seed,
// build_edges, local_mc_update, init_walkers, and walkers_step functions.
// Consequently its positive-tick transition is not an independently invented
// bond process.  The Python launcher compiles this file with C++11 and only
// finalizes SHA-256 manifest entries after this recorder has written the raw
// artifacts.

#define main canonical_t002_program_main
#include "../../../simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"
#undef main

#include <iomanip>
#include <sstream>

namespace {

const int kM = 200;
const int kRuns = 24;
const int kWalkers = 64;
const int kHorizon = 4096;
const double kP = 0.38;
const int kTau = 50;
const int kGamma = 1;
const char* kProtocol = "T012 canonical-localmc recorder v2";

struct State {
    int run_id;
    uint64_t seed;
    std::mt19937_64 rng;
    std::vector<uint8_t> initial_edges;
    std::vector<uint8_t> edges;
    std::vector<int32_t> pi, pj, pi0, pj0, wdx, wdy;
    std::vector<double> same, even, odd;

    State(int id, const Combo& combo, int run_index)
        : run_id(id), seed(build_run_seed(combo, run_index)), rng(seed),
          initial_edges(build_edges(kM, kP, rng)), edges(initial_edges),
          pi(kWalkers), pj(kWalkers), pi0(kWalkers), pj0(kWalkers),
          wdx(kWalkers, 0), wdy(kWalkers, 0) {
        init_walkers(pi, pj, edges, kM, kWalkers, rng);
        pi0 = pi;
        pj0 = pj;
        same.reserve(kHorizon + 1);
        even.reserve(kHorizon + 1);
        odd.reserve(kHorizon + 1);
    }
};

double centered_correlation(const std::vector<uint8_t>& left,
                            const std::vector<uint8_t>& right) {
    long long n_left = 0, n_right = 0, both = 0;
    for (std::size_t index = 0; index < left.size(); ++index) {
        n_left += left[index];
        n_right += right[index];
        both += (left[index] && right[index]);
    }
    const double n = static_cast<double>(left.size());
    return (both - kP * (n_left + n_right) + n * kP * kP) / (n * kP * (1.0 - kP));
}

void sample(State& state) {
    state.same.push_back(centered_correlation(state.initial_edges, state.edges));
    int even_same = 0, odd_same = 0;
    for (int walker = 0; walker < kWalkers; ++walker) {
        const bool returned = state.pi[walker] == state.pi0[walker] && state.pj[walker] == state.pj0[walker];
        if (walker % 2 == 0) even_same += returned;
        else odd_same += returned;
    }
    state.even.push_back(static_cast<double>(even_same) / (kWalkers / 2));
    state.odd.push_back(static_cast<double>(odd_same) / (kWalkers / 2));
}

int first_crossing(const std::vector<double>& curve, int span) {
    const double threshold = std::exp(-1.0);
    for (std::size_t begin = 0; begin + span <= curve.size(); ++begin) {
        bool persistent = true;
        for (int offset = 0; offset < span; ++offset)
            persistent = persistent && curve[begin + offset] <= threshold;
        if (persistent) return static_cast<int>(begin);
    }
    return -1;
}

void write_curve(std::ostream& out, const std::vector<double>& values) {
    out << "[";
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i) out << ",";
        out << std::setprecision(17) << values[i];
    }
    out << "]";
}

void write_crossing(std::ostream& out, int value) {
    if (value < 0) out << "{\"status\":\"right_censored\",\"time\":null}";
    else out << "{\"status\":\"observed\",\"time\":" << value << "}";
}

// Explicit draw injection is test-only.  The physical path below calls the
// canonical local_mc_update, whose Poisson count and uniform draws are taken
// from the canonical RNG.  This helper makes repeated and absent selection
// behavior inspectable without drawing a physical trajectory.
void scripted_local_mc(std::vector<uint8_t>& edges, const std::vector<int>& picks,
                       const std::vector<double>& draws) {
    for (std::size_t step = 0; step < picks.size(); ++step) {
        const int index = picks[step];
        if (edges[index] && draws[step] < 1.0 - kP) edges[index] = 0;
        else if (!edges[index] && draws[step] < kP) edges[index] = 1;
    }
}

int toy_protocol() {
    std::vector<uint8_t> repeated(2, 0);
    scripted_local_mc(repeated, std::vector<int>{1, 1}, std::vector<double>{0.10, 0.90});
    // An all-edge scan necessarily touches both stored edges once.  The
    // canonical process instead permits edge 1 twice and edge 0 zero times.
    std::cout << "{\"canonical_update\":\"Poisson_then_with_replacement\","
              << "\"selection_count\":2,\"repeated_edge\":1,\"unselected_edge\":0,"
              << "\"final_edges\":[" << static_cast<int>(repeated[0]) << ","
              << static_cast<int>(repeated[1]) << "],\"all_edge_sweep_would_touch\":2}\n";
    return 0;
}

void write_artifacts(const std::string& output, const std::string& simulator_sha,
                     const std::string& recorder_sha) {
    Combo combo;
    combo.m = kM;
    combo.p = kP;
    combo.mode_name = "T012";
    combo.flip_every = kTau;
    combo.gamma = kGamma;
    g_seed_base = 7;

    std::vector<State> states;
    states.reserve(kRuns);
    for (int offset = 0; offset < kRuns; ++offset)
        // Run IDs are external labels.  Canonical run indices remain 0..23,
        // hence build_run_seed receives the same one-based sequence 1..24.
        states.emplace_back(201 + offset, combo, offset);

    for (int run = 0; run < kRuns; ++run) sample(states[run]); // tick zero
    std::vector<std::vector<std::vector<double> > > cross(
        kRuns, std::vector<std::vector<double> >(kRuns));
    for (int tick = 1; tick <= kHorizon; ++tick) {
        for (int run = 0; run < kRuns; ++run) {
            State& state = states[run];
            local_mc_update(state.edges, 2 * kM * kM, (2.0 * kM * kM) / kTau,
                            kP, kGamma, state.rng);
            walkers_step(state.pi, state.pj, state.wdx, state.wdy, state.edges,
                         kM, kWalkers, state.rng);
            sample(state); // post-renewal, post-walker sample
        }
        for (int left = 0; left < kRuns; ++left) {
            for (int right = left + 1; right < kRuns; ++right) {
                const double value = centered_correlation(states[left].edges, states[right].edges);
                cross[left][right].push_back(value);
                cross[right][left].push_back(value);
            }
        }
    }
    // Tick zero cross kernels are inserted after all evolution to make the
    // sampling sequence obvious while preserving the common integer grid.
    for (int left = 0; left < kRuns; ++left)
        for (int right = left + 1; right < kRuns; ++right) {
            cross[left][right].insert(cross[left][right].begin(),
                centered_correlation(states[left].initial_edges, states[right].initial_edges));
            cross[right][left].insert(cross[right][left].begin(), cross[left][right][0]);
        }

    for (int run = 0; run < kRuns; ++run) {
        std::ostringstream directory;
        directory << output << "/run" << states[run].run_id;
        ensure_dir(directory.str().c_str());
        std::vector<double> baseline(kHorizon + 1, 0.0);
        const int pair_count = (kRuns - 1) * (kRuns - 2);
        for (int left = 0; left < kRuns; ++left) if (left != run)
            for (int right = 0; right < kRuns; ++right) if (right != run && right != left)
                for (int t = 0; t <= kHorizon; ++t) baseline[t] += cross[left][right][t] / pair_count;
        std::vector<double> normalized(kHorizon + 1);
        const double denom = states[run].same[0] - baseline[0];
        for (int t = 0; t <= kHorizon; ++t) normalized[t] = (states[run].same[t] - baseline[t]) / denom;
        const int ts = first_crossing(normalized, 16);
        const int te = first_crossing(states[run].even, 8);
        const int to = first_crossing(states[run].odd, 8);

        std::ofstream metadata((directory.str() + "/run_metadata.json").c_str());
        metadata << "{\n  \"schema_version\": \"t012-raw-artifact-v1\",\n"
                 << "  \"data_class\": \"physical\",\n  \"run_id\": " << states[run].run_id << ",\n"
                 << "  \"time_grid\": [";
        for (int t = 0; t <= kHorizon; ++t) { if (t) metadata << ","; metadata << t; }
        metadata << "],\n  \"parameters\": {\"M\":200,\"p\":0.38,\"tau_bond\":50,\"gamma\":1,"
                 << "\"walker_rule\":\"uniform_connected_neighbor_or_stay_if_isolated\",\"run_seed\":"
                 << states[run].seed << "},\n  \"provenance\": {\"simulator_source_sha256\":\"" << simulator_sha
                 << "\",\"recorder_source_sha256\":\"" << recorder_sha << "\",\"recorder_protocol\":\"" << kProtocol
                 << "\"},\n  \"crossing_conventions\": {\"threshold\":\"exp(-1)\",\"structural_persistence_span\":16,"
                 << "\"return_persistence_span\":8,\"censoring\": {\"T_S\":";
        write_crossing(metadata, ts); metadata << ",\"T_E\":"; write_crossing(metadata, te);
        metadata << ",\"T_O\":"; write_crossing(metadata, to); metadata << "}}\n}\n";

        std::ofstream structural((directory.str() + "/structural_curves.json").c_str());
        structural << "{\"same_run\":"; write_curve(structural, states[run].same);
        structural << ",\"donor_pair_components\":{";
        bool first = true;
        for (int donor = 0; donor < kRuns; ++donor) if (donor != run) {
            if (!first) structural << ","; first = false;
            structural << "\"" << states[donor].run_id << "\":"; write_curve(structural, cross[run][donor]);
        }
        structural << "}}\n";
        std::ofstream returns((directory.str() + "/return_curves.json").c_str());
        returns << "{\"return_even\":"; write_curve(returns, states[run].even);
        returns << ",\"return_odd\":"; write_curve(returns, states[run].odd); returns << "}\n";
    }
}

} // namespace

int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "--toy-protocol") return toy_protocol();
    if (argc != 8 || std::string(argv[1]) != "--execute" || std::string(argv[2]) != "--output" ||
        std::string(argv[4]) != "--simulator-sha" || std::string(argv[6]) != "--recorder-sha") {
        std::cerr << "usage: t012_localmc_raw_recorder --toy-protocol | --execute --output DIR --simulator-sha HEX --recorder-sha HEX\n";
        return 2;
    }
    write_artifacts(argv[3], argv[5], argv[7]);
    return 0;
}
