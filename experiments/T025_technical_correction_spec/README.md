# T025 Technical-Correction Specification

## Scientific question

Can the already collected, staged T025 packet be reanalysed with (i) the
originally required three-way outer-run uncertainty propagation and (ii) an
exact finite-record displacement-square reconstruction, without changing the
event definition, model, data scope, or central physical predictor?

## Status and boundary

This directory is a separately versioned **specification and synthetic
pre-execution validation harness only**.  It is not a corrected T025 result.
No T025 archive member, frozen response artifact, prediction, or physics
conclusion is read, decoded, overwritten, or recalculated here.  Execution of
a corrected packet reducer requires prior independent reviewer approval.

The original T025 artifacts and their hashes remain the source record:

- raw packet archive: `0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017`
- development response: `a87773269953a092384035ea285f0cf96f7d6a96658f4fb9916c5616bfed9983`
- held-out structural prediction: `e055708e3a1b9b627de6cd6c717033ee2215fc2111d0c5a9dde6852b576c7566`
- final response: `2c61a9e6fc3d92d895d2cd3d08d110d59188edc89e0c519de0e3ba1daeab1fc2`

## Contents

- `CORRECTION_SPEC.md` freezes the permitted input set, nested bootstrap,
  exact finite-record algebra, output separation, and non-execution guards.
- `tests/test_t025_preexecution.py` supplies synthetic small-record and draw
  isolation tests only; it does not import, locate, or decode T025 data.
- `tests/t025_preexecution_oracles.py` contains independently simple test
  oracles used solely by those synthetic tests.

## Reproduction

From the repository root, run only the synthetic pre-execution suite:

```bash
python3 -m unittest discover -s experiments/T025_technical_correction_spec/tests -v
```

This command is intentionally incapable of running a corrected reduction.

## Main result

Pending reviewer approval.  The tests establish only that the specified
finite-record identity agrees with direct displacement squares on independent
small examples and that the prescribed bootstrap has distinct development,
held-out dynamic, and static run draws.  They establish no T025 transport
result or scientific conclusion.

## Limitations

The harness tests algebra and bootstrap topology on synthetic data.  It does
not validate the frozen packet contents, compute a residual, or demonstrate
that the original event predictor succeeds or fails after correction.
