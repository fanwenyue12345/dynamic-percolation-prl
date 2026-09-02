# T012 Physical Adapter Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an outcome-blind, manifest-driven raw-artifact reader and runner that supplies the sealed T012 estimator without modifying it.

**Architecture:** A strict loader validates the immutable 24-run manifest, three artifact hashes per run, metadata, time grid, and declared crossing/censoring states before constructing `RunPacket`s.  A separate CLI invokes only the sealed estimator functions and writes an audit tree with the manifest, estimator table, bootstrap and permutation draws, fixed seeds, hashes, and a fail-closed decision.

**Tech Stack:** Python standard library; existing sealed `scripts/t012_inference.py`; `unittest`.

---

### Task 1: Raw-artifact contract and loader

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/PHYSICAL_RAW_ARTIFACT_CONTRACT.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/scripts/t012_physical_adapter.py`
- Test: `experiments/T012_fixed_tau_run_pair_confirmation/tests/test_physical_adapter.py`

- [ ] Write failing tests for an exact 201--224 / three-artifact manifest, malformed manifest, missing artifact, hash mismatch, and declared right censoring.
- [ ] Run `python3 -m unittest experiments/T012_fixed_tau_run_pair_confirmation/tests/test_physical_adapter.py -v` and observe import failure.
- [ ] Implement JSON/hash/schema validation and deterministic `RunPacket` construction; reject invalid input before estimator invocation.
- [ ] Rerun the focused test and confirm its loader cases pass.

### Task 2: Manifest-driven estimator runner

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/scripts/run_physical_t012.py`
- Modify: `experiments/T012_fixed_tau_run_pair_confirmation/tests/test_physical_adapter.py`

- [ ] Write a failing end-to-end fixture test for the required estimator/bootstrap/permutation/seeds/hashes/decision artifact schema.
- [ ] Run the focused test and observe the missing runner failure.
- [ ] Implement the CLI-facing runner using only imported sealed estimator functions and fixed constants.
- [ ] Rerun the focused suite and confirm output artifacts plus the censored fail-closed decision.

### Task 3: Preflight evidence and handoff documentation

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/run_physical_adapter_preflight.sh`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/physical_adapter_preflight/`
- Modify: `experiments/T012_fixed_tau_run_pair_confirmation/PROGRESS.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/PHYSICAL_ADAPTER_PREFLIGHT_REPORT.md`

- [ ] Run the full synthetic-only suite and the separate fixture preflight.
- [ ] Record source and artifact hashes, command lines, scope boundary, and failures exercised.
- [ ] Run `git diff --check` and full `unittest discover` verification before commit/push.
