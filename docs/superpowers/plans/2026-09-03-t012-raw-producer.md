# T012 Raw-Artifact Producer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a separately reviewable PBC recorder and batch writer that can produce the exact T012 raw-artifact contract, while exercising only synthetic/toy paths during preflight.

**Architecture:** A recorder implements initial sampling followed by bond renewal, walker motion, and post-walker integer-tick sampling. A batch finalizer receives run records, calculates directed cross-run kernels, writes exactly three named files per run, and creates the immutable manifest. A CLI has an explicit physical-execution opt-in; its default command only emits the frozen configuration.

**Tech Stack:** Python standard library, existing T012 contract reader/runner, `unittest`.

---

### Task 1: Test-first recorder and artifact finalizer

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/scripts/t012_raw_producer.py`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/tests/test_t012_raw_producer.py`

- [ ] Write failing tests for post-renewal ordering, exact three-file schemas, 72-hash manifest, and adapter/runner handoff.
- [ ] Run the focused test and observe its missing-module failure.
- [ ] Implement the PBC recorder interface and deterministic synthetic record path.
- [ ] Implement the batch finalizer and run the focused test to green.

### Task 2: Safe production launcher and preflight evidence

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/scripts/run_t012_raw_producer.py`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/T012_RAW_PRODUCER.md`
- Modify: `experiments/T012_fixed_tau_run_pair_confirmation/PROGRESS.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/T012_RAW_PRODUCER_PREFLIGHT.md`

- [ ] Write a failing test for the no-execution production configuration command.
- [ ] Implement the safe CLI and explicit physical execution guard.
- [ ] Run the full T012 suite, inspect formatting, record reproducible preflight evidence, commit, and push.
