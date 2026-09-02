# T011 alpha-resolution preregistration (frozen before alpha outcomes)

**Freeze date:** 2026-09-02 Asia/Shanghai  
**Status:** Design only. No production trajectory, EMSD curve, alpha curve, or
alpha decision has been generated or examined for this task.

## Question and bounded scope

The sole question is whether an independently replicated direct-MSD measurement
exhibits a statistically resolved, sustained decrease followed later by a
sustained increase of its logarithmic slope.  The design is restricted to the
2D dynamic PBC model with `M=200`, `p=0.38`, `gamma=1`,
`tau_bond=(1000,10000)`, and `H=100000`.  It is not an asymptotic-diffusion,
episode-closure, causal, or generality test.

T010 files, run IDs, results, cutoffs, and outcome-seen alpha values are
excluded from every T011 decision.  T011 uses only new run IDs and direct EMSD
output from a fresh production campaign after this protocol is independently
approved.

## Fixed source, independent runs, and command

The simulator source is `simulation/dynamic_pbc/main_localmc_pbc_t002.cpp` at
commit `6b4c7e0` with SHA-256
`bb9e35267b773279374e862df606dee56a693d66a6e15ef06561a1c62a58e137`; compile it with
`D001_SOURCE_CODE_ID="6b4c7e0"`.  The 32 independent lattice/RNG run IDs per
condition are exactly 101--132.  A run ID is the sole outer uncertainty unit.
Each run contains 64 walkers, which are averaged only within that run and are
never resampled as independent replicates.

For every fixed `(tau, run)` execute exactly:

```bash
./t011_simulator --m 200 --p 0.38 --tau "$tau" --gamma 1 --run "$run" \
  --max-time 100000 --n-particles 64 --linear-cutoff 1024 --log-samples 1600 \
  --runs-dir "production/raw/tau_${tau}/run$(printf '%03d' "$run")"
```

No `--no-emsd`, `--do-mmsd`, `--do-gs`, episode, trajectory, static, or
unlisted sampling flag is permitted in production.  Preserve the compiler
command, simulator SHA-256, source SHA-256, command string, metadata/header,
and SHA-256 of every raw EMSD file.  A missing, duplicate, malformed, or
nonmatching run-ID curve is a data-integrity failure and hence NO-GO; do not
replace a run or alter a parameter after inspecting a curve.

## Fixed curve construction and sampling

For run `r`, let `M_r(t)` be the simulator's single-origin EMSD, already
averaged over its 64 walkers.  At every common simulator sample time, form the
condition curve by equal run weight:

\[
\bar M(t)=\frac1{32}\sum_{r=101}^{132} M_r(t).
\]

All run curves must share the exact sample-time grid.  The reported smooth
local exponent at an eligible center time `t` is the unweighted OLS slope of
`log \bar M(t')` against `log t'` for all simulator sample times in
`[t/10^0.15,t*10^0.15]`; at least nine positive samples are required.  This
curve is descriptive only.  It replaces any adjacent-sample finite difference
and no pointwise minimum is a decision statistic.

For the decision, define eight fixed renewal-scaled blocks with edges

\[
u=t/\tau_{\rm bond}\in
(0.05,0.10,0.20,0.40,0.80,1.60,3.20,6.40,10.0).
\]

For block `j=1,...,8`, `a_j` is the unweighted OLS slope of
`log \bar M(t)` versus `log t` using every positive common sample time strictly
inside that block.  Each block must contain at least nine samples; otherwise
the condition is NO-GO.  These intervals are fixed from the renewal time scale
and the computational horizon, not from an alpha outcome.

## Fixed uncertainty procedure

Use exactly 10,000 bootstrap resamples of the 32 complete run-level curves,
with one draw index applied to all times of a curve.  For each resample,
recompute `\bar M(t)`, the smooth local-exponent curve, and all eight block
slopes.  Report 2.5/97.5 percentile **pointwise** bands for `\bar M(t)` and
the descriptive local exponent.

For the PASS test, calculate the following 16 prespecified signed contrasts
for each valley index `j=3,4,5,6`:

\[
(a_{j-2}-a_{j-1}),\quad(a_{j-1}-a_j),\quad
(a_{j+1}-a_j),\quad(a_{j+2}-a_{j+1}).
\]

Let `c_k` denote all 16 observed contrasts and `c_k^(b)` their bootstrap
values.  Let `q` be the 97.5th percentile of
`max_k[c_k-c_k^(b)]` across the 10,000 resamples.  The simultaneous one-sided
lower confidence bound for contrast `k` is `L_k=c_k-q`.  This single max-T
correction covers every possible preregistered valley index and all four
directions at once.

## Fixed sustained decrease--increase criterion

Set the scientifically non-negligible slope change to `delta=0.10`.  A
condition passes only if there is at least one `j` in `{3,4,5,6}` for which all
four simultaneous lower bounds satisfy

\[
L_{j-2,j-1},L_{j-1,j},L_{j,j+1},L_{j+1,j+2}\geq 0.10.
\]

Thus a pass requires two successive resolved decreases and two successive
resolved later increases over five fixed, adjacent 0.301-decade
renewal-scaled blocks.  A single-sample dip, a one-block reversal, an
uncorrected pointwise band, or a different chosen time window cannot pass.

The protocol receives overall **PASS** only if both tau conditions separately
pass the preceding criterion and all integrity requirements hold.  Otherwise
it returns **NO-GO for the alpha-resolution claim**.  A NO-GO does not affect
T010's already reviewed finite-horizon closure.

## Frozen outputs and interpretation boundary

After authorized production, write:

- `production/analysis/msd_alpha_curves.csv` — condition mean and pointwise
  bootstrap bands for MSD and descriptive local alpha;
- `production/analysis/alpha_block_contrasts.csv` — all eight block slopes,
  all 16 contrasts, and simultaneous lower bounds;
- `production/analysis/alpha_decision.csv` — integrity gates, condition-level
  PASS/NO-GO, and the overall decision;
- `production/analysis/provenance.json` — source/build/raw-output hashes and
  the frozen command.

A PASS resolves only the stated sustained-alpha diagnostic at this scope.  It
does not establish an episode mechanism, causality, `D_infinity`, or
generality beyond these two conditions.
