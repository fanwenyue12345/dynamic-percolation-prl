//
// main_localmc_pbc.cpp
// =====================================================================
// Dynamic mu-lattice random walk, Periodic BC, Local MC bond update.
// C++ rewrite of localmc_pbc_split_runs/dynamic_pbc_local_mc.py
//
// Build:
//   cmake --preset gnu-linux && cmake --build build/gnu-linux
//   (or: cmake --preset intel-linux && cmake --build build/intel-linux)
//
// Run (SLURM array job):
//   SLURM_ARRAY_TASK_ID=N ./build/gnu-linux/localmc_pbc
// Run standalone:
//   ./build/gnu-linux/localmc_pbc <task_id>
//
// Output directories (auto-created):
//   outputs_dynamic_mu/msd_all_localmc_pbc_alfa/   -- traditional MSD from t=0
//   outputs_dynamic_mu/mmsd_all_localmc_pbc/        -- multi-origin time-average MSD
//   outputs_dynamic_mu/gs_all_localmc_pbc/          -- online G_s(r,t)
// =====================================================================

#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <memory>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <sys/stat.h>
#include <sys/types.h>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

// ======================================================================
// Fast RNG: xoshiro256++ 1.0  (S. Vigna, 2019)
// https://prng.di.unimi.it/xoshiro256plusplus.c
// Drop-in for std::mt19937_64 (satisfies UniformRandomBitGenerator).
// ~3-4x faster than mt19937_64 for this workload.
// ======================================================================
struct Xoshiro256pp {
    using result_type = uint64_t;
    uint64_t s[4];

    explicit Xoshiro256pp(uint64_t seed) noexcept {
        // SplitMix64 warmup — produces independent streams from any seed
        auto sm64 = [](uint64_t& x) -> uint64_t {
            x += 0x9e3779b97f4a7c15ULL;
            uint64_t z = x;
            z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
            z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
            return z ^ (z >> 31);
        };
        s[0] = sm64(seed); s[1] = sm64(seed);
        s[2] = sm64(seed); s[3] = sm64(seed);
    }

    inline uint64_t operator()() noexcept {
        const uint64_t r = rotl(s[0] + s[3], 23) + s[0];
        const uint64_t t = s[1] << 17;
        s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
        s[2] ^= t;
        s[3] = rotl(s[3], 45);
        return r;
    }

    static constexpr uint64_t min() noexcept { return 0ULL; }
    static constexpr uint64_t max() noexcept { return ~0ULL; }

private:
    static inline uint64_t rotl(uint64_t x, int k) noexcept {
        return (x << k) | (x >> (64 - k));
    }
};

using RNG = Xoshiro256pp;

// Convert uint64 uniformly to double in [0, 1)  — no division, 53-bit mantissa
static inline double to_double(uint64_t x) noexcept {
    return (x >> 11) * 0x1.0p-53;
}

// ======================================================================
// Runtime configuration  (set from CLI in main, then read-only)
// ======================================================================
struct Combo {
    int         m          = 500;
    double      p          = 0.5;
    const char* mode_name  = "custom";
    int         flip_every = 1000;
    int         gamma      = 1;
};

// Mutable globals — filled by main() from CLI args, then treated as const
//
// Parameter tuning notes (N=1000 configuration):
//   N was reduced from 10000 → 1000.  Each snapshot is 10× smaller, so we can
//   increase n_origins proportionally and still run faster than the original:
//
//   Noise (merged SEM, 20 runs):
//     MMSD: mmsd_origins 300→2000  keeps noise within 1.29× of original
//     GS:   gs_origins  2000→10000 keeps noise within 1.49× of original
//   Wall time per run: ~45% of original (N↓10× more than compensates origins↑)
//
//   For noise identical to original use mmsd_origins=3000, gs_origins=20000
//   (still 26% faster than original due to smaller N).
static int     g_n_particles    = 1000;
static int64_t g_max_time       = 100000000LL;
static int     g_n_log_samples  = 800;
static int64_t g_linear_cutoff  = 256;   // t <= cutoff: every step recorded; t > cutoff: log-spaced
static int     g_seed_base      = 7;

static std::string g_out_dir_mmsd = "outputs_dynamic_mu/mmsd_all_localmc_pbc";
static std::string g_out_dir_gs   = "outputs_dynamic_mu/gs_all_localmc_pbc";

static bool g_do_mmsd          = false;  // off by default; use --do-mmsd to enable
static int  g_mmsd_n_lags      = 60;
static int  g_mmsd_n_origins   = 2000;   // was 300;  increased 6.7× to compensate N↓10×
static int  g_mmsd_max_live    = 5;      // was 3;    slight increase helps large-lag coverage

static bool g_do_gs            = false;  // off by default; use --do-gs to enable
static int  g_gs_num_bins      = 300;
static int  g_gs_n_lags        = 30;
static int  g_gs_n_origins     = 10000;  // was 2000; increased 5× to compensate N↓10×
static int  g_gs_max_live      = 50;
static double g_gs_rmax_factor = 5.0;    // rmax(lag) = factor * lag^exp
static double g_gs_rmax_exp    = 0.5;    // 0.5 = normal diffusion; near p_c use ~alpha/2

static bool   g_gs_log_bins      = false; // log-spaced bins: better small-r coverage at large t
static double g_gs_rmin          = 0.5;   // minimum r for log bins (half a lattice spacing)

// Minimum allowed bin width (lattice constant = 1). Fixed num_bins combined with
// rmax(t) = factor*t^exp means bin_w = rmax/num_bins shrinks below 1 lattice unit
// for small t, causing sub-lattice aliasing/quantization noise in Gs(r,t) (the bin
// grid becomes finer than the achievable integer (dx,dy) radii). We cap the
// *effective* number of bins per lag/time so bin_w never drops below this value.
static double g_min_bin_width    = 1.0;

// rmax above which the discrete lattice shell count is approximated by the
// continuous ring area (matches aggregate_plot_gs_localmc_pbc.py
// LATTICE_RMAX_THRESHOLD). Below it we use the exact integer-lattice count.
static double g_gs_lattice_rmax_threshold = 1500.0;

