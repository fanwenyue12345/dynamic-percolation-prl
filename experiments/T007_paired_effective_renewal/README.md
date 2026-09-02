# T007 Stage A — paired effective-renewal intervention preregistration

## Scientific question and hypothesis

Does a single renewal matter for transport only when it changes the connected component accessible from the walker immediately before the update? The preregistered Stage A hypothesis is that a gain increases, and a loss decreases, the target walker's subsequent finite-horizon displacement relative to the exact no-op counterfactual, while neutral updates have no resolved paired effect.

## Effect-blind condition selection

`SCOUT.md` selected `p=0.50`, `tau_bond=100,200` from the audited manuscript regime using only separate gain/loss/neutral opportunity counts. `M=200` and `gamma=1` are fixed. The excluded `p=0.38` candidates lacked a separate gain and loss sample in the blind scout. No paired dynamical outcome was generated before this document and `config.json` were frozen.

## Exact event definition and trial selection

At a successful individual selected-bond flip during the production local-MC renewal sequence, `C_minus` is the periodic connected component of a target walker immediately before that selected update and `C_plus` is the component at the same anchor immediately after it. A trial is GAIN when `C_plus \\ C_minus` is nonempty, LOSS when `C_minus \\ C_plus` is nonempty, and NEUTRAL when the two site sets are identical. The runner searches a single unmodified trajectory after 4,000 burn-in steps and accepts its first event of the requested class; it records no fitted threshold and stops after 4,000 search steps. The target walker is the deterministic `(time, update-index)` selection used in `SCOUT.md`.

There are 16 independent run IDs for every `(tau_bond,class)` cell. Each unique run ID is one outer uncertainty observation; it supplies exactly one paired branch for a requested class. No within-run events are promoted to independent samples.

## Exact paired counterfactual

Immediately after consuming the selected update's edge index and random draw, the runner clones the complete pre-walker state: all bond bits, all wrapped and unwrapped walker coordinates, the selected target identity, renewal-batch position, and RNG state. The actual arm applies the production state-dependent flip. The no-op arm restores that edge to its pre-event bit. Both arms then use copied, identical future RNG states for the remaining current renewal batch and 64 complete subsequent MC steps.

To make identical future random variables exact even if the intervention isolates a walker in only one arm, every walker is assigned one uniform random number at every walker step; an isolated walker discards its assigned value. This schedule changes no transition probability or independence property of the production rule, but prevents conditional RNG consumption from desynchronizing the paired arms.

The primary outcome is the target walker's squared unwrapped displacement from its pre-event position at `H=64` for each arm, with paired difference `Delta = D_actual - D_noop`. Gain, loss, and neutral outcomes are retained separately. Secondary descriptive outputs are the paired first-exit indicator from `C_minus` and the component-size change; they cannot replace the primary outcome.

## Nulls, uncertainty, and frozen PASS/FAIL rule

Run ID is the sole bootstrap unit. At each `tau_bond` separately, let `T=(mean(Delta_gain)-mean(Delta_loss))/2`; positive `T` is the topology-aligned effect. Neutral paired differences must be practically null, defined before data as a 95% bootstrap interval wholly within `[-1.0,1.0]` lattice-squared-displacement units. The label-shuffle null permutes the GAIN/LOSS/NEUTRAL labels within each `tau_bond`, preserving the raw update rate, event times, and paired outcomes. A tau-only/raw-update-count null has no within-`tau_bond` event-class information; the observed within-condition label contrast is therefore compared directly with that shuffle distribution.

Stage A is **PASS** only if both renewal conditions satisfy all of the following: (i) the 95% run-ID bootstrap interval for `T` is strictly positive, (ii) `P_bootstrap(T>0) >= 0.95`, (iii) observed `T` exceeds the 95th percentile of the event-label-shuffle null, and (iv) the neutral interval is wholly inside the equivalence interval. Any missing event, failed regression, or violated condition is **FAIL**. Stage B is prohibited unless this exact Stage A rule passes.

## Scope and reproduction

This is an event-level finite-horizon causal test; it does not estimate a long-time diffusion coefficient or establish a general transport law. Run:

```bash
python3 -m unittest experiments/T007_paired_effective_renewal/tests -v
python3 experiments/T007_paired_effective_renewal/run_stage_a.py
python3 experiments/T007_paired_effective_renewal/analyze_stage_a.py
```

Raw trial directories are overwrite-protected and Git-ignored. Versioned processed records retain the exact configuration, source identity, and SHA-256 checksums needed to reproduce the report.
