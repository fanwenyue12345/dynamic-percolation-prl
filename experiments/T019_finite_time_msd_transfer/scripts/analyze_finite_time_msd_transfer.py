#!/usr/bin/env python3
"""Evaluate the one frozen T018 tau=10 transfer as a finite-time MSD prediction."""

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


def green_kubo_msd(correlation: Sequence[float]) -> List[float]:
    """Return MSD(s)=s*C(0)+2 sum_(u=1)^(s-1)(s-u)C(u), including MSD(0)=0."""
    return [
        lag * float(correlation[0])
        + 2.0 * sum((lag - separation) * float(correlation[separation]) for separation in range(1, lag))
        for lag in range(len(correlation))
    ]


def predict_tau10_correlation(frozen: Sequence[float], observed_dynamic_c0: float) -> List[float]:
    """Apply the T018-frozen tau=10 candidate, preserving its declared lag-zero boundary only."""
    if not frozen:
        return []
    lambda_rate = 2.4446017457753584
    return [float(observed_dynamic_c0)] + [
        math.exp(-lambda_rate * lag / 10.0) * float(value)
        for lag, value in enumerate(frozen[1:], start=1)
    ]


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _read_curve(path: Path, required_header: Sequence[str]) -> Tuple[List[float], List[float]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(required_header):
            raise RuntimeError(f"schema mismatch in {path}: {reader.fieldnames}")
        rows = list(reader)
    if len(rows) != 257:
        raise RuntimeError(f"expected 257 rows in {path}, found {len(rows)}")
    correlation, direct_msd = [], []
    for expected_lag, row in enumerate(rows):
        if int(row["run_id"]) < 1 or int(row["lag"]) != expected_lag:
            raise RuntimeError(f"run/lag mismatch in {path} at row {expected_lag}")
        correlation.append(float(row["velocity_correlation"]))
        direct_msd.append(float(row["direct_stationary_msd"]))
    return correlation, direct_msd


def load_and_validate(spec: dict) -> Tuple[Dict[str, List[List[float]]], Dict[str, List[List[float]]], List[dict]]:
    correlations: Dict[str, List[List[float]]] = {}
    direct_msds: Dict[str, List[List[float]]] = {}
    audit: List[dict] = []
    source_commit = spec["source"]["t002_data_commit"]
    header = spec["source"]["required_header"]
    for condition in spec["source"]["input_conditions"]:
        correlations[condition], direct_msds[condition] = [], []
        for run_id in spec["source"]["run_ids"]:
            path = SOURCE_ROOT / f"{condition}_run{run_id:02d}.csv"
            relative = str(path.relative_to(ROOT))
            current = path.read_bytes()
            source = subprocess.run(
                ["git", "show", f"{source_commit}:{relative}"], cwd=ROOT, check=True, capture_output=True
            ).stdout
            current_hash, source_hash = _sha256_bytes(current), _sha256_bytes(source)
            if current_hash != source_hash:
                raise RuntimeError(f"immutable input differs from frozen source commit: {relative}")
            correlation, direct_msd = _read_curve(path, header)
            correlations[condition].append(correlation)
            direct_msds[condition].append(direct_msd)
            audit.append({
                "condition": condition, "run_id": run_id, "path": relative,
                "sha256_current": current_hash, "sha256_source_commit": source_hash,
                "schema_valid": True, "lag_count": len(correlation), "lag_min": 0,
                "lag_max": len(correlation) - 1, "immutable_match": True,
            })
    return correlations, direct_msds, audit


def _mean_curve(curves: Sequence[Sequence[float]]) -> List[float]:
    return [statistics.fmean(curve[lag] for curve in curves) for lag in range(len(curves[0]))]


def _sem(curves: Sequence[Sequence[float]], lag: int) -> float:
    return statistics.stdev(curve[lag] for curve in curves) / math.sqrt(len(curves))


def _quantile(values: Sequence[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _r2(target: Sequence[float], prediction: Sequence[float]) -> float:
    values = target[1:]
    center = statistics.fmean(values)
    denominator = sum((value - center) ** 2 for value in values)
    return 1.0 - sum((actual - estimate) ** 2 for actual, estimate in zip(values, prediction[1:])) / denominator


def _rmse(target: Sequence[float], prediction: Sequence[float]) -> float:
    return math.sqrt(statistics.fmean((actual - estimate) ** 2 for actual, estimate in zip(target[1:], prediction[1:])))


def _metrics(target: Sequence[float], prediction: Sequence[float]) -> dict:
    endpoint_target, endpoint_prediction = target[-1], prediction[-1]
    return {
        "full_curve_r2": _r2(target, prediction),
        "full_curve_rmse": _rmse(target, prediction),
        "endpoint_direct_msd_256": endpoint_target,
        "endpoint_predicted_msd_256": endpoint_prediction,
        "endpoint_residual_direct_minus_predicted": endpoint_target - endpoint_prediction,
        "endpoint_ratio_predicted_over_direct": endpoint_prediction / endpoint_target,
    }


def _bootstrap(correlations: Dict[str, List[List[float]]], direct_msds: Dict[str, List[List[float]]], replicates: int, seed: int) -> Dict[str, List[float]]:
    rng = random.Random(seed)
    names = [
        "full_curve_r2", "full_curve_rmse", "endpoint_direct_msd_256",
        "endpoint_predicted_msd_256", "endpoint_residual_direct_minus_predicted",
        "endpoint_ratio_predicted_over_direct",
    ]
    values = {name: [] for name in names}
    for _ in range(replicates):
        static_indices = [rng.randrange(8) for _ in range(8)]
        tau10_indices = [rng.randrange(8) for _ in range(8)]
        static = _mean_curve([correlations["static"][index] for index in static_indices])
        tau10_correlation = _mean_curve([correlations["fast_tau10"][index] for index in tau10_indices])
        target = _mean_curve([direct_msds["fast_tau10"][index] for index in tau10_indices])
        prediction = green_kubo_msd(predict_tau10_correlation(static, tau10_correlation[0]))
        for name, value in _metrics(target, prediction).items():
            values[name].append(value)
    return values


def _write_csv(path: Path, rows: Sequence[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _points(values: Sequence[float], low: float, high: float, left: int, right: int, top: int, bottom: int) -> str:
    scale = high - low if high > low else 1.0
    return " ".join(f"{left + (right-left)*index/(len(values)-1):.2f},{bottom - (bottom-top)*(value-low)/scale:.2f}" for index, value in enumerate(values))


def _make_figure(path: Path, direct: Sequence[float], prediction: Sequence[float], metrics: dict, decision: str) -> None:
    """Write a dependency-free vector validation figure; rasterization is an external QA step."""
    path.parent.mkdir(parents=True, exist_ok=True)
    residual = [actual - estimate for actual, estimate in zip(direct, prediction)]
    def limits(values: Sequence[float]) -> Tuple[float, float]:
        low, high = min(values), max(values)
        pad = max(0.1 * (high-low), 0.5)
        return low-pad, high+pad
    msd_low, msd_high = limits(list(direct) + list(prediction))
    res_low, res_high = limits(residual)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="900" viewBox="0 0 1200 900">
<rect width="1200" height="900" fill="white"/>
<style>text {{ font-family: Times New Roman, Times, serif; fill:#111; }} .axis {{ stroke:#111; stroke-width:2; fill:none; }} .curve {{ fill:none; stroke-width:2.4; }} .title {{ font-size:28px; font-weight:bold; }} .label {{ font-size:25px; font-weight:bold; }} .note {{ font-size:20px; }} .small {{ font-size:17px; }}</style>
<text x="90" y="45" class="title">T019 held-out finite-time MSD transfer — {decision}</text>
<text x="90" y="72" class="small">T002 processed curves, M=100, p=0.38; lambda fixed from T018 tau=100; all horizons end at s=256.</text>
<rect x="100" y="110" width="1000" height="300" class="axis"/>
<polyline points="{_points(direct, msd_low, msd_high, 100, 1100, 110, 410)}" class="curve" stroke="#b2182b"/>
<polyline points="{_points(prediction, msd_low, msd_high, 100, 1100, 110, 410)}" class="curve" stroke="#2166ac" stroke-dasharray="10 6"/>
<text x="135" y="145" class="note" fill="#b2182b">stored direct stationary MSD</text><text x="480" y="145" class="note" fill="#2166ac">T018-frozen Green--Kubo prediction</text>
<text x="93" y="305" class="label" transform="rotate(-90 93,305)">MSD(s)</text>
<text x="104" y="435" class="small">0</text><text x="587" y="435" class="small">128</text><text x="1070" y="435" class="small">256</text>
<text x="35" y="400" class="small">{msd_low:.0f}</text><text x="35" y="130" class="small">{msd_high:.0f}</text>
<rect x="100" y="510" width="1000" height="270" class="axis"/>
<line x1="100" y1="{780-(780-510)*(0-res_low)/(res_high-res_low):.2f}" x2="1100" y2="{780-(780-510)*(0-res_low)/(res_high-res_low):.2f}" stroke="#111" stroke-width="1.2"/>
<polyline points="{_points(residual, res_low, res_high, 100, 1100, 510, 780)}" class="curve" stroke="#4d4d4d"/>
<text x="93" y="715" class="label" transform="rotate(-90 93,715)">direct − predicted</text>
<text x="520" y="825" class="label">observed horizon s</text>
<text x="104" y="805" class="small">0</text><text x="587" y="805" class="small">128</text><text x="1070" y="805" class="small">256</text>
<text x="35" y="770" class="small">{res_low:.0f}</text><text x="35" y="530" class="small">{res_high:.0f}</text>
<text x="145" y="560" class="note">R²={metrics['full_curve_r2']:.4f}; RMSE={metrics['full_curve_rmse']:.4f}; endpoint ratio={metrics['endpoint_ratio_predicted_over_direct']:.4f}</text>
<text x="145" y="587" class="small">Primary uncertainty: independent condition-level run-ID bootstrap (8 run IDs per condition; 10,000 replicates).</text>
<text x="145" y="612" class="small">This finite-horizon comparison is not an asymptotic MSD, D∞, Q_tr, or causal-mechanism claim.</text>
</svg>'''
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    if spec["status"] != "FROZEN_BEFORE_DERIVED_OUTCOMES":
        raise RuntimeError("T019 specification is not frozen")
    correlations, direct_msds, audit = load_and_validate(spec)
    static = _mean_curve(correlations["static"])
    tau10_correlation = _mean_curve(correlations["fast_tau10"])
    direct = _mean_curve(direct_msds["fast_tau10"])
    prediction = green_kubo_msd(predict_tau10_correlation(static, tau10_correlation[0]))
    metrics = _metrics(direct, prediction)
    bootstrap = _bootstrap(correlations, direct_msds, spec["inference"]["bootstrap_replicates"], spec["inference"]["bootstrap_seed"])
    intervals = {name: (_quantile(values, 0.025), _quantile(values, 0.975)) for name, values in bootstrap.items()}
    endpoint_positive = metrics["endpoint_direct_msd_256"] > 0.0 and metrics["endpoint_predicted_msd_256"] > 0.0
    passed = metrics["full_curve_r2"] >= 0.50 and endpoint_positive and 0.5 <= metrics["endpoint_ratio_predicted_over_direct"] <= 2.0
    decision = "PASS" if passed else "FAIL"
    tables = EXPERIMENT / "tables"
    _write_csv(tables / "input_validation.csv", audit)
    _write_csv(tables / "heldout_msd_curve.csv", [{
        "horizon": horizon,
        "direct_stationary_msd_mean": direct[horizon],
        "direct_stationary_msd_run_sem": _sem(direct_msds["fast_tau10"], horizon),
        "predicted_msd_mean": prediction[horizon],
        "residual_direct_minus_predicted": direct[horizon] - prediction[horizon],
    } for horizon in range(257)])
    summary_rows = []
    for name, value in metrics.items():
        summary_rows.append({"metric": name, "estimate": value, "ci95_low": intervals[name][0], "ci95_high": intervals[name][1], "unit": "MSD units" if "msd" in name or "residual" in name or "rmse" in name else "dimensionless"})
    summary_rows.extend([
        {"metric": "endpoint_both_positive", "estimate": int(endpoint_positive), "ci95_low": "", "ci95_high": "", "unit": "boolean"},
        {"metric": "preregistered_decision", "estimate": decision, "ci95_low": "", "ci95_high": "", "unit": "PASS requires R2>=0.50, positive endpoints, endpoint ratio in [0.5,2.0]"},
    ])
    _write_csv(tables / "heldout_msd_summary.csv", summary_rows)
    _make_figure(EXPERIMENT / "figures/heldout_msd_transfer.svg", direct, prediction, metrics, decision)
    report = f'''# T019 — Finite-time MSD transfer report

## Frozen question and map

This is the one authorized extension of the frozen T018 candidate. It fixes `lambda=2.44460175`, the `tau=100` calibration / `tau=10` held-out split, and the observed `C_dyn(0)` boundary convention. For `tau=10`, `C_pred(0)=C_dyn,obs(0)` and `C_pred(k)=exp(-lambda*k/10) C_fr(k)` for `k>=1`; no direct-MSD datum fits a parameter.

The only correlation-to-MSD map is the exact finite discrete stationary Green--Kubo identity

\[
MSD_{{pred}}(s)=sC_{{pred}}(0)+2\\sum_{{u=1}}^{{s-1}}(s-u)C_{{pred}}(u),\\qquad s=0,\\ldots,256.
\]

The target is the independently stored `fast_tau10` direct stationary MSD at every horizon. All 24 T002 processed input files are byte-matched to `{spec['source']['t002_data_commit']}`; `input_validation.csv` records schema and lags 0--256.

## Result: preregistered {decision}

For the held-out mean curve, `R2={metrics['full_curve_r2']:.6f}` (primary independent condition-level run-ID bootstrap 95% interval [{intervals['full_curve_r2'][0]:.6f}, {intervals['full_curve_r2'][1]:.6f}]) and `RMSE={metrics['full_curve_rmse']:.6f}` (95% [{intervals['full_curve_rmse'][0]:.6f}, {intervals['full_curve_rmse'][1]:.6f}]). At `s=256`, stored direct MSD is `{metrics['endpoint_direct_msd_256']:.6f}` (95% [{intervals['endpoint_direct_msd_256'][0]:.6f}, {intervals['endpoint_direct_msd_256'][1]:.6f}]) and prediction is `{metrics['endpoint_predicted_msd_256']:.6f}` (95% [{intervals['endpoint_predicted_msd_256'][0]:.6f}, {intervals['endpoint_predicted_msd_256'][1]:.6f}]). The endpoint residual (direct minus predicted) is `{metrics['endpoint_residual_direct_minus_predicted']:.6f}`; predicted/direct endpoint ratio is `{metrics['endpoint_ratio_predicted_over_direct']:.6f}` (95% [{intervals['endpoint_ratio_predicted_over_direct'][0]:.6f}, {intervals['endpoint_ratio_predicted_over_direct'][1]:.6f}]).

The fixed rule requires `R2>=0.50`, positive observed/predicted endpoints, and endpoint ratio in `[0.5,2.0]`; it records **{decision}**. Bootstrap intervals quantify uncertainty but do not amend the frozen point-estimate decision.

## Figure contract

**Question:** whether the frozen correlation candidate transfers to the stored direct finite-time MSD. **Data:** eight independent run IDs each for immutable static and held-out dynamic `tau=10` T002 processed curves (`M=100`, `p=0.38`); all 24 inputs are audited. **Top axis:** direct or predicted stationary `MSD(s)` against finite horizon `s`. **Lower axis:** direct minus prediction residual over the same horizons. **Curves:** red is stored direct target; blue dashed is the fixed T018 correlation map; gray is the residual, not a fit. **Meaning:** agreement is a bounded prediction from a frozen return kernel to a finite direct-MSD curve. **Validity:** only observed horizons through 256 and an eight-run condition-level bootstrap are present. **Conclusion:** this records the predeclared candidate result; it neither identifies `Q_tr` nor supports a causal mechanism, asymptotic Green--Kubo limit, or `D_infinity`.

## Limitations

The direct-MSD record shares the original T002 experiment with the processed correlation record but is not used in calibration; it is a held-out observable rather than an independently generated trajectory ensemble. The raw velocity archive remains unavailable, a strengthening reproducibility limitation. No simulation, archive retrieval, T010/T011 change, or manuscript change occurred.
'''
    (EXPERIMENT / "REPORT.md").write_text(report, encoding="utf-8")
    provenance = {
        "task": "T019", "frozen_spec_sha256": _sha256_bytes(SPEC_PATH.read_bytes()),
        "input_source_commit": spec["source"]["t002_data_commit"], "input_source_id": spec["source"]["t002_source_id"],
        "t018_formula": spec["frozen_t018_candidate"]["formula_positive_lag"], "t018_lambda": spec["frozen_t018_candidate"]["lambda"],
        "script_sha256": _sha256_bytes(HERE.read_bytes()), "input_files_validated": len(audit),
        "bootstrap": spec["inference"], "decision": decision,
    }
    (EXPERIMENT / "PROVENANCE.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"decision": decision, **metrics}, sort_keys=True))


if __name__ == "__main__":
    main()
