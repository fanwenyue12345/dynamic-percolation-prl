import sys
from pathlib import Path

TASK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TASK))

from aggregate_t004 import matching_strict_ranks


def test_matching_strict_ranks_accepts_identical_nonmonotonic_rank_order():
    assert matching_strict_ranks((12, 4, 8), (9, 3, 6), (15, 5, 10))


def test_matching_strict_ranks_rejects_discordant_rank_order():
    assert not matching_strict_ranks((12, 4, 8), (3, 9, 6), (15, 5, 10))


def test_matching_strict_ranks_rejects_ties_and_censoring():
    assert not matching_strict_ranks((12, 4, 4), (9, 3, 6), (15, 5, 10))
    assert not matching_strict_ranks((12, None, 8), (9, 3, 6), (15, 5, 10))


if __name__ == "__main__":
    test_matching_strict_ranks_accepts_identical_nonmonotonic_rank_order()
    test_matching_strict_ranks_rejects_discordant_rank_order()
    test_matching_strict_ranks_rejects_ties_and_censoring()
    print("T004 rank-definition tests: PASS")
