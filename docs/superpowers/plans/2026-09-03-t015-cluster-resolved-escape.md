# T015 Cluster-Resolved Escape Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a censored, run-ID-resampled cluster-size packet from existing T010 records and a no-extrapolation T001 static spectral lookup.

**Architecture:** A new, isolated script validates source hashes, aggregates bin-conditioned episode records, and never imports/modifies the T010 analysis.  It writes event-time KM/hazard and per-bin summary tables, then plots only those tables.

**Tech Stack:** Python, standard library CSV/statistics, NumPy, Matplotlib, unittest.

---

### Task 1: Test estimator semantics

**Files:**
- Create: `experiments/T015_cluster_resolved_escape_exploration/tests/test_cluster_resolved.py`
- Create: `experiments/T015_cluster_resolved_escape_exploration/scripts/analyze_cluster_resolved.py`

- [ ] Write a failing test showing that a censored observation leaves KM survival unchanged but removes a future risk-set member, and that an unsupported static bin returns no Lambda.
- [ ] Run the test and observe failure because the module is absent.
- [ ] Implement only the KM, bin, static lookup, and restricted-mean primitives.
- [ ] Re-run the test to green.

### Task 2: Run frozen packet

**Files:**
- Create: `experiments/T015_cluster_resolved_escape_exploration/production/analysis/cluster_summary.csv`
- Create: `experiments/T015_cluster_resolved_escape_exploration/production/analysis/survival_hazard.csv`
- Create: `experiments/T015_cluster_resolved_escape_exploration/production/figures/cluster_resolved_escape.png`

- [ ] Validate frozen input hashes, aggregate only existing records, retain censoring, bootstrap full run IDs, and write report/progress.
- [ ] Run the unit test and inspect the 600-dpi figure before committing/pushing.