// Ensemble MSD (single origin t=0, average over N walkers per lattice history)
static bool g_do_emsd          = true;   // default ON; use --no-emsd to disable
static std::string g_out_dir_emsd = "outputs_dynamic_mu/emsd_all_localmc_pbc";

// ======================================================================
// Utility: create directory tree (POSIX)
// ======================================================================
static void ensure_dir(const char* path) {
    std::string s(path);
    for (std::size_t i = 1; i <= s.size(); ++i) {
        if (i == s.size() || s[i] == '/') {
            char tmp = s[i]; s[i] = '\0';
            mkdir(s.c_str(), 0755);
            s[i] = tmp;
        }
    }
}

static void ensure_dirs() {
    if (g_do_mmsd) ensure_dir(g_out_dir_mmsd.c_str());
    if (g_do_gs)   ensure_dir(g_out_dir_gs.c_str());
    if (g_do_emsd) ensure_dir(g_out_dir_emsd.c_str());
}

// File-tag string: "M500_p0.492_modeslow_tau10000_gamma1_run01"
static std::string make_tag(const Combo& c, int run_idx) {
    char buf[256];
    std::snprintf(buf, sizeof(buf),
        "M%d_p%.3f_mode%s_tau%d_gamma%d_run%02d",
        c.m, c.p, c.mode_name, c.flip_every, c.gamma, run_idx + 1);
    return buf;
}

// ======================================================================
// Sample times  (linear head + log tail, mirrors increment_ref build_increment_sample_times)
// ======================================================================
// t in [1, linear_cutoff]   : every integer step recorded
// t in (linear_cutoff, max] : n_log points log-spaced in natural log
// t = 0 and t = max_time always included.
static std::vector<int64_t> build_sample_times(int64_t max_time, int64_t linear_cutoff, int n_log) {
    std::vector<int64_t> times;
    times.push_back(0);
    if (max_time <= 0) return times;

    // 1) linear part: 1, 2, ..., min(linear_cutoff, max_time)
    const int64_t lin_end = std::min(linear_cutoff, max_time);
    for (int64_t t = 1; t <= lin_end; ++t)
        times.push_back(t);

    // 2) log part: (lin_end, max_time] with n_log points
    if (lin_end < max_time && n_log > 0) {
        const int64_t log_start = lin_end + 1;
        if (log_start >= max_time || n_log == 1) {
            times.push_back(max_time);
        } else {
            const double log_lo = std::log(static_cast<double>(log_start));
            const double log_hi = std::log(static_cast<double>(max_time));
            for (int i = 0; i < n_log; ++i) {
                const double frac = static_cast<double>(i) / (n_log - 1);
                int64_t t = static_cast<int64_t>(
                    std::llround(std::exp(log_lo + frac * (log_hi - log_lo))));
                if (t < log_start) t = log_start;
                if (t > max_time)  t = max_time;
                times.push_back(t);
            }
        }
    }

    if (times.back() != max_time) times.push_back(max_time);
    std::sort(times.begin(), times.end());
    times.erase(std::unique(times.begin(), times.end()), times.end());
    return times;
}

// Select ~n_lags log-spaced lag times from pairwise differences of sample_times.
// Mirrors gs_online.py  select_lag_times().
static std::vector<int64_t> select_lag_times(
        const std::vector<int64_t>& sample_times, int n_lags) {
    std::set<int64_t> all_set;
    for (std::size_t i = 0; i < sample_times.size(); ++i)
        for (std::size_t j = i + 1; j < sample_times.size(); ++j)
            all_set.insert(sample_times[j] - sample_times[i]);

    std::vector<int64_t> pos(all_set.begin(), all_set.end());
    if (pos.empty()) return {};
    if ((int)pos.size() <= n_lags) return pos;

    const double log_lo = std::log(static_cast<double>(pos.front()));
    const double log_hi = std::log(static_cast<double>(pos.back()));
    std::set<int64_t> chosen_set;
    for (int i = 0; i < n_lags; ++i) {
        const double frac   = static_cast<double>(i) / (n_lags - 1);
        const double target = std::exp(log_lo + frac * (log_hi - log_lo));
        auto it = std::lower_bound(pos.begin(), pos.end(),
                                   static_cast<int64_t>(std::llround(target)));
        int64_t best;
        if (it == pos.end())        best = pos.back();
        else if (it == pos.begin()) best = pos.front();
        else {
            auto prev = std::prev(it);
            best = (target - *prev <= *it - target) ? *prev : *it;
        }
        chosen_set.insert(best);
    }
    return std::vector<int64_t>(chosen_set.begin(), chosen_set.end());
}

// ======================================================================
// Edge state array
// Layout: edges[i * M*2 + j*2 + dir]
//   dir 0 = East  (i,j) -> (i, (j+1)%M)
//   dir 1 = South (i,j) -> ((i+1)%M, j)
// All M*M*2 bonds are independently drawn with probability p.
// ======================================================================
static inline int eidx(int i, int j, int dir, int M) {
    return i * M * 2 + j * 2 + dir;
}

static std::vector<uint8_t> build_edges(int M, double p, RNG& rng) {
    std::vector<uint8_t> edges(M * M * 2, 0);
    for (int i = 0; i < M; ++i)
        for (int j = 0; j < M; ++j) {
            if (to_double(rng()) < p) edges[eidx(i, j, 0, M)] = 1;
            if (to_double(rng()) < p) edges[eidx(i, j, 1, M)] = 1;
        }
    return edges;
}

