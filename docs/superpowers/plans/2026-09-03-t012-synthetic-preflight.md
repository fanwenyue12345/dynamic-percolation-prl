# T012 Synthetic Preflight Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and verify a sealed synthetic-only T012 inference preflight that determines whether the frozen analysis is eligible for later production review.

**Architecture:** A standard-library Python inference module operates only on synthetic run packets and explicitly implements crossing, donor-slot bootstrap, midrank Spearman, and full permutations. A runner creates raw-shaped synthetic manifest files, runs the deterministic workload twice, verifies byte identity, emits immutable provenance artifacts, and never discovers or accepts physical input paths.

**Tech Stack:** Python 3 standard library, C++ compiler syntax build of the pinned simulator only, `unittest`, SHA-256.

---

### Task 1: Establish task record and failing inference tests

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/README.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/PREREGISTRATION.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/PROGRESS.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/tests/test_t012_inference.py`

- [ ] **Step 1: Write failing tests**

```python
from scripts.t012_inference import first_persistent_crossing, midrank_spearman

def test_equality_crosses_and_interrupted_block_does_not():
    assert first_persistent_crossing([1.0, math.exp(-1), math.exp(-1)], 2) == 1
    assert first_persistent_crossing([1.0, math.exp(-1), 0.5, 0.7], 3) is None
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python3 -m unittest experiments/T012_fixed_tau_run_pair_confirmation/tests/test_t012_inference.py -v`

Expected: import failure because `scripts/t012_inference.py` does not exist.

- [ ] **Step 3: Commit task record and red test**

```bash
git add docs/superpowers/plans/2026-09-03-t012-synthetic-preflight.md experiments/T012_fixed_tau_run_pair_confirmation
git commit -m "test: define T012 synthetic preflight expectations"
```

### Task 2: Implement inference primitives under test

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/scripts/t012_inference.py`
- Modify: `experiments/T012_fixed_tau_run_pair_confirmation/tests/test_t012_inference.py`

- [ ] **Step 1: Implement minimal crossing, midrank, donor-pair, bootstrap, and full-permutation primitives**

```python
def eligible_donor_pairs(slot_ids, target_id):
    return [(a, b) for a in range(len(slot_ids)) for b in range(len(slot_ids))
            if a != b and slot_ids[a] != target_id and slot_ids[b] != target_id
            and slot_ids[a] != slot_ids[b]]
```

- [ ] **Step 2: Run all inference tests**

Run: `python3 -m unittest experiments/T012_fixed_tau_run_pair_confirmation/tests/test_t012_inference.py -v`

Expected: PASS, including retained insufficient-donor/undefined bootstrap and fixed-point permutation cases.

- [ ] **Step 3: Commit implementation**

```bash
git add experiments/T012_fixed_tau_run_pair_confirmation
git commit -m "feat: add sealed T012 synthetic inference engine"
```

### Task 3: Add the deterministic preflight runner and artifacts

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/scripts/run_synthetic_preflight.py`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/tests/test_preflight_runner.py`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/run_synthetic_preflight.sh`

- [ ] **Step 1: Write failing runner test**

```python
def test_runner_produces_two_byte_identical_synthetic_runs(tmp_path):
    run_preflight(tmp_path)
    assert (tmp_path / "rerun_evidence.json").is_file()
```

- [ ] **Step 2: Run it to confirm a missing runner failure**

Run: `python3 -m unittest experiments/T012_fixed_tau_run_pair_confirmation/tests/test_preflight_runner.py -v`

Expected: import failure because the runner does not exist.

- [ ] **Step 3: Implement and rerun test**

The runner compiles but never executes the pinned simulator; hashes source files; builds only synthetic fake 72-file manifests; executes exactly 10,000 raw-run bootstrap draws plus 20,000 full permutations twice; compares output SHA-256 sets; records host/timing; and emits all requested artifact tables.

- [ ] **Step 4: Commit runner**

```bash
git add experiments/T012_fixed_tau_run_pair_confirmation
git commit -m "feat: add deterministic T012 synthetic preflight runner"
```

### Task 4: Execute the clean preflight and record result

**Files:**
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/preflight_artifacts/`
- Modify: `experiments/T012_fixed_tau_run_pair_confirmation/PROGRESS.md`
- Create: `experiments/T012_fixed_tau_run_pair_confirmation/REPORT.md`

- [ ] **Step 1: Run sealed preflight**

Run: `experiments/T012_fixed_tau_run_pair_confirmation/run_synthetic_preflight.sh --clean`

Expected: source compilation succeeds; every synthetic test passes; both complete output trees have identical file hashes; elapsed time is under 30 minutes.

- [ ] **Step 2: Independently verify all artifacts and repository hygiene**

Run: `python3 -m unittest discover -s experiments/T012_fixed_tau_run_pair_confirmation/tests -v && git diff --check && git status --short`

Expected: all tests pass, whitespace check is clean, and only intended T012 files are changed.

- [ ] **Step 3: Commit and push the verified preflight package**

```bash
git add docs/superpowers/plans/2026-09-03-t012-synthetic-preflight.md experiments/T012_fixed_tau_run_pair_confirmation
git commit -m "test: record T012 synthetic preflight evidence"
git push -u origin HEAD
```
