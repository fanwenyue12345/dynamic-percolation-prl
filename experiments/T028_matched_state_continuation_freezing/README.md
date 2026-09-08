# T028 matched-state continuation/freezing pilot

## Question

For a deterministic, locally attempted-but-unchanged (`U`) walker/network state, how much of the finite-window return response changes when only future bond renewal is suppressed? Branch A continues normal renewal; branch B freezes the complete post-step bond network; C is the existing T026 frozen-reference ensemble.

## Locked design

The `prepare` stage runs exactly six fixed parent seeds at `p=0.45`, `M=100`, `gamma=1`, `tau_bond=50`, 64 walkers, 512 burn-in steps, and 1,024 selection steps. For every pre-mask, it selects the U origin with the minimum fixed rank depending only on parent seed, origin time, walker ID, and mask. The original committed selection lock is retained as `PRE_OUTCOME_LOCK.json`. Its technical V2 materialization, `PRE_OUTCOME_LOCK_V2.json`, preserves the six seeds, 96 selected origins, weights, bootstrap seed, and effect criterion exactly, but also records all 64 walker positions. This is necessary because the production dynamics uses one unified RNG stream: evolving every walker in each branch preserves the intended A and B marginal RNG consumption. V1 branch outputs are excluded from the task result.

Weights are the normalized equal-parent mean fractions of `E_m+U_m` origins. They reproduce the T027 mixture convention but do not assert that the fresh pilot equals T027's absolute `U_background`.

For each V2 locked checkpoint, both branches retain the same initial full network, all walker positions, tagged walker, and first velocity `v0`. A then runs 255 ordinary renewal-plus-all-walker steps; B runs 255 all-walker steps on the frozen checkpoint network. The C comparator is computed separately from T026's six static-reference velocity records. The primary observable is the anchored `b(H)`; full-window `S(H)`, instantaneous sum, and direct MSD are also reported. No stationary simplification is imposed on the conditional A/B paths.

## Reproduction

```bash
python3 -m venv experiments/T028_matched_state_continuation_freezing/.venv
experiments/T028_matched_state_continuation_freezing/.venv/bin/python -m pip install -r experiments/T028_matched_state_continuation_freezing/requirements.txt
experiments/T028_matched_state_continuation_freezing/.venv/bin/python -m unittest discover -s experiments/T028_matched_state_continuation_freezing/tests -v
experiments/T028_matched_state_continuation_freezing/.venv/bin/python experiments/T028_matched_state_continuation_freezing/run_t028.py reduce --execute-authorized-t028-reduction
```

The committed V2 lock is the reduction input; do not rerun `prepare`, which correctly refuses a second lock. `reduce` verifies the SHA-256 of the committed `data/t028_raw_v2.tar.gz` against `RAW_PACKET_PROVENANCE.json` and, when `data/parents_v2` is absent, safely materializes the archived raw payload before replaying it. A checkout-like archive-only reduction is covered by the contract test and reproduces the committed result artifacts byte-for-byte. The six-parent, 96-checkpoint design is well below 1 GB of raw checkpoints and the two-CPU-hour cap.

## Limit

This exploratory matched-state comparison partitions `A-C=(A-B)+(B-C)`. It can say whether the observed conditional finite-window difference follows future renewal or remains relative to C, but it cannot identify a unique past-history mechanism, produce a stationary MSD prediction, or authorise a successor study.