// ======================================================================
// Local MC bond update
// On average n_update_mean edges are selected (Poisson).
// Open edge:   flip to closed with prob q_open  = gamma*(1-p)
// Closed edge: flip to open   with prob q_close = gamma*p
// Mirrors Python local_mc_update().
// ======================================================================
static void local_mc_update(std::vector<uint8_t>& edges,
                             int total_edges,
                             double n_update_mean,
                             double p_target,
                             double gamma,
                             RNG& rng) {
    const int k = std::poisson_distribution<int>(n_update_mean)(rng);
    if (k == 0) return;
    const double q_open  = gamma * (1.0 - p_target);
    const double q_close = gamma * p_target;
    for (int s = 0; s < k; ++s) {
        const int idx = (int)(rng() % (unsigned)total_edges);
        const double r = to_double(rng());
        if (edges[idx] && r < q_open)   { edges[idx] = 0; }
        else if (!edges[idx] && r < q_close) { edges[idx] = 1; }
    }
}

// ======================================================================
// Walker arrays (struct-of-arrays for cache efficiency)
// pi[a], pj[a]   : wrapped grid coordinates
// wdx[a], wdy[a] : unwrapped displacements from initial position (for MSD)
// ======================================================================
static void init_walkers(std::vector<int32_t>& pi,
                          std::vector<int32_t>& pj,
                          const std::vector<uint8_t>& edges,
                          int M, int N, RNG& rng) {
    std::vector<std::pair<int,int>> valid;
    valid.reserve(M * M);
    for (int i = 0; i < M; ++i)
        for (int j = 0; j < M; ++j) {
            const int jw  = (j - 1 + M) % M;
            const int in_ = (i - 1 + M) % M;
            if (edges[eidx(i,   j,  0, M)] ||   // East
                edges[eidx(i,   jw, 0, M)] ||   // West
                edges[eidx(i,   j,  1, M)] ||   // South
                edges[eidx(in_, j,  1, M)])      // North
                valid.push_back({i, j});
        }
    if (valid.empty())
        throw std::runtime_error("No valid start nodes (all nodes isolated). "
                                 "Try larger p or smaller M.");
    const unsigned nv = (unsigned)valid.size();
    for (int a = 0; a < N; ++a) {
        pi[a] = valid[rng() % nv].first;
        pj[a] = valid[rng() % nv].second;
    }
}

// One Monte Carlo step for all N walkers (PBC, vectorized loop).
// Direction choice proportional to number of open bonds (k).
static void walkers_step(std::vector<int32_t>& pi,
                          std::vector<int32_t>& pj,
                          std::vector<int32_t>& wdx,
                          std::vector<int32_t>& wdy,
                          const std::vector<uint8_t>& edges,
                          int M, int N, RNG& rng) {
    for (int a = 0; a < N; ++a) {
        const int i   = pi[a];
        const int j   = pj[a];
        const int jw  = (j - 1 + M) % M;
        const int in_ = (i - 1 + M) % M;
        const int E   = edges[eidx(i,   j,  0, M)];
        const int S   = edges[eidx(i,   j,  1, M)];
        const int W   = edges[eidx(i,   jw, 0, M)];
        const int Nn  = edges[eidx(in_, j,  1, M)];
        const int k   = E + W + S + Nn;
        if (k == 0) continue;
        // Integer direction: pick uniformly in [0,k); k∈{1,2,3,4}
        // Bias for k=3 is 1/2^64 per call — negligible for physics.
        const int dir = (int)(rng() % (unsigned)k);
        if (dir < E) {
            pj[a]  = (j + 1) % M;
            wdx[a]++;
        } else if (dir < E + W) {
            pj[a]  = jw;
            wdx[a]--;
        } else if (dir < E + W + S) {
            pi[a]  = (i + 1) % M;
            wdy[a]++;
        } else {
            pi[a]  = in_;
            wdy[a]--;
        }
    }
}

// Traditional MSD from t=0: mean over particles of (wdx^2 + wdy^2)
static double sample_msd_t0(const std::vector<int32_t>& wdx,
                              const std::vector<int32_t>& wdy, int N) {
    double s = 0.0;
    for (int a = 0; a < N; ++a)
        s += static_cast<double>(wdx[a]) * wdx[a]
           + static_cast<double>(wdy[a]) * wdy[a];
    return s / N;
}

// ======================================================================
// Discrete lattice shell "area" for per-site G_s normalization.
// Counts integer (dx,dy) displacements with r in [edges[b], edges[b+1]) -- the
// exact number of reachable lattice sites per radial bin (PBC unfolded => the
// displacement lattice is translation invariant). Using the continuous ring
// area pi*(r_hi^2 - r_lo^2) instead is wrong at small r, where the achievable
// integer radii are sparse and quantized. Above rmax>threshold the continuous
// area is a negligible-error, much cheaper approximation, so we fall back to it
// there. Mirrors aggregate_plot_gs_localmc_pbc.py compute_shell_areas().
// ======================================================================
static std::vector<double> compute_gs_shell_areas(const std::vector<double>& edges) {
    const int nb = static_cast<int>(edges.size()) - 1;
    std::vector<double> areas((nb > 0) ? nb : 0, 0.0);
    if (nb <= 0) return areas;
    const double rmin = edges.front();
    const double rmax = edges.back();
    if (rmax <= 0.0) return areas;
    if (rmax > g_gs_lattice_rmax_threshold) {
        const double pi_val = std::acos(-1.0);
        for (int b = 0; b < nb; ++b)
            areas[b] = pi_val * (edges[b + 1] * edges[b + 1] - edges[b] * edges[b]);
        return areas;
    }
    const int max_r = static_cast<int>(std::ceil(rmax));
    for (int dx = -max_r; dx <= max_r; ++dx) {
        for (int dy = -max_r; dy <= max_r; ++dy) {
            const double r = std::sqrt(static_cast<double>(dx) * dx
                                     + static_cast<double>(dy) * dy);
            if (r < rmin || r >= rmax) continue;
            // np.searchsorted(edges, r, side="right") - 1
            int b = static_cast<int>(
                std::upper_bound(edges.begin(), edges.end(), r) - edges.begin()) - 1;
            if (b < 0) b = 0;
            else if (b >= nb) b = nb - 1;
            areas[b] += 1.0;
        }
    }
    return areas;
}

