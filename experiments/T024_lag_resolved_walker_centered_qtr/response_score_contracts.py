"""Frozen T024 response and scoring contracts; never invoked by technical preflight."""

import math
import random
import statistics


HORIZON = 256
BOOTSTRAPS = 2000
BOOTSTRAP_SEED = 20260904
OCCUPANCIES = ("p030", "p045")


def _validate_curve(curve, name):
    if len(curve) != HORIZON:
        raise ValueError(f"{name} must contain exactly the frozen 256 lags")


def predict_dynamic_correlation(q_tr, frozen_reference):
    """C_hat_dyn,r(l)=Q_tr,r(l)*mean(C_fr,201..206(l)); no fit is applied."""
    _validate_curve(q_tr, "Q_tr")
    _validate_curve(frozen_reference, "frozen reference")
    return [q * correlation for q, correlation in zip(q_tr, frozen_reference)]


def weighted_relative_error(predicted, dynamic, frozen_reference):
    """Frozen weighted error ratio; a zero denominator is a hard protocol error."""
    _validate_curve(predicted, "predicted correlation")
    _validate_curve(dynamic, "dynamic correlation")
    _validate_curve(frozen_reference, "frozen reference")
    numerator = sum((HORIZON - lag) * (predicted[lag] - dynamic[lag]) ** 2
                    for lag in range(1, HORIZON))
    denominator = sum((HORIZON - lag) * (frozen_reference[lag] - dynamic[lag]) ** 2
                      for lag in range(1, HORIZON))
    if denominator == 0.0:
        raise ValueError("frozen relative-error denominator is zero")
    return numerator / denominator


def _curve_mean(curves):
    if not curves:
        raise ValueError("mean requires at least one run-level curve")
    for curve in curves:
        _validate_curve(curve, "run-level curve")
    return [statistics.fmean(values) for values in zip(*curves)]


def joint_predictive_fraction(predicted_by_condition, dynamic_by_condition, frozen_reference_by_condition,
                              draws=BOOTSTRAPS, seed=BOOTSTRAP_SEED):
    """Paired held-out run-ID bootstrap; the six frozen-reference runs are not resampled."""
    if draws != BOOTSTRAPS:
        raise ValueError("T024 permits exactly 2,000 bootstrap draws")
    if set(predicted_by_condition) != set(OCCUPANCIES) or set(dynamic_by_condition) != set(OCCUPANCIES):
        raise ValueError("both frozen occupancies are required")
    generator = random.Random(seed)
    successes = 0
    for _ in range(draws):
        condition_passes = []
        for occupancy in OCCUPANCIES:
            predicted = predicted_by_condition[occupancy]
            dynamic = dynamic_by_condition[occupancy]
            if len(predicted) != 6 or len(dynamic) != 6:
                raise ValueError("each occupancy requires exactly six paired held-out runs")
            indices = [generator.randrange(6) for _ in range(6)]
            ratio = weighted_relative_error(
                _curve_mean([predicted[index] for index in indices]),
                _curve_mean([dynamic[index] for index in indices]),
                frozen_reference_by_condition[occupancy],
            )
            condition_passes.append(ratio < 0.80 ** 2)
        successes += int(all(condition_passes))
    return successes / BOOTSTRAPS


def paired_run_z(reconstructed, direct):
    """Frozen absolute paired outer-run z with no zero-SEM workaround beyond exact equality."""
    if len(reconstructed) != len(direct) or len(reconstructed) < 2:
        raise ValueError("paired z requires at least two aligned run-level values")
    differences = [left - right for left, right in zip(reconstructed, direct)]
    mean = statistics.fmean(differences)
    sem = statistics.stdev(differences) / math.sqrt(len(differences))
    if sem == 0.0:
        return 0.0 if mean == 0.0 else math.inf
    return abs(mean) / sem


def classify_disposition(f_pred, direct_heldout_msd_z, response_reconstruction_z):
    """Apply the reviewer's frozen PASS/FAIL/INCONCLUSIVE rule exactly."""
    if len(direct_heldout_msd_z) != 2 or len(response_reconstruction_z) != 2:
        raise ValueError("both occupancies require one z score per required check")
    if any(abs(z) > 2.0 for z in response_reconstruction_z):
        return "FAIL"
    if f_pred <= 0.20:
        return "FAIL"
    if f_pred >= 0.80 and all(abs(z) <= 2.0 for z in direct_heldout_msd_z):
        return "PASS"
    return "INCONCLUSIVE"
