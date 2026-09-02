# T012 fixed-condition run-pair confirmation — synthetic preflight

## Scientific question

Can the frozen T012 association analysis be executed deterministically and
audited without reading any physical trajectories or outcomes?

## Scope and boundary

This package contains a sealed synthetic estimator, a manifest reader/runner,
and an explicitly guarded simulator-side raw producer for the preregistered
fixed-`tau_bond=50` association analysis. This task executes only synthetic
fixtures; it neither launches a physical simulation nor discovers, opens, or
interprets physical raw data.

The synthetic donor baseline uses the frozen ordered pair kernel
`K(left_id,right_id)`, not a per-run donor scalar. It preserves the direction
and multiplicity of every eligible ordered bootstrap slot pair. Sampling uses
the included PCG-XSL-RR 128/64 implementation, with fixed golden vectors in
the contract tests.

## Reproduction

Run `./run_synthetic_preflight.sh --clean` from this directory. The command
creates deterministic synthetic inputs and preflight artifacts, runs the
complete workload twice, and compares every produced artifact hash.

## Decision meaning

An eligible result means only that the sealed analysis can proceed to
independent review before any production authorization. It provides no
structure--return result and supports no causal, escape, or transport claim.
