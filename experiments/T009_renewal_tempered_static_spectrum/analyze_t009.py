#!/usr/bin/env python3
"""Frozen discrete-time reconstruction and availability gate for T009."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


def mode_correlation(modes: list[dict[str, float]], amplitude: float, tau: float,
                     exponent: float, max_lag: int) -> list[float]:
    """Return sum_j w_j [lambda_j exp(-a tau^-1 omega_j^-x)]^n exactly."""
    if amplitude < 0.0 or tau <= 0.0 or max_lag < 0:
        raise ValueError("invalid frozen mode-tempering arguments")
    values: list[float] = []
    for lag in range(max_lag + 1):
        total = 0.0
        for mode in modes:
            lam, weight = float(mode["lambda"]), float(mode["weight"])
            omega = 1.0 - lam
            if weight and omega <= 0.0 and amplitude:
                raise ValueError("nonzero conserved mode is incompatible with positive tempering")
            survival = 1.0 if amplitude == 0.0 else math.exp(-(amplitude / tau) * omega ** (-exponent))
            total += weight * (lam * survival) ** lag
        values.append(total)
    return values


def scalar_null(frozen_correlation: list[float], amplitude: float, tau: float) -> list[float]:
    """The frozen scalar-null: same fitted amplitude and no additive tail."""
    if amplitude < 0.0 or tau <= 0.0:
        raise ValueError("invalid scalar-null arguments")
    return [value * math.exp(-amplitude * lag / tau) for lag, value in enumerate(frozen_correlation)]


def green_kubo_reconstruct(correlation: list[float]) -> dict[str, list[float | None]]:
    """Exact finite discrete-time MSD, slope K, alpha, and Fejer diffusion."""
    if not correlation:
        raise ValueError("correlation cannot be empty")
    c0 = correlation[0]
    msd: list[float] = [0.0]
    K: list[float] = [c0]
    alpha: list[float | None] = [None]
    D_fejer: list[float | None] = [None]
    cumulative = c0
    for n in range(1, len(correlation)):
        msd_n = n * c0 + 2.0 * sum((n - lag) * correlation[lag] for lag in range(1, n))
        cumulative += 2.0 * correlation[n]
        msd.append(msd_n)
        K.append(cumulative)
        alpha.append(n * cumulative / msd_n if msd_n else None)
        D_fejer.append(msd_n / (4.0 * n))
    return {"msd": msd, "K": K, "alpha": alpha, "D_fejer": D_fejer}


def infinite_time_diffusion(modes: list[dict[str, float]], amplitude: float, tau: float,
                            exponent: float) -> float:
    """Exact two-dimensional Abel/Green--Kubo sum for a finite stable mode list."""
    total = 0.0
    for mode in modes:
        lam, weight = float(mode["lambda"]), float(mode["weight"])
        omega = 1.0 - lam
        if weight and omega <= 0.0 and amplitude:
            raise ValueError("nonzero conserved mode is incompatible with positive tempering")
        q = lam if amplitude == 0.0 else lam * math.exp(-(amplitude / tau) * omega ** (-exponent))
        if abs(q) >= 1.0:
            raise ValueError("infinite Green--Kubo sum does not converge for this mode list")
        total += weight * (1.0 + q) / (1.0 - q)
    return total / 4.0


def preflight(task: Path) -> dict[str, Any]:
    """Check the frozen contract without opening a calibration or holdout analysis."""
    config = json.loads((task / "config.json").read_text())
    required = list(config["required_inputs"].values())
    missing = [relative for relative in required if not (task / relative).is_file()]
    classification = "ELIGIBLE" if not missing else "INELIGIBLE"
    return {
        "task": config["task"],
        "classification": classification,
        "can_calibrate": not missing,
        "can_compare_holdout": not missing,
        "missing_inputs": missing,
        "calibration_condition": config["calibration"],
        "holdout_condition": config["holdout"],
        "inventory_finding": "The repository contains T002 run-resolved velocity/MSD data only at p=0.38 and T008 p=0.50 paired H=64 endpoint records only; neither supplies the frozen T009 spectrum-plus-calibration-plus-holdout contract.",
        "action": "No amplitude fit and no holdout comparison are permitted until every frozen input with SHA-256 provenance is supplied." if missing else "Proceed with the frozen calibration and holdout comparison."
    }


def main() -> None:
    task = Path(__file__).resolve().parent
    result = preflight(task)
    output = task / "data" / "processed"
    output.mkdir(parents=True, exist_ok=True)
    (output / "input_availability.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
