# T012 fixed-condition run-pair confirmation — synthetic preflight

## Scientific question

Can the frozen T012 association analysis be executed deterministically and
audited without reading any physical trajectories or outcomes?

## Scope and boundary

This package implements only synthetic fixtures for the preregistered
fixed-`tau_bond=50` association analysis. It neither launches a simulator nor
discovers, opens, or interprets physical raw data. The compiled simulator is a
syntax/build provenance check only.

## Reproduction

Run `./run_synthetic_preflight.sh --clean` from this directory. The command
creates deterministic synthetic inputs and preflight artifacts, runs the
complete workload twice, and compares every produced artifact hash.

## Decision meaning

An eligible result means only that the sealed analysis can proceed to
independent review before any production authorization. It provides no
structure--return result and supports no causal, escape, or transport claim.