// ======================================================================
// ParticleAccumulator
// -----------------------------------------------------------------------
// On-the-fly accumulator for N-particle systems. Supports two modes
// controlled by the constructor flag do_gs:
//   do_gs=false : accumulates only multi-origin time-average MSD
//   do_gs=true  : additionally accumulates G_s(r,t) histograms (PBC)
//
// Scheduling mirrors gs_online.py GsOnTheFlyAccumulator:
//   stride = max(1, lag/max_live, available/n_origins_max)
//
// Memory: at most n_lags * max_live snapshots live simultaneously.
// Each snapshot holds 2 * N int32_t values (= 2*N*4 bytes).
// ======================================================================
class ParticleAccumulator {
public:
    struct LagResult {
        int64_t             lag_time;
        double              msd;          // multi-origin MSD
        int64_t             n_origins;
        // Gs (only filled when do_gs=true)
        std::vector<double> centers;
        std::vector<double> Gs;
        std::vector<double> edges;
        bool                log_bins   = false;
        double              norm       = 0.0;
        double              msd_from_gs= 0.0;
    };

    ParticleAccumulator(int N, int num_bins, bool do_gs,
                        const std::vector<int64_t>& lag_times,
                        int64_t max_time,
                        int n_origins_max, int max_live,
                        double rmax_factor = 5.0,
                        double rmax_exp    = 0.5,
                        bool   log_bins    = false,
                        double rmin        = 0.5)
        : N_(N), num_bins_(num_bins), do_gs_(do_gs)
    {
        int64_t total_origins = 0;
        for (int64_t lag : lag_times) {
            if (lag <= 0 || lag > max_time) continue;
            valid_lags_.push_back(lag);

            // Stride ensures:
            //   * at most max_live snapshots live simultaneously per lag
            //   * at most n_origins_max origins per lag
            const int64_t available = max_time - lag;
            const int64_t s_live = (max_live > 0) ? (lag / max_live) : 0;
            const int64_t s_orig = (n_origins_max > 0 && available > 0)
                                   ? (available / n_origins_max) : 0;
            const int64_t stride = std::max({(int64_t)1, s_live, s_orig});

            // Per-lag bin setup for PBC: rmax = rmax_factor * lag^rmax_exp
            // Default (0.5) suits normal diffusion; near p_c use rmax_exp~alpha/2.
            const double lag_rmax = rmax_factor * std::pow(static_cast<double>(lag), rmax_exp);
            // Cap effective bin count so bin_w never drops below g_min_bin_width
            // (avoids sub-lattice aliasing for small lag/rmax).
            const int    nb       = do_gs_
                ? std::max(1, std::min(num_bins_,
                      static_cast<int>(std::floor(lag_rmax / g_min_bin_width))))
                : num_bins_;
            const double bin_w    = lag_rmax / nb;
            const bool   use_log  = log_bins && (lag_rmax > rmin);

            LagData ld;
            ld.msd_sum       = 0.0;
            ld.n_valid       = 0;
            ld.lag_rmax      = lag_rmax;
            ld.bin_w         = bin_w;
            ld.log_bins      = use_log;
            ld.rmin          = rmin;
            ld.inv_log_ratio = use_log ? (nb / std::log(lag_rmax / rmin)) : 0.0;
            if (do_gs_) {
                ld.counts.assign(nb, 0.0);
                ld.edges.resize(nb + 1);
                ld.centers.resize(nb);
                if (use_log) {
                    const double log_r = std::log(lag_rmax / rmin);
                    for (int b = 0; b <= nb; ++b)
                        ld.edges[b] = rmin * std::exp(log_r * b / nb);
                    for (int b = 0; b < nb; ++b)
                        ld.centers[b] = rmin * std::exp(log_r * (b + 0.5) / nb);
                } else {
                    for (int b = 0; b <= nb; ++b)
                        ld.edges[b] = bin_w * b;
                    for (int b = 0; b < nb; ++b)
                        ld.centers[b] = 0.5 * (ld.edges[b] + ld.edges[b + 1]);
                }
            }
            lag_data_[lag] = std::move(ld);

            // Build schedule
            int64_t t0 = 0, n_org = 0;
            while (t0 + lag <= max_time) {
                save_schedule_[t0].push_back(lag);
                const int64_t t_end = t0 + lag;
                compute_schedule_[t_end].push_back({lag, t0});
                action_times_.insert(t0);
                action_times_.insert(t_end);
                t0 += stride;
                ++n_org;
            }
            total_origins += n_org;
        }
        std::cerr << "[ParticleAccumulator] " << valid_lags_.size()
                  << " lags, ~" << total_origins
                  << " total origins per run (do_gs=" << (do_gs_ ? "yes" : "no") << ")\n";
    }

    // Call at the start of each run (t=0 state).
    void begin_run(const std::vector<int32_t>& wdx,
                   const std::vector<int32_t>& wdy) {
        buffers_.clear();
        for (int64_t lag : valid_lags_) buffers_[lag] = {};
        auto it = save_schedule_.find(0);
        if (it != save_schedule_.end()) {
            Snap snap; snap.dx = wdx; snap.dy = wdy;
            for (int64_t lag : it->second)
                buffers_[lag][0] = snap;
        }
    }

