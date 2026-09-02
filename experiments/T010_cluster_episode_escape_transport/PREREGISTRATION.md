# T010 Phase-B preregistration (frozen before production outcomes)

**Freeze timestamp:** 2026-09-02 Asia/Shanghai
**Status:** Frozen pending independent review. No Phase-B trajectory or transport outcome has been generated.

## Fixed scope and sampling

- PBC square lattice: `M=200`, `p=0.38`, `gamma=1`, and only `tau_bond=1000, 10000`.
- Sixteen independent run IDs (1--16) per tau. Run ID is the sole outer uncertainty unit; eight selected walkers (IDs 0--7) per run share one lattice history and are not replicates.
- Common horizon: `H=100000`. The blind scout had q90 completed duration 562.5 (tau=1000) and 3396.4 (tau=10000), versus mean censoring 0.00271 and 0.01578. No transport outcome entered this decision.

## Exact episode definition

At `t=0`, freeze `C_0=C(X_0,B_0)` using the initialized bond state. At each later integer time, the simulator renews bonds to `B_t`, moves the walker to `X_t`, and only then tests membership in the unchanged reference set. The episode ends only when `X_t` is outside that set, with `T_n=t_(n+1)-t_n`; then `C_(n+1)=C(X_(t_(n+1)),B_(t_(n+1)))` is frozen from this same post-renewal/post-walker state. Bond changes or instantaneous-component changes alone never end an episode.

An unescaped final episode has `right_censored=1`, end time `H`, and observed duration `H-t_n`. Finite non-winding components receive a bond-consistent unwrapped radius of gyration; a winding PBC component receives `NaN` rather than a coordinate-dependent radius.

## Fixed source, records, and command

Compile with `D001_SOURCE_CODE_ID` set to the frozen commit. For each listed tau and run ID execute:

```bash
./t010_simulator --m 200 --p 0.38 --tau "$tau" --gamma 1 --run "$run" \
  --max-time 100000 --n-particles 8 --episode-walkers 8 \
  --episode-output "production/raw/tau_${tau}/run$(printf '%02d' "$run")" \
  --runs-dir "production/emsd/tau_${tau}/run$(printf '%02d' "$run")"
```

`episodes_runNN.csv` records all required episode fields: IDs, times, initial size/radius, duration, net and squared unwrapped displacement, next initial size, and censoring. `episode_age_runNN.csv` records every integer-age internal displacement, including age zero. The simulator's per-run EMSD supplies the independent direct estimate.

## Censoring and uncertainty

Survival and discrete hazard use all episode starts with a clustered Kaplan--Meier calculation: `h(t)=d(t)/Y(t)`, where `d(t)` is completed escape count at duration `t` and `Y(t)` excludes episodes censored before `t`. The reported mean is the restricted KM mean through `H`, never called an unqualified infinite-horizon mean. Every condition-level estimate is an average of 16 per-run estimates with 10,000 resamples of run IDs.

Size bins are frozen dyadically: `[1]`, `[2,3]`, `[4,7]`, ..., `[8192,16383]`. Report a bin only with at least 800 completed episodes across at least 12 run IDs; never merge or alter bins.

## Fixed decomposition and closure

At every time use `A(t)=sum_{n<N(t)} Delta R_n` and `Y(t)=X_t-X_{t_N(t)}`. Verify pathwise `X_t-X_0=A(t)+Y(t)` and ensemble `M_direct=M_escape+M_internal+M_cross`; the cross term cannot be omitted.

For completed increments, use the fixed Bartlett correlation sum through lag 32: `Sigma=E|Delta R|^2 + 2 sum_{m=1}^{32}(1-m/33) E[Delta R_0 dot Delta R_m]`. Each lag covariance is first calculated separately in each chronological sequence with a fixed `(run_id, walker_id)`; a pair with endpoints from different walkers or different runs is excluded, even if files are concatenated. At lag `m`, form each eligible walker-specific mean from its own completed increment pairs, combine eligible walker-specific means into that run's term with equal walker weight, then combine the resulting run-level terms across run IDs. The primary finite-horizon closure is `4 D_episode=Sigma/restricted_mean_escape_time_H`; the uncorrelated version is diagnostic only. Per-run direct `D_direct_H` is one quarter of the unweighted OLS slope with intercept of single-origin EMSD on all simulator sample times in `[25000,100000]`.

## Frozen PASS/FAIL

PASS requires every item below at both tau values; otherwise return a closure NO-GO without new cutoff, fit, observable, or parameter condition.

1. Pathwise residuals are zero in integer coordinates and ensemble residual is at most `1e-12 max(1,M_direct)`.
2. Each of 16 runs has at least 50 completed episodes and the upper end of the 95% run-bootstrap terminal-survival interval is at most 0.05.
3. The two-sided 95% run-bootstrap interval of `D_episode-D_direct_H` contains zero.
4. Define `t_min` as the earliest minimizer of direct alpha over `[100,10000]`, using fixed centered adjacent-sample log differences. Define `t_rec` as the earliest later sample with `alpha(t)>=alpha(t_min)+0.25[1-alpha(t_min)]`. Reconstructed alpha must match direct alpha; the internal local exponent must decrease by at least 0.10 from `t=100` to `t_min`, and `M_escape>=M_internal` at `t_rec`. No `t_rec` is a FAIL.

This protocol does not revive the closed T007/T008/T009 routes or make a single-bond causal claim.
