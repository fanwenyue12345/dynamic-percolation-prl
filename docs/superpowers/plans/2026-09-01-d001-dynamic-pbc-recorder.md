# D001 Dynamic PBC Recorder Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Instrument a copied dynamic-PBC C++ simulator with an opt-in compact trajectory recorder without changing disabled-recording dynamics.

**Architecture:** The source is copied verbatim after audit. A fixed-buffer binary writer receives selected-walker per-step displacement differences after the unchanged walker update. Python standard-library tooling validates and reconstructs the records.

**Tech Stack:** C++11 (`g++`), Python 3 standard library, shell test runner.

---

### Task 1: Audit and provenance

**Files:** `simulation/dynamic_pbc/SIMULATOR_AUDIT.md`, `experiments/D001_dynamic_simulator_instrumentation/{README.md,PROGRESS.md}`

- [ ] Document source path/checksum, initialization, selected-edge state-dependent renewal, ordering, PBC/unwrapped state, RNG, and shared-history limitation.
- [ ] Commit and push M0.

### Task 2: Source copy and baseline

**Files:** `simulation/dynamic_pbc/main_localmc_pbc_t002.cpp`, `simulation/dynamic_pbc/BUILD.md`

- [ ] Copy source and compile original/copy with `g++ -std=c++11 -O2`.
- [ ] Compare a small fixed-seed legacy output before recorder edits; commit and push M1.

### Task 3: TDD recorder

**Files:** `simulation/dynamic_pbc/tests/{test_dynamic_pbc.py,run_tests.sh}`, `simulation/dynamic_pbc/main_localmc_pbc_t002.cpp`

- [ ] Write recorder CLI/output tests and run them red before implementation.
- [ ] Add the six CLI options, no-RNG fixed-buffer int8 writer, post-walker integer differences, and `--static` renewal gate; run tests green and commit M2--M5.

### Task 4: Reader, documentation, pilot

**Files:** `simulation/dynamic_pbc/{README.md,scripts/read_velocity.py,configs/pilot_m200_p038.json}`, `experiments/D001_dynamic_simulator_instrumentation/reports/INSTRUMENTATION_VALIDATION.md`, `.gitignore`

- [ ] Validate the reader, metadata, static control, and disabled-recording regression.
- [ ] Run a deliberately small M=200, p=0.38 pilot for static and tau 100/1000/10000; write manifests, progress, report, commit, and push M6--M7.