    // Call every timestep t >= 1.
    void on_timestep(int64_t t,
                     const std::vector<int32_t>& wdx,
                     const std::vector<int32_t>& wdy) {
        if (action_times_.find(t) == action_times_.end()) return;

        // 1) Save snapshots scheduled at t
        {
            auto it = save_schedule_.find(t);
            if (it != save_schedule_.end()) {
                Snap snap; snap.dx = wdx; snap.dy = wdy;
                for (int64_t lag : it->second)
                    buffers_[lag][t] = snap;
            }
        }

        // 2) Compute displacements and accumulate
        {
            auto it = compute_schedule_.find(t);
            if (it != compute_schedule_.end()) {
                for (size_t _i = 0; _i < it->second.size(); ++_i) {
                    const int64_t lag = it->second[_i].first;
                    const int64_t t0  = it->second[_i].second;
                    auto& buf      = buffers_[lag];
                    auto  snap_it  = buf.find(t0);
                    if (snap_it == buf.end()) continue;
                    const Snap& snap = snap_it->second;

                    double r2_sum = 0.0;
                    LagData& ld = lag_data_[lag];
                    const double lag_rmax  = ld.lag_rmax;
                    const double bin_w     = ld.bin_w;
                    const bool   gs_log    = ld.log_bins;
                    const double gs_rmin   = ld.rmin;
                    const double gs_inv_lr = ld.inv_log_ratio;
                    const int    lag_nb    = static_cast<int>(ld.counts.size());

                    for (int a = 0; a < N_; ++a) {
                        const double ddx = static_cast<double>(wdx[a] - snap.dx[a]);
                        const double ddy = static_cast<double>(wdy[a] - snap.dy[a]);
                        const double r2  = ddx * ddx + ddy * ddy;
                        r2_sum += r2;
                        if (do_gs_) {
                            const double r = std::sqrt(r2);
                            int b = -1;
                            if (gs_log) {
                                if (r >= gs_rmin && r < lag_rmax)
                                    b = static_cast<int>(std::log(r / gs_rmin) * gs_inv_lr);
                            } else {
                                if (r < lag_rmax) {
                                    b = static_cast<int>(r / bin_w);
                                    if (b >= lag_nb) b = lag_nb - 1;
                                }
                            }
                            if (b >= 0 && b < lag_nb) ld.counts[b] += 1.0;
                        }
                    }
                    ld.msd_sum += r2_sum / N_;
                    ld.n_valid += 1;
                    buf.erase(snap_it);  // release snapshot memory
                }
            }
        }
    }

    // Finalize: normalize and return results for all valid lags.
    std::vector<LagResult> finalize() const {
        std::vector<LagResult> out;
        for (int64_t lag : valid_lags_) {
            const auto& ld = lag_data_.at(lag);
            if (ld.n_valid == 0) continue;

            LagResult res;
            res.lag_time  = lag;
            res.msd       = ld.msd_sum / ld.n_valid;
            res.n_origins = static_cast<int64_t>(ld.n_valid);

            if (do_gs_ && !ld.counts.empty()) {
                const double n  = static_cast<double>(ld.n_valid);
                const int    nb = static_cast<int>(ld.counts.size());
                res.edges    = ld.edges;
                res.centers  = ld.centers;
                res.log_bins = ld.log_bins;
                res.Gs.resize(nb);
                // Per-site normalization: divide by the discrete lattice shell
                // count (exact reachable-site count per radial bin), not the
                // continuous ring area. norm/MSD use prob-mass directly so they
                // are independent of the shell-area convention.
                const std::vector<double> shell = compute_gs_shell_areas(ld.edges);
                double norm = 0.0, msd_gs = 0.0;
                for (int b = 0; b < nb; ++b) {
                    const double avg_c = ld.counts[b] / n;
                    const double pm    = avg_c / N_;              // prob mass per bin
                    const double gs    = (shell[b] > 1e-30) ? pm / shell[b] : 0.0;
                    res.Gs[b]   = gs;
                    norm       += pm;
                    msd_gs     += ld.centers[b] * ld.centers[b] * pm;
                }
                res.norm        = norm;
                res.msd_from_gs = msd_gs;
            }
            out.push_back(std::move(res));
        }
        return out;
    }

    bool empty() const { return valid_lags_.empty(); }

private:
    struct Snap { std::vector<int32_t> dx, dy; };
    struct LagData {
        double  msd_sum       = 0.0;
        int64_t n_valid       = 0;
        double  lag_rmax      = 0.0;
        double  bin_w         = 0.0;
        bool    log_bins      = false;
        double  rmin          = 0.5;
        double  inv_log_ratio = 0.0;   // num_bins / log(rmax/rmin), precomputed
        std::vector<double> counts;   // size num_bins (do_gs only)
        std::vector<double> edges;
        std::vector<double> centers;
    };

    int  N_;
    int  num_bins_;
    bool do_gs_;

    std::vector<int64_t>                 valid_lags_;
    std::unordered_map<int64_t, LagData> lag_data_;

    std::unordered_map<int64_t, std::vector<int64_t>>                       save_schedule_;
    std::unordered_map<int64_t, std::vector<std::pair<int64_t,int64_t>>>    compute_schedule_;
    std::unordered_set<int64_t>                                              action_times_;

    std::unordered_map<int64_t,
        std::unordered_map<int64_t, Snap>>                                   buffers_;
};

// ======================================================================
// Save functions
// ======================================================================

// Multi-origin MSD
static void save_mmsd(const std::vector<ParticleAccumulator::LagResult>& results,
                      const Combo& c, int run_idx) {
    const std::string fname =
        g_out_dir_mmsd + "/MMSD_localmc_pbc_" + make_tag(c, run_idx) + ".txt";
    std::ofstream f(fname);
    if (!f.is_open()) {
        std::cerr << "[error] cannot open " << fname << "\n";
        return;
    }
    char buf[256];
    f << "# Multi-origin time-average MSD -- dynamic mu-model, LOCAL MC, PBC\n";
    std::snprintf(buf, sizeof(buf),
        "# M=%d, p=%.3f, mode=%s, tau_update=%d, gamma=%d, run=%d\n",
        c.m, c.p, c.mode_name, c.flip_every, c.gamma, run_idx + 1);
    f << buf;
    std::snprintf(buf, sizeof(buf),
        "# N_PARTICLES=%d, MAX_TIME=%lld\n", g_n_particles, (long long)g_max_time);
    f << buf;
    std::snprintf(buf, sizeof(buf),
        "# MMSD_N_ORIGINS_MAX=%d, MMSD_MAX_LIVE=%d\n", g_mmsd_n_origins, g_mmsd_max_live);
    f << buf;
    f << "# lag_time  msd_multiorigin  n_origins\n";
    for (const auto& r : results) {
        std::snprintf(buf, sizeof(buf), "%12lld %.12e %6lld\n",
                      (long long)r.lag_time, r.msd, (long long)r.n_origins);
        f << buf;
    }
    std::cerr << "[mmsd] saved " << fname << "\n";
}

