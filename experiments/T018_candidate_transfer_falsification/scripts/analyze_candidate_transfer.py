#!/usr/bin/env python3
"""Execute exactly the preregistered T018 candidate-transfer falsification."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import statistics
import subprocess
from pathlib import Path
from typing import Dict, List, Sequence, Tuple


HERE = Path(__file__).resolve()
EXPERIMENT = HERE.parents[1]
ROOT = HERE.parents[3]
SPEC_PATH = EXPERIMENT / "FROZEN_SPEC.json"
SOURCE_ROOT = ROOT / "experiments/T002_dynamic_green_kubo_pilot/data/processed/per_run"


def cumulative_sum(correlation: Sequence[float]) -> List[float]:
    """Return S(T)=C(0)+2 sum_{k=1}^T C(k) for every available T."""
    if not correlation:
        return []
    answer = [float(correlation[0])]
    for value in correlation[1:]:
        answer.append(answer[-1] + 2.0 * float(value))
    return answer


def predict_correlation(
    frozen: Sequence[float], observed_dynamic_c0: float, lambda_rate: float, tau_bond: int
) -> List[float]:
    """Apply the frozen, one-rate damping form while preserving only C_dyn(0)."""
    if lambda_rate < 0.0:
        raise ValueError("lambda must be nonnegative")
    if tau_bond <= 0:
        raise ValueError("tau_bond must be positive")
    if not frozen:
        return []
    prediction = [float(observed_dynamic_c0)]
    for lag, value in enumerate(frozen[1:], start=1):
        prediction.append(math.exp(-lambda_rate * lag / tau_bond) * float(value))
    return prediction


def _objective(lambda_rate: float, frozen: Sequence[float], dynamic: Sequence[float]) -> float:
    return sum(
        (float(dynamic[lag]) - math.exp(-lambda_rate * lag / 100.0) * float(frozen[lag])) ** 2
        for lag in range(1, min(len(frozen), len(dynamic)))
    )


def fit_lambda(frozen: Sequence[float], dynamic_tau100: Sequence[float]) -> float:
    """Fit the sole rate by the frozen all-lag tau=100 least-squares objective."""
    if len(frozen) != len(dynamic_tau100) or len(frozen) < 2:
        raise ValueError("frozen and calibration curves must have equal length >= 2")
    # The specification fixes [0,20]; golden-section refinement is deterministic.
    lower, upper = 0.0, 20.0
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    left = upper - ratio * (upper - lower)
    right = lower + ratio * (upper - lower)
    left_value = _objective(left, frozen, dynamic_tau100)
    right_value = _objective(right, frozen, dynamic_tau100)
    for _ in range(60):
        if left_value <= right_value:
            upper, right, right_value = right, left, left_value
            left = upper - ratio * (upper - lower)
            left_value = _objective(left, frozen, dynamic_tau100)
        else:
            lower, left, left_value = left, right, right_value
            right = lower + ratio * (upper - lower)
            right_value = _objective(right, frozen, dynamic_tau100)
    candidates = [(0.0, _objective(0.0, frozen, dynamic_tau100)), (20.0, _objective(20.0, frozen, dynamic_tau100))]
    midpoint = (lower + upper) / 2.0
    candidates.append((midpoint, _objective(midpoint, frozen, dynamic_tau100)))
    return min(candidates, key=lambda item: item[1])[0]


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _read_curve(path: Path, required_header: Sequence[str]) -> List[float]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(required_header):
            raise RuntimeError(f"schema mismatch in {path}: {reader.fieldnames}")
        rows = list(reader)
    if len(rows) != 257:
        raise RuntimeError(f"expected 257 rows in {path}, found {len(rows)}")
    values: List[float] = []
    for expected_lag, row in enumerate(rows):
        if int(row["run_id"]) < 1 or int(row["lag"]) != expected_lag:
            raise RuntimeError(f"run/lag mismatch in {path} at row {expected_lag}")
        values.append(float(row["velocity_correlation"]))
    return values


def load_and_validate(spec: dict) -> Tuple[Dict[str, List[List[float]]], List[dict]]:
    curves: Dict[str, List[List[float]]] = {}
    audit: List[dict] = []
    source_commit = spec["source"]["t002_data_commit"]
    required_header = spec["source"]["required_header"]
    for condition in spec["source"]["input_conditions"]:
        condition_curves: List[List[float]] = []
        for run_id in spec["source"]["run_ids"]:
            filename = f"{condition}_run{run_id:02d}.csv"
            path = SOURCE_ROOT / filename
            relative = str(path.relative_to(ROOT))
            current = path.read_bytes()
            source = subprocess.run(
                ["git", "show", f"{source_commit}:{relative}"],
                cwd=ROOT,
                check=True,
                capture_output=True,
            ).stdout
            current_hash, source_hash = _sha256_bytes(current), _sha256_bytes(source)
            if current_hash != source_hash:
                raise RuntimeError(f"immutable input differs from frozen source commit: {relative}")
            values = _read_curve(path, required_header)
            condition_curves.append(values)
            audit.append(
                {
                    "condition": condition,
                    "run_id": run_id,
                    "path": relative,
                    "sha256_current": current_hash,
                    "sha256_source_commit": source_hash,
                    "schema_valid": True,
                    "lag_count": len(values),
                    "lag_min": 0,
                    "lag_max": len(values) - 1,
                    "immutable_match": True,
                }
            )
        curves[condition] = condition_curves
    return curves, audit


def _mean_curve(curves: Sequence[Sequence[float]]) -> List[float]:
    return [statistics.fmean(row[lag] for row in curves) for lag in range(len(curves[0]))]


def _sem_at_lag(curves: Sequence[Sequence[float]], lag: int) -> float:
    if len(curves) < 2:
        return 0.0
    return statistics.stdev(row[lag] for row in curves) / math.sqrt(len(curves))


def _quantile(values: Sequence[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _r2(observed: Sequence[float], predicted: Sequence[float]) -> float:
    observed_positive = observed[1:]
    predicted_positive = predicted[1:]
    center = statistics.fmean(observed_positive)
    denominator = sum((value - center) ** 2 for value in observed_positive)
    if denominator == 0.0:
        return float("nan")
    return 1.0 - sum((actual - estimate) ** 2 for actual, estimate in zip(observed_positive, predicted_positive)) / denominator


def _rmse(observed: Sequence[float], predicted: Sequence[float]) -> float:
    return math.sqrt(statistics.fmean((actual - estimate) ** 2 for actual, estimate in zip(observed[1:], predicted[1:])))


def _bootstrap(curves: Dict[str, List[List[float]]], replicates: int, seed: int) -> Dict[str, List[float]]:
    rng = random.Random(seed)
    values = {key: [] for key in ("lambda", "r2", "rmse", "delta_s_observed", "delta_s_predicted", "magnitude_ratio")}
    for _ in range(replicates):
        samples = {}
        for condition, condition_curves in curves.items():
            samples[condition] = [condition_curves[rng.randrange(len(condition_curves))] for _ in range(len(condition_curves))]
        static = _mean_curve(samples["static"])
        calibration = _mean_curve(samples["dynamic_tau100"])
        heldout = _mean_curve(samples["fast_tau10"])
        lambda_rate = fit_lambda(static, calibration)
        predicted = predict_correlation(static, heldout[0], lambda_rate, tau_bond=10)
        delta_observed = cumulative_sum(heldout)[-1] - cumulative_sum(static)[-1]
        delta_predicted = cumulative_sum(predicted)[-1] - cumulative_sum(static)[-1]
        values["lambda"].append(lambda_rate)
        values["r2"].append(_r2(heldout, predicted))
        values["rmse"].append(_rmse(heldout, predicted))
        values["delta_s_observed"].append(delta_observed)
        values["delta_s_predicted"].append(delta_predicted)
        values["magnitude_ratio"].append(abs(delta_predicted) / abs(delta_observed) if delta_observed != 0.0 else float("nan"))
    return values


def _write_csv(path: Path, rows: Sequence[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise RuntimeError(f"cannot write empty table: {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _points(values: Sequence[float], x_max: float, y_min: float, y_max: float, x_left: int, x_right: int, y_top: int, y_bottom: int) -> str:
    denominator = y_max - y_min if y_max > y_min else 1.0
    return " ".join(
        f"{x_left + (x_right - x_left) * index / x_max:.2f},{y_bottom - (y_bottom - y_top) * (value - y_min) / denominator:.2f}"
        for index, value in enumerate(values)
    )


def _make_svg(path: Path, observed: Sequence[float], predicted: Sequence[float], observed_s: Sequence[float], predicted_s: Sequence[float], decision: str, metrics: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height, margin = 1200, 820, 90
    corr_min, corr_max = min(min(observed), min(predicted)), max(max(observed), max(predicted))
    corr_pad = max((corr_max - corr_min) * 0.12, 0.005)
    corr_min, corr_max = corr_min - corr_pad, corr_max + corr_pad
    sum_min, sum_max = min(min(observed_s), min(predicted_s)), max(max(observed_s), max(predicted_s))
    sum_pad = max((sum_max - sum_min) * 0.12, 0.005)
    sum_min, sum_max = sum_min - sum_pad, sum_max + sum_pad
    red, blue = "#b2182b", "#2166ac"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect x="0" y="0" width="1200" height="820" fill="#ffffff"/>
<style>text {{ font-family: Times New Roman, Times, serif; fill: #111; }} .axis {{ stroke:#111; stroke-width:2; }} .tick {{ stroke:#111; stroke-width:1.4; }} .curve {{ fill:none; stroke-width:2.6; }} .note {{ font-size:22px; }} .label {{ font-size:28px; font-weight:bold; }} .small {{ font-size:19px; }}</style>
<text x="90" y="45" class="label">T018 held-out τ=10 candidate transfer ({decision})</text>
<text x="90" y="75" class="small">T002 processed curves, M=100, p=0.38; λ fitted only at τ=100; C_dyn(0) is observed boundary condition.</text>
<line x1="90" y1="115" x2="1110" y2="115" class="axis"/><line x1="90" y1="390" x2="1110" y2="390" class="axis"/>
<line x1="90" y1="115" x2="90" y2="390" class="axis"/><line x1="1110" y1="115" x2="1110" y2="390" class="axis"/>
<polyline points="{_points(observed, 256, corr_min, corr_max, 90, 1110, 115, 390)}" class="curve" stroke="{red}"/>
<polyline points="{_points(predicted, 256, corr_min, corr_max, 90, 1110, 115, 390)}" class="curve" stroke="{blue}" stroke-dasharray="9 6"/>
<text x="100" y="142" class="note" fill="{red}">observed C_dyn(k)</text><text x="330" y="142" class="note" fill="{blue}">candidate C_pred(k)</text>
<text x="100" y="170" class="small">k=1…256 fit/evaluation; curve uncertainty is summarized by run-ID bootstrap metrics below.</text>
<text x="525" y="420" class="label">lag k</text><text x="98" y="300" class="label" transform="rotate(-90 98,300)">C(k)</text>
<line x1="90" y1="480" x2="1110" y2="480" class="axis"/><line x1="90" y1="755" x2="1110" y2="755" class="axis"/>
<line x1="90" y1="480" x2="90" y2="755" class="axis"/><line x1="1110" y1="480" x2="1110" y2="755" class="axis"/>
<polyline points="{_points(observed_s, 256, sum_min, sum_max, 90, 1110, 480, 755)}" class="curve" stroke="{red}"/>
<polyline points="{_points(predicted_s, 256, sum_min, sum_max, 90, 1110, 480, 755)}" class="curve" stroke="{blue}" stroke-dasharray="9 6"/>
<text x="98" y="650" class="label" transform="rotate(-90 98,650)">S(T)</text>
<text x="500" y="795" class="label">finite horizon T (0…256)</text>
<text x="690" y="535" class="small">R²={metrics['r2']:.4f}; RMSE={metrics['rmse']:.5f}; ΔS_obs(256)={metrics['delta_s_observed']:.6f}</text>
<text x="690" y="560" class="small">ΔS_pred(256)={metrics['delta_s_predicted']:.6f}; |ratio|={metrics['magnitude_ratio']:.4f}</text>
<text x="690" y="585" class="small">No Q_tr, mechanism, asymptote, or D∞ is inferred.</text>
</svg>'''
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    if spec["status"] != "FROZEN_BEFORE_DERIVED_OUTCOMES":
        raise RuntimeError("frozen specification status is not valid")
    curves, audit = load_and_validate(spec)
    tables = EXPERIMENT / "tables"
    _write_csv(tables / "input_validation.csv", audit)

    static = _mean_curve(curves["static"])
    calibration = _mean_curve(curves["dynamic_tau100"])
    heldout = _mean_curve(curves["fast_tau10"])
    lambda_rate = fit_lambda(static, calibration)
    calibration_prediction = predict_correlation(static, calibration[0], lambda_rate, tau_bond=100)
    prediction = predict_correlation(static, heldout[0], lambda_rate, tau_bond=10)
    static_s, calibration_s, heldout_s, predicted_s = map(cumulative_sum, (static, calibration, heldout, prediction))
    delta_observed, delta_predicted = heldout_s[-1] - static_s[-1], predicted_s[-1] - static_s[-1]
    metrics = {
        "lambda": lambda_rate,
        "r2": _r2(heldout, prediction),
        "rmse": _rmse(heldout, prediction),
        "delta_s_observed": delta_observed,
        "delta_s_predicted": delta_predicted,
        "magnitude_ratio": abs(delta_predicted) / abs(delta_observed),
    }
    _write_csv(tables / "calibration_tau100.csv", [{"lambda": lambda_rate, "sse": _objective(lambda_rate, static, calibration), "r2": _r2(calibration, calibration_prediction), "rmse": _rmse(calibration, calibration_prediction)}])

    bootstrap = _bootstrap(curves, spec["inference"]["bootstrap_replicates"], spec["inference"]["bootstrap_seed"])
    intervals = {key: (_quantile(value, 0.025), _quantile(value, 0.975)) for key, value in bootstrap.items()}
    sign_agrees = (delta_observed > 0) == (delta_predicted > 0) if delta_observed != 0.0 and delta_predicted != 0.0 else False
    passed = metrics["r2"] >= 0.50 and sign_agrees and 0.5 <= metrics["magnitude_ratio"] <= 2.0
    decision = "PASS" if passed else "FAIL"
    summary = [
        {"metric": "lambda_calibrated_tau100", "estimate": lambda_rate, "ci95_low": intervals["lambda"][0], "ci95_high": intervals["lambda"][1], "unit": "dimensionless per 100 lags at tau=100"},
        {"metric": "heldout_curve_r2", "estimate": metrics["r2"], "ci95_low": intervals["r2"][0], "ci95_high": intervals["r2"][1], "unit": "dimensionless"},
        {"metric": "heldout_curve_rmse", "estimate": metrics["rmse"], "ci95_low": intervals["rmse"][0], "ci95_high": intervals["rmse"][1], "unit": "velocity-correlation units"},
        {"metric": "heldout_delta_s_observed_256", "estimate": delta_observed, "ci95_low": intervals["delta_s_observed"][0], "ci95_high": intervals["delta_s_observed"][1], "unit": "finite Green--Kubo sum"},
        {"metric": "heldout_delta_s_predicted_256", "estimate": delta_predicted, "ci95_low": intervals["delta_s_predicted"][0], "ci95_high": intervals["delta_s_predicted"][1], "unit": "finite Green--Kubo sum"},
        {"metric": "heldout_delta_s_magnitude_ratio", "estimate": metrics["magnitude_ratio"], "ci95_low": intervals["magnitude_ratio"][0], "ci95_high": intervals["magnitude_ratio"][1], "unit": "abs(predicted)/abs(observed)"},
        {"metric": "heldout_delta_s_sign_agrees", "estimate": int(sign_agrees), "ci95_low": "", "ci95_high": "", "unit": "boolean"},
        {"metric": "preregistered_decision", "estimate": decision, "ci95_low": "", "ci95_high": "", "unit": "PASS requires R2>=0.50, sign agreement, ratio in [0.5,2.0]"},
    ]
    _write_csv(tables / "heldout_tau10_summary.csv", summary)
    curve_rows = []
    for lag in range(257):
        curve_rows.append({"lag": lag, "static_mean": static[lag], "static_run_sem": _sem_at_lag(curves["static"], lag), "tau10_observed_mean": heldout[lag], "tau10_observed_run_sem": _sem_at_lag(curves["fast_tau10"], lag), "tau10_candidate_mean": prediction[lag], "residual_observed_minus_candidate": heldout[lag] - prediction[lag], "s_observed": heldout_s[lag], "s_candidate": predicted_s[lag]})
    _write_csv(tables / "heldout_tau10_curve.csv", curve_rows)
    _make_svg(EXPERIMENT / "figures/heldout_transfer.svg", heldout, prediction, heldout_s, predicted_s, decision, metrics)
    provenance = {
        "task": "T018",
        "frozen_spec_sha256": _sha256_bytes(SPEC_PATH.read_bytes()),
        "input_source_commit": spec["source"]["t002_data_commit"],
        "input_source_id": spec["source"]["t002_source_id"],
        "script_sha256": _sha256_bytes(HERE.read_bytes()),
        "input_files_validated": len(audit),
        "bootstrap": spec["inference"],
        "decision": decision,
    }
    (EXPERIMENT / "PROVENANCE.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    report = f'''# T018 — Candidate transfer falsification report

## Question and preregistered candidate

This packet tests one normalized frozen-kernel damping form, frozen before derived outcomes in `FROZEN_SPEC.json`:

\[
C_{{\\mathrm{{pred}}}}(0;\\tau)=C_{{\\mathrm{{dyn,obs}}}}(0;\\tau),\\qquad
C_{{\\mathrm{{pred}}}}(k;\\tau)=e^{{-\\lambda(100/\\tau)k/100}}C_{{\\mathrm{{fr}}}}(k)\\quad(k\\ge1).
\]

Only `lambda` is fitted, exclusively from condition means at `tau=100` across every positive lag 1--256. `tau=10` is held out. The observed `C_dyn(0)` is an explicit boundary condition, not a full transport prediction.

## Data and method

The only inputs are the 24 immutable T002 processed run-resolved curves: `static`, `dynamic_tau100`, and `fast_tau10`, eight independent run IDs each, at `M=100`, `p=0.38`, and lags 0--256. `input_validation.csv` confirms exact schema, lag coverage, and byte identity to source commit `{spec['source']['t002_data_commit']}`. Primary uncertainty resamples run IDs independently within each condition ({spec['inference']['bootstrap_replicates']} fixed-seed replicates).

`S(T)=C(0)+2 sum_{{k=1}}^T C(k)` is reported only through finite observed `T=256`.

## Results

Calibration gives `lambda={lambda_rate:.8f}` (bootstrap 95% interval [{intervals['lambda'][0]:.8f}, {intervals['lambda'][1]:.8f}]). On held-out `tau=10`, full-curve `R2={metrics['r2']:.6f}` (95% [{intervals['r2'][0]:.6f}, {intervals['r2'][1]:.6f}]) and `RMSE={metrics['rmse']:.8f}` (95% [{intervals['rmse'][0]:.8f}, {intervals['rmse'][1]:.8f}]).

The finite observed `Delta S(256)` is `{delta_observed:.8f}` (95% [{intervals['delta_s_observed'][0]:.8f}, {intervals['delta_s_observed'][1]:.8f}]); the candidate gives `{delta_predicted:.8f}` (95% [{intervals['delta_s_predicted'][0]:.8f}, {intervals['delta_s_predicted'][1]:.8f}]). Their signs {'agree' if sign_agrees else 'do not agree'} and their magnitude ratio is `{metrics['magnitude_ratio']:.6f}` (95% [{intervals['magnitude_ratio'][0]:.6f}, {intervals['magnitude_ratio'][1]:.6f}]).

## Preregistered decision: {decision}

PASS required all of: `R2 >= 0.50`; matching `Delta S(256)` sign; and magnitude ratio in `[0.5, 2.0]`. The fixed candidate therefore records **{decision}**. No alternative formula, parameter, parity correction, amplitude factor, or post-hoc lag window was considered.

## Figure contract

**Question:** does the calibrated single-rate damping transfer reproduce held-out `tau=10` return correlations and finite `S(T)`?  **Data:** T002 processed curves, eight run IDs per condition; curve tables and source checks are above.  **Axes:** top panel is correlation `C(k)` versus lag `k`; bottom is the exact finite cumulative `S(T)` versus horizon `T`.  **Curves:** red is observed held-out dynamic data, blue dashed is the one-rate candidate; the `k=0` point is the declared observed boundary.  **Physical interpretation:** the panel is only a falsification test for this scalar damping form.  **Validity:** all lines end at observed horizon 256; uncertainty is quantified by the run-ID bootstrap metric intervals and per-lag run SEM in the table.  **Conclusion:** it establishes only the candidate's PASS/FAIL status; it does not establish `Q_tr`, a mechanism, an asymptotic Green--Kubo limit, or `D_infinity`.

## Limitations

The input record is processed-curve level; absent raw velocity archives remain a strengthening reproducibility limitation. This packet runs no simulation and does not modify T010, T011, or `manuscript/`.
'''
    (EXPERIMENT / "REPORT.md").write_text(report, encoding="utf-8")
    print(json.dumps({"decision": decision, **metrics}, sort_keys=True))


if __name__ == "__main__":
    main()
