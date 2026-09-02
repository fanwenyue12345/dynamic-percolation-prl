#!/usr/bin/env python3
"""Deterministic, preregistered T011 alpha-resolution aggregation.

The module is intentionally usable with synthetic run curves before production.
The CLI only reads future T011 direct-EMSD files; it does not create, run, or
inspect simulations itself.
"""

import csv
import hashlib
import json
import math
import random
import sys
from collections import OrderedDict
from pathlib import Path


RUN_IDS = tuple(range(101, 133))
TAUS = (1000, 10000)
BOOTSTRAP_SEED = 20260902
BOOTSTRAPS = 10000
PERCENTILE_LOWER = 0.025
PERCENTILE_UPPER = 0.975
SMOOTH_HALF_WIDTH_DECADES = 0.15
MIN_SAMPLES = 9
DELTA = 0.10
BLOCK_EDGES = (0.05, 0.10, 0.20, 0.40, 0.80, 1.60, 3.20, 6.40, 10.0)
CONTRAST_LABELS = ("down_outer", "down_inner", "up_inner", "up_outer")
CONTRAST_KEYS = tuple((valley, label) for valley in range(3, 7) for label in CONTRAST_LABELS)


def linear_percentile(values, probability):
    """Frozen percentile: index (n-1)p with linear interpolation."""
    if not values:
        raise ValueError("percentile requires at least one value")
    if not 0.0 <= probability <= 1.0:
        raise ValueError("percentile probability must be in [0,1]")
    ordered = sorted(float(value) for value in values)
    index = (len(ordered) - 1) * probability
    lower, upper = math.floor(index), math.ceil(index)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (index - lower) * (ordered[upper] - ordered[lower])


def bootstrap_draws(run_ids=RUN_IDS, n_resamples=BOOTSTRAPS, seed=BOOTSTRAP_SEED):
    """Draw complete run identifiers once per bootstrap replicate."""
    run_ids = tuple(run_ids)
    if run_ids != RUN_IDS:
        raise ValueError("bootstrap run IDs must equal the frozen T011 run IDs")
    if n_resamples < 1:
        raise ValueError("bootstrap needs at least one resample")
    generator = random.Random(seed)
    return tuple(
        tuple(run_ids[generator.randrange(len(run_ids))] for _ in run_ids)
        for _ in range(n_resamples)
    )


def validate_run_curves(run_curves):
    """Require exactly one complete positive-time curve for every outer run."""
    if set(run_curves) != set(RUN_IDS):
        raise ValueError("run IDs must be exactly the frozen 101--132 set")
    reference = None
    for run_id in RUN_IDS:
        curve = run_curves[run_id]
        if not curve:
            raise ValueError(f"run {run_id} has an empty curve")
        grid = tuple(sorted(curve))
        if reference is None:
            reference = grid
        elif grid != reference:
            raise ValueError("all runs must share one common sample-time grid")
        for time, msd in curve.items():
            if not math.isfinite(float(time)) or not math.isfinite(float(msd)):
                raise ValueError("sample times and MSD values must be finite")
            if float(time) < 0:
                raise ValueError("sample times must be nonnegative")
            if float(time) > 0 and float(msd) <= 0:
                raise ValueError("positive-time MSD must be strictly positive")
            if float(time) == 0 and float(msd) < 0:
                raise ValueError("zero-time MSD must be nonnegative")
    return reference


def mean_curve(run_curves, draw=RUN_IDS):
    """Equal-weight mean over a complete set of run curves, with replacement."""
    grid = validate_run_curves(run_curves)
    if len(draw) != len(RUN_IDS) or not set(draw).issubset(set(RUN_IDS)):
        raise ValueError("a bootstrap draw must contain 32 frozen run IDs")
    return OrderedDict((time, sum(float(run_curves[run][time]) for run in draw) / len(draw)) for time in grid)


def _ols_log_slope(points):
    if len(points) < MIN_SAMPLES:
        return None
    x_values = [math.log(time) for time, _ in points]
    y_values = [math.log(msd) for _, msd in points]
    mean_x, mean_y = sum(x_values) / len(x_values), sum(y_values) / len(y_values)
    denominator = sum((value - mean_x) ** 2 for value in x_values)
    if denominator == 0:
        return None
    return sum((x - mean_x) * (y - mean_y) for x, y in zip(x_values, y_values)) / denominator