// G_s(r,t)
static void save_gs(const std::vector<ParticleAccumulator::LagResult>& results,
                    const Combo& c, int run_idx) {
    const std::string fname =
        g_out_dir_gs + "/Gs_localmc_pbc_" + make_tag(c, run_idx) + ".txt";
    std::ofstream f(fname);
    if (!f.is_open()) {
        std::cerr << "[error] cannot open " << fname << "\n";
        return;
    }
    char buf[512];
    f << "# 2D self-part van Hove G_s(r,t) -- dynamic mu-model, LOCAL MC, PBC\n";
    f << "# G_s per-site normalized: divided by the discrete lattice shell count\n"
         "# (exact reachable-site count per radial bin; continuous ring area for rmax>1500)\n";
    std::snprintf(buf, sizeof(buf),
        "# M=%d, p=%.3f, mode=%s, tau_update=%d, gamma=%d, run=%d\n",
        c.m, c.p, c.mode_name, c.flip_every, c.gamma, run_idx + 1);
    f << buf;
    std::snprintf(buf, sizeof(buf),
        "# N_PARTICLES=%d, MAX_TIME=%lld\n", g_n_particles, (long long)g_max_time);
    f << buf;
    for (const auto& r : results) {
        if (r.Gs.empty()) continue;
        std::snprintf(buf, sizeof(buf),
            "# lag_time=%lld  binning=%s  normalization=per_site_lattice  "
            "rmin=%.17g  rmax=%.17g  n_bins=%d  "
            "n_valid=%lld  norm=%.6f  MSD_direct=%.6e  MSD_Gs=%.6e\n",
            (long long)r.lag_time, r.log_bins ? "log" : "uniform",
            r.edges.front(), r.edges.back(), (int)r.centers.size(), (long long)r.n_origins,
            r.norm, r.msd, r.msd_from_gs);
        f << buf;
        for (int b = 0; b < (int)r.centers.size(); ++b) {
            std::snprintf(buf, sizeof(buf), "%.9e %.12e\n", r.centers[b], r.Gs[b]);
            f << buf;
        }
    }
    std::cerr << "[gs] saved " << fname << "\n";

    // Also save a compact MSD-from-Gs table
    const std::string msd_path =
        g_out_dir_gs + "/MSD_Gs_localmc_pbc_" + make_tag(c, run_idx) + ".txt";
    std::ofstream fm(msd_path);
    fm << "# lag_time  n_valid  MSD_direct  MSD_from_Gs  diff\n";
    for (const auto& r : results) {
        if (r.Gs.empty()) continue;
        const double diff = r.msd_from_gs - r.msd;
        std::snprintf(buf, sizeof(buf), "%10lld %5lld %.12e %.12e %+.3e\n",
                      (long long)r.lag_time, (long long)r.n_origins,
                      r.msd, r.msd_from_gs, diff);
        fm << buf;
    }
    std::cerr << "[gs] saved " << msd_path << "\n";
}

// ======================================================================
// RNG seed
// seed: splitmix64-style hash of (seed_base, m, round(p*1000), flip_every, run_idx+1)
// Using multiplicative hashing to avoid collisions from simple addition.
// ======================================================================
static uint64_t build_run_seed(const Combo& c, int run_idx) {
    uint64_t h = static_cast<uint64_t>(g_seed_base);
    h ^= static_cast<uint64_t>(c.m)                                    * 0x9e3779b97f4a7c15ULL;
    h ^= static_cast<uint64_t>(std::llround(c.p * 1000))               * 0x6c62272e07bb0142ULL;
    h ^= static_cast<uint64_t>(c.flip_every)                           * 0xbf58476d1ce4e5b9ULL;
    h ^= static_cast<uint64_t>(run_idx + 1)                            * 0x94d049bb133111ebULL;
    // splitmix64 finaliser
    h ^= h >> 30; h *= 0xbf58476d1ce4e5b9ULL;
    h ^= h >> 27; h *= 0x94d049bb133111ebULL;
    h ^= h >> 31;
    return h;
}

// ======================================================================
// Ensemble MSD save (single origin t=0)
// ======================================================================
static void save_emsd(const std::vector<std::pair<int64_t,double> >& data,
                      const Combo& c, int run_idx) {
    const std::string fname =
        g_out_dir_emsd + "/EMSD_localmc_pbc_" + make_tag(c, run_idx) + ".txt";
    std::ofstream f(fname);
    if (!f.is_open()) {
        std::cerr << "[error] cannot open " << fname << "\n";
        return;
    }
    char buf[256];
    f << "# Ensemble MSD (single origin t=0) -- dynamic mu-model, LOCAL MC, PBC\n";
    std::snprintf(buf, sizeof(buf),
        "# M=%d, p=%.3f, mode=%s, tau_update=%d, gamma=%d, run=%d\n",
        c.m, c.p, c.mode_name, c.flip_every, c.gamma, run_idx + 1);
    f << buf;
    std::snprintf(buf, sizeof(buf),
        "# N_PARTICLES=%d, MAX_TIME=%lld\n", g_n_particles, (long long)g_max_time);
    f << buf;
    f << "# t  MSD_all\n";
    for (std::size_t i = 0; i < data.size(); ++i) {
        std::snprintf(buf, sizeof(buf), "%12lld %.12e\n",
                      (long long)data[i].first, data[i].second);
        f << buf;
    }
    std::cerr << "[emsd] saved " << fname << "\n";
}

