#!/usr/bin/env python3
"""Pure-Python, synthetic-only implementation of the frozen T012 estimators.

This module accepts explicit in-memory ``RunPacket`` objects. It has no file
discovery or physical-input reader, so a caller must construct every packet
deliberately. The runner constructs deterministic synthetic packets only.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Mapping, Optional, Sequence


BOOTSTRAP_SEED = 12011
PERMUTATION_SEED = 12012
_MASK_128 = (1 << 128) - 1
_PCG64_MULTIPLIER = 47026247687942121848144207491837523525
_PCG64_INCREMENT = 117397592171526113268558934119004209487


class Pcg64:
    """Pinned PCG-XSL-RR 128/64 stream for this sealed package.

    The transition is the PCG 128-bit LCG with its canonical XSL-RR output
    permutation.  Seeding uses the standard setseq sequence: advance from zero
    with the frozen odd increment, add the integer seed, then advance once.
    ``bounded`` uses rejection sampling, never a modulo reduction.
    """

    def __init__(self, seed: int):
        if not 0 <= seed <= _MASK_128:
            raise ValueError("seed must fit in 128 bits")
        self.state = 0
        self._advance()
        self.state = (self.state + seed) & _MASK_128
        self._advance()

    def _advance(self) -> None:
        self.state = (self.state * _PCG64_MULTIPLIER + _PCG64_INCREMENT) & _MASK_128

    def next_u64(self) -> int:
        old_state = self.state
        self._advance()
        xorshifted = (old_state ^ (old_state >> 64)) & ((1 << 64) - 1)
        rotation = old_state >> 122
        return ((xorshifted >> rotation) | (xorshifted << ((-rotation) & 63))) & ((1 << 64) - 1)

    def bounded(self, bound: int) -> int:
        if bound <= 0:
            raise ValueError("bound must be positive")
        limit = ((1 << 64) // bound) * bound
        while True:
            value = self.next_u64()
            if value < limit:
                return value % bound


@dataclass(frozen=True)
class RunPacket:
    run_id: int
    same_run: tuple[float, ...]
    donor_pair_components: Mapping[int, tuple[float, ...]]
    return_even: tuple[float, ...]
    return_odd: tuple[float, ...]


@dataclass(frozen=True)
class SlotEstimate:
    source_run_id: int
    structural_crossing: Optional[int]
    even_crossing: Optional[int]
    odd_crossing: Optional[int]
    failure: Optional[str]


@dataclass(frozen=True)
class DrawResult:
    slot_ids: tuple[int, ...]
    estimates: tuple[SlotEstimate, ...]
    rho_even: Optional[float]
    rho_odd: Optional[float]
    failure: Optional[str]


def first_persistent_crossing(values: Sequence[float], span: int) -> Optional[int]:
    """Return the first integer index in a complete <= exp(-1) block."""
    if span <= 0:
        raise ValueError("persistence span must be positive")
    threshold = math.exp(-1)
    for start in range(0, len(values) - span + 1):
        block = values[start:start + span]
        if all(math.isfinite(value) and value <= threshold for value in block):
            return start
    return None


def _midranks(values: Sequence[float]) -> list[float]:
    ordered = sorted(enumerate(values), key=lambda pair: pair[1])
    ranks = [0.0] * len(values)
    position = 0
    while position < len(ordered):
        end = position + 1
        while end < len(ordered) and ordered[end][1] == ordered[position][1]:
            end += 1
        average = ((position + 1) + end) / 2.0
        for index in range(position, end):
            ranks[ordered[index][0]] = average
        position = end
    return ranks


def midrank_spearman(left: Sequence[float], right: Sequence[float]) -> Optional[float]:
    """Pearson correlation of average ranks, or None for a constant vector."""
    if len(left) != len(right) or len(left) < 2:
        raise ValueError("rank vectors require equal length >= 2")
    if not all(math.isfinite(value) for value in (*left, *right)):
        return None
    a = _midranks(left)
    b = _midranks(right)
    mean_a = sum(a) / len(a)
    mean_b = sum(b) / len(b)
    centered_a = [value - mean_a for value in a]
    centered_b = [value - mean_b for value in b]
    norm_a = sum(value * value for value in centered_a)
    norm_b = sum(value * value for value in centered_b)
    if norm_a == 0.0 or norm_b == 0.0:
        return None
    return sum(x * y for x, y in zip(centered_a, centered_b)) / math.sqrt(norm_a * norm_b)


def eligible_donor_pairs(slot_ids: Sequence[int], target_id: int) -> list[tuple[int, int]]:
    """Return ordered all-distinct donor slot pairs for one bootstrap target."""
    return [
        (left, right)
        for left in range(len(slot_ids))
        for right in range(len(slot_ids))
        if left != right
        and slot_ids[left] != target_id
        and slot_ids[right] != target_id
        and slot_ids[left] != slot_ids[right]
    ]


def donor_baseline(packets: dict[int, RunPacket], slot_ids: Sequence[int], target_id: int) -> Optional[tuple[float, ...]]:
    """Equal-weight mean of the exact ordered donor-pair kernel.

    A sparse synthetic kernel map has a mathematically exact zero default;
    nonzero values are stored as ``K(left_id, right_id)`` on the left packet.
    Grouping labelled slot pairs by their ordered raw IDs preserves every
    duplicate-slot multiplicity while avoiding a redundant per-slot loop.
    """
    multiplicities = {}
    for source_id in slot_ids:
        if source_id != target_id:
            multiplicities[source_id] = multiplicities.get(source_id, 0) + 1
    if len(multiplicities) < 2:
        return None
    length = len(packets[target_id].same_run)
    zero = (0.0,) * length
    if all(not packets[source_id].donor_pair_components for source_id in multiplicities):
        # The sparse synthetic fixture declares every pair kernel to be zero.
        # This is the exact ordered-pair mean, without a cubic slot-by-lag loop.
        return zero
    weighted_kernels: list[tuple[int, tuple[float, ...]]] = []
    for left_id, left_count in multiplicities.items():
        for right_id, right_count in multiplicities.items():
            if left_id == right_id:
                continue
            curve = packets[left_id].donor_pair_components.get(right_id, zero)
            if len(curve) != length:
                raise ValueError("donor-pair kernel lengths differ")
            weighted_kernels.append((left_count * right_count, curve))
    pair_count = sum(weight for weight, _ in weighted_kernels)
    if pair_count == 0:
        return None
    return tuple(
        sum(weight * curve[lag] for weight, curve in weighted_kernels) / pair_count
        for lag in range(length)
    )


def _crossings_for_target(
    packets: dict[int, RunPacket], slot_ids: Sequence[int], target_id: int,
    structural_span: int, return_span: int,
) -> SlotEstimate:
    packet = packets[target_id]
    baseline = donor_baseline(packets, slot_ids, target_id)
    if baseline is None:
        return SlotEstimate(target_id, None, None, None, "INSUFFICIENT_DISTINCT_DONORS")
    if not (len(packet.same_run) == len(packet.return_even) == len(packet.return_odd) == len(baseline)):
        raise ValueError("run packet curves must have equal length")
    denominator = packet.same_run[0] - baseline[0]
    if not math.isfinite(denominator) or denominator == 0.0:
        return SlotEstimate(target_id, None, None, None, "INVALID_NORMALIZATION")
    normalized = tuple((value - reference) / denominator for value, reference in zip(packet.same_run, baseline))
    structural = first_persistent_crossing(normalized, structural_span)
    even = first_persistent_crossing(packet.return_even, return_span)
    odd = first_persistent_crossing(packet.return_odd, return_span)
    if structural is None or even is None or odd is None:
        return SlotEstimate(target_id, structural, even, odd, "CENSORED_OR_UNDEFINED_CROSSING")
    return SlotEstimate(target_id, structural, even, odd, None)


def evaluate_slots(
    packets: dict[int, RunPacket], slot_ids: Sequence[int],
    structural_span: int = 16, return_span: int = 8,
) -> DrawResult:
    """Re-estimate all crossings for one bootstrap draw; never redraw failures."""
    # Duplicated source IDs are still distinct labelled slots in the rank
    # vectors, but their raw inputs and donor pool are identical.  Cache only
    # the deterministic re-estimation, then retain one record per slot.
    by_source = {
        target_id: _crossings_for_target(packets, slot_ids, target_id, structural_span, return_span)
        for target_id in set(slot_ids)
    }
    estimates = tuple(by_source[target_id] for target_id in slot_ids)
    first_failure = next((item.failure for item in estimates if item.failure), None)
    if first_failure:
        return DrawResult(tuple(slot_ids), estimates, None, None, first_failure)
    structural = [item.structural_crossing for item in estimates]
    even = [item.even_crossing for item in estimates]
    odd = [item.odd_crossing for item in estimates]
    rho_even = midrank_spearman(structural, even)  # type: ignore[arg-type]
    rho_odd = midrank_spearman(structural, odd)  # type: ignore[arg-type]
    if rho_even is None or rho_odd is None:
        return DrawResult(tuple(slot_ids), estimates, rho_even, rho_odd, "CONSTANT_RANK_VECTOR")
    return DrawResult(tuple(slot_ids), estimates, rho_even, rho_odd, None)


def bootstrap_results(
    packets: dict[int, RunPacket], draws: int = 10_000, seed: int = BOOTSTRAP_SEED,
    structural_span: int = 16, return_span: int = 8,
) -> list[DrawResult]:
    if draws <= 0:
        raise ValueError("draw count must be positive")
    ids = tuple(sorted(packets))
    rng = Pcg64(seed)
    return [
        evaluate_slots(
            packets,
            tuple(ids[rng.bounded(len(ids))] for _ in ids),
            structural_span=structural_span,
            return_span=return_span,
        )
        for _ in range(draws)
    ]


def full_permutations(count: int, size: int, seed: int = PERMUTATION_SEED) -> Iterable[list[int]]:
    """Yield independent uniform full permutations; fixed points are valid."""
    if count <= 0 or size <= 1:
        raise ValueError("permutation count must be positive and size >= 2")
    rng = Pcg64(seed)
    for _ in range(count):
        permutation = list(range(size))
        for right in range(size - 1, 0, -1):
            left = rng.bounded(right + 1)
            permutation[left], permutation[right] = permutation[right], permutation[left]
        yield permutation


def full_permutation_pvalue(
    structural: Sequence[float], returns: Sequence[float], permutations: Iterable[Sequence[int]],
) -> tuple[float, float, list[float]]:
    observed = midrank_spearman(structural, returns)
    if observed is None:
        raise ValueError("observed Spearman statistic is undefined")
    statistics = []
    for permutation in permutations:
        if sorted(permutation) != list(range(len(returns))):
            raise ValueError("permutation is not a full label permutation")
        statistic = midrank_spearman(structural, [returns[index] for index in permutation])
        if statistic is None:
            raise AssertionError("permuting nonconstant observed margins cannot be undefined")
        statistics.append(statistic)
    if not statistics:
        raise ValueError("at least one permutation is required")
    count = sum(statistic >= observed for statistic in statistics)
    return observed, (1.0 + count) / (1.0 + len(statistics)), statistics


def synthetic_packets(count: int = 24, length: int = 64) -> dict[int, RunPacket]:
    """Create algebraic raw-shaped stand-ins with a known positive association."""
    if count != 24:
        raise ValueError("the sealed preflight fixture requires exactly 24 packets")
    packets = {}
    ids = tuple(range(201, 225))
    for offset, run_id in enumerate(range(201, 225)):
        structural_tau = 3.0 + offset
        even_tau = 4.0 + offset
        odd_tau = 5.0 + offset
        packets[run_id] = RunPacket(
            run_id=run_id,
            same_run=tuple(math.exp(-lag / structural_tau) for lag in range(length)),
            donor_pair_components={},
            return_even=tuple(math.exp(-lag / even_tau) for lag in range(length)),
            return_odd=tuple(math.exp(-lag / odd_tau) for lag in range(length)),
        )
    return packets
