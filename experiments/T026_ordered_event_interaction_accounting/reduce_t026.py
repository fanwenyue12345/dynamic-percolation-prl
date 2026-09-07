"""Pure accounting primitives for T026's pre-production contract.

This module deliberately has no archive paths, simulator calls, or production
data readers.  Its first use is to establish the five synthetic gates.
"""

import copy
import random
import statistics


MIN_VALID_DRAWS = 1600


def supported_equal_run_mean(run_values, key, minimum_runs=4):
    """Return the equal-run mean when the registered support threshold is met."""
    values = [run[key] for run in run_values if key in run]
    return statistics.fmean(values) if len(values) >= minimum_runs else None


def _is_control(record):
    return not record["changed"] and record["attempts"] > 0


def _pair_class(record):
    if record["changed"]:
        return 1
    if _is_control(record):
        return 0
    return None


def ordered_pair_exposure(events, horizon, supported_strata):
    """Count each supported changed/changed ordered tuple once.

    The denominator is eligible return-budget origins, rather than all possible
    separations.  Thus ``rho_pair`` is an interaction density per signed-budget
    origin and can multiply the four-cell response without an arbitrary factor.
    """
    if horizon < 2 or len(events) < horizon or not events or not events[0]:
        raise ValueError("events must support at least one ordered pair")
    walkers = len(events[0])
    if any(len(row) != walkers for row in events):
        raise ValueError("event walker dimensions differ")
    origins_per_walker = len(events) - horizon + 1
    tuples = []
    for walker in range(walkers):
        for start in range(origins_per_walker):
            first = events[start][walker]
            if not first["changed"]:
                continue
            for separation in range(1, horizon):
                second = events[start + separation][walker]
                stratum = (first["mask"], second["mask"])
                if second["changed"] and stratum in supported_strata:
                    tuples.append((walker, start, separation))
    origin_count = origins_per_walker * walkers
    return {
        "origin_count": origin_count,
        "pair_count": len(tuples),
        "tuples": tuple(tuples),
        "rho_pair": len(tuples) / origin_count,
    }


def four_cell_interaction(cells):
    """Return the exact alternating contrast for a single matched pair stratum."""
    required = {(1, 1), (1, 0), (0, 1), (0, 0)}
    if set(cells) != required:
        raise ValueError("four-cell interaction requires exactly E/E, E/U, U/E, U/U")
    return cells[(1, 1)] - cells[(1, 0)] - cells[(0, 1)] + cells[(0, 0)]


def pair_prediction(p_immediate, rho_pair, interaction):
    """Apply only the non-additive pair correction to the fixed immediate term."""
    return p_immediate + rho_pair * interaction


def draw_predictions(development_runs, confirmation_run, masks, strata):
    """Recompute every no-fit predictor from one development bootstrap sample."""
    deltas = {mask: supported_equal_run_mean([run["immediate"] for run in development_runs], mask)
              for mask in masks}
    interactions = {stratum: supported_equal_run_mean([run["interaction"] for run in development_runs], stratum)
                    for stratum in strata}
    if any(value is None for value in deltas.values()) or any(value is None for value in interactions.values()):
        return None
    p_immediate = sum(confirmation_run["pi"][mask] * deltas[mask] for mask in masks)
    interaction = statistics.fmean(interactions.values())
    return {"P_imm": p_immediate,
            "P_pair": pair_prediction(p_immediate, confirmation_run["rho_pair"], interaction),
            "P_control": pair_prediction(p_immediate, confirmation_run["rho_control"], interaction)}


def four_cell_samples(events, budgets, horizon):
    """Group first-origin budgets by exact ordered pair pre-mask stratum and cell."""
    if len(events) != len(budgets) or not events or not events[0]:
        raise ValueError("events and budgets must share a non-empty time axis")
    walkers = len(events[0])
    if any(len(row) != walkers for row in events) or any(len(row) != walkers for row in budgets):
        raise ValueError("event and budget walker dimensions differ")
    if horizon < 2 or len(events) < horizon:
        raise ValueError("horizon does not admit an ordered pair")
    cells_by_stratum = {}
    for walker in range(walkers):
        for start in range(len(events) - horizon + 1):
            first = events[start][walker]
            first_class = _pair_class(first)
            if first_class is None:
                continue
            for separation in range(1, horizon):
                second = events[start + separation][walker]
                second_class = _pair_class(second)
                if second_class is None:
                    continue
                stratum = (first["mask"], second["mask"])
                cells = cells_by_stratum.setdefault(stratum, {
                    (1, 1): [], (1, 0): [], (0, 1): [], (0, 0): [],
                })
                cells[(first_class, second_class)].append(budgets[start][walker])
    return cells_by_stratum


def timestamp_permuted_changed_flags(events, permutations):
    """Move changed flags within a walker/pre-mask stratum by a locked permutation.

    ``permutations[(walker, mask)]`` maps each local source rank to its local
    destination rank.  The operation changes only temporal placement of the
    changed flag; event number, walker identity, masks, and control metadata
    remain intact.
    """
    if not events or not events[0]:
        raise ValueError("event record is empty")
    result = copy.deepcopy(events)
    walkers = len(events[0])
    if any(len(row) != walkers for row in events):
        raise ValueError("event walker dimensions differ")
    for walker in range(walkers):
        masks = sorted({row[walker]["mask"] for row in events})
        for mask in masks:
            positions = [time for time, row in enumerate(events) if row[walker]["mask"] == mask]
            permutation = tuple(permutations.get((walker, mask), range(len(positions))))
            if sorted(permutation) != list(range(len(positions))):
                raise ValueError("timestamp permutation is not bijective")
            original = [events[time][walker]["changed"] for time in positions]
            for source_rank, destination_rank in enumerate(permutation):
                result[positions[destination_rank]][walker]["changed"] = original[source_rank]
    return result


def bootstrap_schedule(seed, development_ids, confirmation_ids, static_ids, draws, sample_size):
    """Construct deterministic, independent outer-run bootstrap index vectors."""
    generator = random.Random(seed)

    def sample(ids):
        if not ids:
            raise ValueError("each bootstrap population must be non-empty")
        return tuple(ids[generator.randrange(len(ids))] for _ in range(sample_size))

    return tuple({
        "development": sample(development_ids),
        "confirmation_dynamic": sample(confirmation_ids),
        "static_reference": sample(static_ids),
    } for _ in range(draws))


def classify_outcome(metrics):
    """Apply the pre-registered bounded PASS/FAIL/INCONCLUSIVE decision rule."""
    if not metrics["technical"] or not metrics["support"] or metrics["valid_draws"] < MIN_VALID_DRAWS:
        return "INCONCLUSIVE"
    if (metrics["immediate_z"] >= 5.0 and metrics["pair_z"] <= 2.0
            and metrics["explained_lower"] >= 0.50 and metrics["control_lower"] < 0.50):
        return "PASS"
    if metrics["immediate_z"] >= 5.0 and metrics["explained_upper"] <= 0.0:
        return "FAIL"
    return "INCONCLUSIVE"