// ======================================================================
// Main simulation
// ======================================================================
static void simulate_one_run(const Combo& c, int run_idx) {
    fprintf(stderr,
        "\n==== (M=%d, p=%.3f, mode=%s, tau_update=%d, gamma=%d, run=%d) ====\n",
        c.m, c.p, c.mode_name, c.flip_every, c.gamma, run_idx + 1);

    const int    N   = g_n_particles;
    const int    M   = c.m;
    const int    total_edges    = M * M * 2;
    const double n_update_mean  =
        (c.flip_every > 0) ? static_cast<double>(total_edges) / c.flip_every : 0.0;
    fprintf(stderr, "[info] total_edges=%d, n_update_mean=%.1f per step\n",
            total_edges, n_update_mean);

    // --- sample times (linear head up to g_linear_cutoff, then log tail) ---
    const std::vector<int64_t> sample_times =
        build_sample_times(g_max_time, g_linear_cutoff, g_n_log_samples);
    fprintf(stderr, "[info] sample_times: %zu points, %lld to %lld\n",
            sample_times.size(), (long long)sample_times.front(),
            (long long)sample_times.back());

    // --- multi-origin MSD accumulator ---
    std::unique_ptr<ParticleAccumulator> mmsd_accum;
    if (g_do_mmsd) {
        const auto lags = select_lag_times(sample_times, g_mmsd_n_lags);
        mmsd_accum.reset(new ParticleAccumulator(
            N, 0, /*do_gs=*/false, lags, g_max_time,
            g_mmsd_n_origins, g_mmsd_max_live));
        fprintf(stderr, "[mmsd] %zu lag times selected\n", lags.size());
    }

    // --- online G_s accumulator ---
    std::unique_ptr<ParticleAccumulator> gs_accum;
    if (g_do_gs) {
        const auto lags = select_lag_times(sample_times, g_gs_n_lags);
        gs_accum.reset(new ParticleAccumulator(
            N, g_gs_num_bins, /*do_gs=*/true, lags, g_max_time,
            g_gs_n_origins, g_gs_max_live,
            g_gs_rmax_factor, g_gs_rmax_exp,
            g_gs_log_bins, g_gs_rmin));
        fprintf(stderr, "[gs] %zu lag times selected\n", lags.size());
    }

    // --- RNG and initial state ---
    const uint64_t seed = build_run_seed(c, run_idx);
    RNG rng(seed);
    fprintf(stderr, "[run %d] seed=%llu\n", run_idx + 1, (unsigned long long)seed);

    fprintf(stderr, "[run %d] building initial edges...\n", run_idx + 1);
    auto edges = build_edges(M, c.p, rng);

    fprintf(stderr, "[run %d] initializing walkers...\n", run_idx + 1);
    std::vector<int32_t> pi(N), pj(N);
    std::vector<int32_t> wdx(N, 0), wdy(N, 0);
    init_walkers(pi, pj, edges, M, N, rng);

    // --- register t=0 with accumulators ---
    if (mmsd_accum) mmsd_accum->begin_run(wdx, wdy);
    if (gs_accum)   gs_accum->begin_run(wdx, wdy);

    // --- ensemble MSD (single origin t=0) setup ---
    std::unordered_set<int64_t> emsd_sample_set;
    std::vector<std::pair<int64_t,double> > emsd_data;
    if (g_do_emsd) {
        for (std::size_t i = 0; i < sample_times.size(); ++i)
            emsd_sample_set.insert(sample_times[i]);
        emsd_data.reserve(sample_times.size());
        emsd_data.push_back(std::make_pair((int64_t)0, 0.0));  // t=0: MSD=0
    }

    // --- main loop ---
    const int64_t print_stride = std::max((int64_t)1, g_max_time / 10);

    fprintf(stderr, "[run %d] starting main loop...\n", run_idx + 1);

    for (int64_t t = 1; t <= g_max_time; ++t) {
        // 1) Local MC bond update
        if (n_update_mean > 0.0)
            local_mc_update(edges, total_edges, n_update_mean, c.p, c.gamma, rng);

        // 2) Walker step
        walkers_step(pi, pj, wdx, wdy, edges, M, N, rng);

        // 3) Multi-origin MSD and G_s on-the-fly
        if (mmsd_accum) mmsd_accum->on_timestep(t, wdx, wdy);
        if (gs_accum)   gs_accum->on_timestep(t, wdx, wdy);

        // 3b) Ensemble MSD from t=0 (sample at designated times)
        if (g_do_emsd && emsd_sample_set.count(t))
            emsd_data.push_back(std::make_pair(t, sample_msd_t0(wdx, wdy, N)));

        // 4) Progress
        if (t % print_stride == 0)
            fprintf(stderr, "[M=%d, p=%.3f, mode=%s, run=%d] t=%lld/%lld\n",
                    M, c.p, c.mode_name, run_idx + 1,
                    (long long)t, (long long)g_max_time);
    }

    // --- save results ---
    ensure_dirs();

    if (g_do_emsd && !emsd_data.empty())
        save_emsd(emsd_data, c, run_idx);

    if (mmsd_accum) {
        const auto results = mmsd_accum->finalize();
        if (!results.empty()) save_mmsd(results, c, run_idx);
        else fprintf(stderr, "[mmsd] warning: no valid results\n");
    }
    if (gs_accum) {
        const auto results = gs_accum->finalize();
        if (!results.empty()) save_gs(results, c, run_idx);
        else fprintf(stderr, "[gs] warning: no valid results\n");
    }
}