def smooth_alpha(curve):
    """Fixed 0.15-decade half-window local OLS exponents."""
    factor = 10.0 ** SMOOTH_HALF_WIDTH_DECADES
    positive = [(float(time), float(msd)) for time, msd in curve.items() if time > 0]
    result = OrderedDict()
    for time, _ in positive:
        points = [(candidate_time, candidate_msd) for candidate_time, candidate_msd in positive
                  if time / factor <= candidate_time <= time * factor]
        result[time] = _ols_log_slope(points)
    return result


def block_slopes(curve, tau):
    """Eight frozen renewal-scaled OLS block exponents, indexed 1..8."""
    positive = [(float(time), float(msd)) for time, msd in curve.items() if time > 0]
    result = OrderedDict()
    for block in range(1, 9):
        lower, upper = BLOCK_EDGES[block - 1] * tau, BLOCK_EDGES[block] * tau
        slope = _ols_log_slope([(time, msd) for time, msd in positive if lower < time < upper])
        if slope is None:
            raise ValueError(f"block {block} has fewer than {MIN_SAMPLES} positive samples")
        result[block] = slope
    return result


def contrasts_from_slopes(slopes):
    """All 16 signed decrease/increase contrasts in the preregistered order."""
    if tuple(slopes) != tuple(range(1, 9)):
        raise ValueError("block slopes must contain exactly blocks 1--8")
    result = OrderedDict()
    for valley in range(3, 7):
        result[(valley, "down_outer")] = slopes[valley - 2] - slopes[valley - 1]
        result[(valley, "down_inner")] = slopes[valley - 1] - slopes[valley]
        result[(valley, "up_inner")] = slopes[valley + 1] - slopes[valley]
        result[(valley, "up_outer")] = slopes[valley + 2] - slopes[valley + 1]
    return result


def _validate_contrast_matrix(observed, bootstrap):
    if tuple(observed) != CONTRAST_KEYS:
        raise ValueError("observed contrasts must contain all 16 frozen contrasts in order")
    for row in bootstrap:
        if tuple(row) != CONTRAST_KEYS:
            raise ValueError("every bootstrap contrast row must contain all 16 frozen contrasts in order")


def pointwise_lower_bounds(observed, bootstrap):
    """Diagnostic-only uncorrected one-sided lower bounds."""
    _validate_contrast_matrix(observed, bootstrap)
    return OrderedDict(
        (key, observed[key] - linear_percentile([observed[key] - row[key] for row in bootstrap], PERCENTILE_UPPER))
        for key in CONTRAST_KEYS
    )


def simultaneous_lower_bounds(observed, bootstrap):
    """Frozen all-16-contrast max-T lower bounds for the PASS decision."""
    _validate_contrast_matrix(observed, bootstrap)
    maxima = [max(observed[key] - row[key] for key in CONTRAST_KEYS) for row in bootstrap]
    quantile = linear_percentile(maxima, PERCENTILE_UPPER)
    return {"q": quantile, "lower": OrderedDict((key, observed[key] - quantile) for key in CONTRAST_KEYS)}


def decision_from_lower_bounds(lower_bounds):
    """Return every preregistered valley index meeting all four directions."""
    if tuple(lower_bounds) != CONTRAST_KEYS:
        raise ValueError("lower bounds must contain all 16 frozen contrasts in order")
    passing = []
    for valley in range(3, 7):
        keys = [(valley, label) for label in CONTRAST_LABELS]
        if all(lower_bounds[key] >= DELTA for key in keys):
            passing.append(valley)
    return tuple(passing)