// ======================================================================
// main  — CLI argument parser
// ======================================================================
static void print_usage(const char* prog) {
    fprintf(stderr,
        "Usage: %s --m M --p P --tau TAU --gamma G --run RUN [options]\n"
        "\n"
        "Required:\n"
        "  --m M          lattice size (M x M)\n"
        "  --p P          bond probability\n"
        "  --tau TAU      local MC update interval (bonds updated per step = M*M*2/TAU)\n"
        "  --gamma G      MC rate factor\n"
        "  --run RUN      run index (1-based, used in output filename and seed)\n"
        "\n"
        "Optional:\n"
        "  --mode NAME    mode label for output filename (default: custom)\n"
        "  --max-time T   total simulation steps (default: 100000000)\n"
        "  --linear-cutoff C  record every step for t<=C, log-spaced after (default: 256)\n"
        "  --log-samples N  number of log-spaced sample points after cutoff (default: 800)\n"
        "  --n-particles N  number of walkers (default: 1000)\n"
        "  --runs-dir DIR   output base dir (default: outputs_dynamic_mu)\n"
        "  --seed-base S  RNG seed base (default: 7)\n"
        "  --no-emsd      disable ensemble MSD from t=0 (default: enabled)\n"
        "  --no-mmsd      disable multi-origin MMSD (default: disabled)\n"
        "  --do-mmsd      enable multi-origin MMSD\n"
        "  --no-gs        disable G_s(r,t) computation (default: disabled)\n"
        "  --do-gs        enable G_s(r,t) computation\n"
        "  --mmsd-lags N  number of lag times for MMSD (default: 60)\n"
        "  --mmsd-origins N  max origins per lag (default: 2000)\n"
        "  --mmsd-max-live N  max live snapshots per lag (default: 5)\n"
        "  --gs-bins N    number of histogram bins (default: 300)\n"
        "  --gs-lags N    number of lag times for Gs (default: 30)\n"
        "  --gs-origins N   max origins per lag (default: 10000)\n"
        "  --gs-max-live N  max live snapshots per lag (default: 50)\n"
        "  --gs-rmax-factor F  rmax(lag)=F*lag^E factor  (default: 5.0)\n"
        "  --gs-rmax-exp E     rmax(lag)=F*lag^E exponent (default: 0.5; near p_c use ~alpha/2)\n"
        , prog);
}

int main(int argc, char* argv[]) {
    fprintf(stderr,
        "== Dynamic lattice random walk (mu-model, LOCAL MC bond update, PBC) ==\n");

    Combo c;
    int run_idx = -1;   // 0-based internally; user passes 1-based via --run
    std::string mode_name_storage = "custom";
    std::string runs_dir = "outputs_dynamic_mu";

    bool got_m   = false, got_p   = false;
    bool got_tau = false, got_gamma= false, got_run = false;

    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto next = [&]() -> const char* {
            if (i + 1 >= argc) {
                fprintf(stderr, "[error] %s requires a value\n", argv[i]);
                std::exit(1);
            }
            return argv[++i];
        };
        if      (a == "--m")           { c.m          = std::atoi(next()); got_m    = true; }
        else if (a == "--p")           { c.p          = std::atof(next()); got_p    = true; }
        else if (a == "--tau")         { c.flip_every = std::atoi(next()); got_tau  = true; }
        else if (a == "--gamma")       { c.gamma      = std::atoi(next()); got_gamma= true; }
        else if (a == "--run")         { run_idx      = std::atoi(next()) - 1; got_run = true; }
        else if (a == "--mode")        { mode_name_storage = next(); }
        else if (a == "--max-time")       { g_max_time       = std::atoll(next()); }
        else if (a == "--linear-cutoff")  { g_linear_cutoff  = std::atoll(next()); }
        else if (a == "--log-samples")    { g_n_log_samples  = std::atoi(next()); }
        else if (a == "--n-particles")    { g_n_particles    = std::atoi(next()); }
        else if (a == "--runs-dir")    { runs_dir          = next(); }
        else if (a == "--seed-base")   { g_seed_base       = std::atoi(next()); }
        else if (a == "--no-mmsd")     { g_do_mmsd         = false; }
        else if (a == "--do-mmsd")     { g_do_mmsd         = true;  }
        else if (a == "--no-gs")       { g_do_gs           = false; }
        else if (a == "--do-gs")       { g_do_gs           = true;  }
        else if (a == "--no-emsd")     { g_do_emsd         = false; }
        else if (a == "--mmsd-lags")   { g_mmsd_n_lags     = std::atoi(next()); }
        else if (a == "--mmsd-origins"){ g_mmsd_n_origins  = std::atoi(next()); }
        else if (a == "--mmsd-max-live"){ g_mmsd_max_live  = std::atoi(next()); }
        else if (a == "--gs-bins")     { g_gs_num_bins     = std::atoi(next()); }
        else if (a == "--gs-lags")     { g_gs_n_lags       = std::atoi(next()); }
        else if (a == "--gs-origins")  { g_gs_n_origins    = std::atoi(next()); }
        else if (a == "--gs-max-live") { g_gs_max_live     = std::atoi(next()); }
        else if (a == "--gs-rmax-factor"){ g_gs_rmax_factor = std::atof(next()); }
        else if (a == "--gs-rmax-exp")  { g_gs_rmax_exp    = std::atof(next()); }
        else if (a == "--gs-log-bins")     { g_gs_log_bins     = true;  }
        else if (a == "--no-gs-log-bins")  { g_gs_log_bins     = false; }
        else if (a == "--gs-rmin")         { g_gs_rmin         = std::atof(next()); }
        else if (a == "--help" || a == "-h") { print_usage(argv[0]); return 0; }
        else { fprintf(stderr, "[warn] unknown argument: %s\n", a.c_str()); }
    }

    // Validate required args
    if (!got_m || !got_p || !got_tau || !got_gamma || !got_run) {
        fprintf(stderr, "[error] missing required arguments.\n");
        print_usage(argv[0]);
        return 1;
    }

    c.mode_name    = mode_name_storage.c_str();
    g_out_dir_mmsd = runs_dir + "/mmsd_all_localmc_pbc";
    g_out_dir_gs   = runs_dir + "/gs_all_localmc_pbc";
    g_out_dir_emsd = runs_dir + "/emsd_all_localmc_pbc";

    fprintf(stderr, "[info] M=%d, p=%.3f, tau=%d, gamma=%d, run=%d\n",
            c.m, c.p, c.flip_every, c.gamma, run_idx + 1);
    fprintf(stderr, "[info] mode=%s, max_time=%lld, n_particles=%d\n",
            c.mode_name, (long long)g_max_time, g_n_particles);
    fprintf(stderr, "[info] out_mmsd=%s\n", g_out_dir_mmsd.c_str());
    fprintf(stderr, "[info] out_gs=%s\n",   g_out_dir_gs.c_str());

    simulate_one_run(c, run_idx);
    return 0;
}