def analyze_condition(run_curves, tau, n_resamples=BOOTSTRAPS, seed=BOOTSTRAP_SEED):
    """Analyze synthetic or future production curves with fully fixed semantics."""
    validate_run_curves(run_curves)
    observed_curve = mean_curve(run_curves)
    observed_alpha = smooth_alpha(observed_curve)
    observed_slopes = block_slopes(observed_curve, tau)
    observed_contrasts = contrasts_from_slopes(observed_slopes)
    draws = bootstrap_draws(n_resamples=n_resamples, seed=seed)
    bootstrap_curves = [mean_curve(run_curves, draw) for draw in draws]
    bootstrap_alpha = [smooth_alpha(curve) for curve in bootstrap_curves]
    bootstrap_contrasts = [contrasts_from_slopes(block_slopes(curve, tau)) for curve in bootstrap_curves]
    simultaneous = simultaneous_lower_bounds(observed_contrasts, bootstrap_contrasts)
    curve_bands = OrderedDict((time, (
        linear_percentile([curve[time] for curve in bootstrap_curves], PERCENTILE_LOWER),
        linear_percentile([curve[time] for curve in bootstrap_curves], PERCENTILE_UPPER),
    )) for time in observed_curve)
    alpha_bands = OrderedDict((time, (None, None) if observed_alpha[time] is None else (
        linear_percentile([alpha[time] for alpha in bootstrap_alpha], PERCENTILE_LOWER),
        linear_percentile([alpha[time] for alpha in bootstrap_alpha], PERCENTILE_UPPER),
    )) for time in observed_alpha)
    return {
        "mean_curve": observed_curve,
        "mean_alpha": observed_alpha,
        "curve_bands": curve_bands,
        "alpha_bands": alpha_bands,
        "block_slopes": observed_slopes,
        "contrasts": observed_contrasts,
        "pointwise_lower": pointwise_lower_bounds(observed_contrasts, bootstrap_contrasts),
        "simultaneous": simultaneous,
        "passing_valleys": decision_from_lower_bounds(simultaneous["lower"]),
        "bootstrap_draws": draws,
    }


def read_emsd(path):
    curve = OrderedDict()
    with Path(path).open() as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            time, msd = line.split()
            time = int(time)
            if time in curve:
                raise ValueError(f"duplicate time {time} in {path}")
            curve[time] = float(msd)
    if not curve:
        raise ValueError(f"no EMSD rows in {path}")
    return curve


def load_condition(task_dir, tau):
    task_dir = Path(task_dir)
    curves = {}
    for run_id in RUN_IDS:
        directory = task_dir / "production" / "raw" / f"tau_{tau}" / f"run{run_id:03d}"
        paths = sorted(directory.glob("emsd_all_localmc_pbc/EMSD_localmc_pbc_*.txt"))
        if len(paths) != 1:
            raise ValueError(f"expected exactly one EMSD file for tau={tau}, run={run_id}")
        curves[run_id] = read_emsd(paths[0])
    return curves


def _write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def aggregate_task(task_dir):
    """Future production entry point. This function does not run a simulator."""
    task_dir = Path(task_dir).resolve()
    output = task_dir / "production" / "analysis"
    curve_rows, contrast_rows, decision_rows = [], [], []
    for tau in TAUS:
        analysis = analyze_condition(load_condition(task_dir, tau), tau)
        for time in analysis["mean_curve"]:
            curve_low, curve_high = analysis["curve_bands"][time]
            alpha_low, alpha_high = analysis["alpha_bands"][time]
            curve_rows.append({
                "tau_bond": tau, "time": time, "MSD_mean": analysis["mean_curve"][time],
                "MSD_ci95_low": curve_low, "MSD_ci95_high": curve_high,
                "alpha_mean": analysis["mean_alpha"][time], "alpha_ci95_low": alpha_low,
                "alpha_ci95_high": alpha_high,
            })
        for block, value in analysis["block_slopes"].items():
            contrast_rows.append({"tau_bond": tau, "kind": "block_slope", "index": block, "label": "", "value": value, "simultaneous_lower": ""})
        for key, value in analysis["contrasts"].items():
            contrast_rows.append({
                "tau_bond": tau, "kind": "contrast", "index": key[0], "label": key[1], "value": value,
                "simultaneous_lower": analysis["simultaneous"]["lower"][key],
            })
        decision_rows.append({
            "tau_bond": tau, "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": BOOTSTRAPS,
            "max_t_q975": analysis["simultaneous"]["q"], "passing_valleys": ";".join(map(str, analysis["passing_valleys"])),
            "condition_decision": "PASS" if analysis["passing_valleys"] else "NO-GO",
        })
    overall = "PASS" if all(row["condition_decision"] == "PASS" for row in decision_rows) else "NO-GO"
    for row in decision_rows:
        row["overall_decision"] = overall
    _write_csv(output / "msd_alpha_curves.csv", curve_rows, list(curve_rows[0]))
    _write_csv(output / "alpha_block_contrasts.csv", contrast_rows, list(contrast_rows[0]))
    _write_csv(output / "alpha_decision.csv", decision_rows, list(decision_rows[0]))
    provenance = {"bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": BOOTSTRAPS, "percentile": "linear_(n-1)*p", "delta": DELTA}
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: aggregate_alpha.py T011_TASK_DIRECTORY")
    aggregate_task(sys.argv[1])
