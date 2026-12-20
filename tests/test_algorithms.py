"""Correctness tests for the four coin change algorithms.

Run from the package root:  python -m pytest tests -q

Coverage, as the project manual asks:
  * ordinary cases checked by hand (D = {1, 3, 4}, A = 6 from the proposal);
  * a cross-check of DP, memo and exhaustive on every A <= 40 for 10 coin systems;
  * boundary cases (A = 0, a single coin of 1, k = 20, the A <= 10^6 limit);
  * adverse cases (no coin of 1, unreachable amounts, greedy counterexamples,
    deep recursion for the memo);
  * the greedy-safety check against known canonical and non-canonical systems.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coinchange import (  # noqa: E402
    ExhaustiveTimeout,
    dynamic,
    exhaustive,
    find_counterexample,
    greedy,
    memoized,
)
from coinchange.memo import memoized_with_depth  # noqa: E402

PKR = [1, 2, 5, 10, 20, 50, 100, 500, 1000, 5000]
PKR_75 = sorted(PKR + [75])

# Systems for the exact cross-check: canonical, non-canonical and without a coin of 1.
CROSS_CHECK_SYSTEMS = [
    [1],
    [1, 2, 5],
    [1, 3, 4],
    [1, 5, 10, 25],
    [1, 15, 25],
    [1, 7, 10],
    [2, 5],
    [3, 4],
    [4, 6, 9],
    [1, 2, 5, 10, 20, 50, 75],
]


# ---------- ordinary, hand-checked cases ----------

@pytest.mark.parametrize(
    "coins, amount, expected",
    [
        ([1, 3, 4], 6, 2),  # 3 + 3, from the proposal
        ([1, 3, 4], 7, 2),  # 4 + 3
        ([1, 5, 10, 25], 63, 6),  # 25 + 25 + 10 + 1 + 1 + 1
        ([1, 15, 25], 30, 2),  # 15 + 15
        (PKR, 380, 6),  # 100 x3 + 50 + 20 + 10
    ],
)
def test_exact_algorithms_match_hand_answers(coins, amount, expected):
    # exhaustive is exponential in k, so it joins only for the small systems
    fns = (dynamic, memoized, exhaustive) if len(coins) <= 4 else (dynamic, memoized)
    for fn in fns:
        result = fn(coins, amount)
        assert result.count == expected, fn.__name__
        assert result.total() == amount
        assert sum(result.used.values()) == result.count


def test_greedy_hand_cases():
    assert greedy([1, 3, 4], 6).used == {4: 1, 1: 2}  # 3 coins, optimum is 2
    assert greedy(PKR, 380).used == {100: 3, 50: 1, 20: 1, 10: 1}
    assert greedy(PKR_75, 125).used == {100: 1, 20: 1, 5: 1}  # the proposal's example
    assert dynamic(PKR_75, 125).used == {75: 1, 50: 1}


# ---------- cross-check of the exact algorithms ----------

@pytest.mark.parametrize("coins", CROSS_CHECK_SYSTEMS, ids=str)
def test_dp_memo_exhaustive_agree_for_every_amount_up_to_40(coins):
    for amount in range(0, 41):
        d, m, e = dynamic(coins, amount), memoized(coins, amount), exhaustive(coins, amount)
        assert d.count == m.count == e.count, amount
        for r in (d, m, e):
            if r.feasible:
                assert r.total() == amount


@pytest.mark.parametrize("coins", CROSS_CHECK_SYSTEMS, ids=str)
def test_greedy_is_valid_and_never_beats_the_optimum(coins):
    for amount in range(0, 41):
        g, d = greedy(coins, amount), dynamic(coins, amount)
        if g.feasible:
            assert g.total() == amount
            assert d.feasible and g.count >= d.count


# ---------- boundary cases ----------

def test_zero_amount_needs_no_coins():
    for fn in (greedy, dynamic, memoized, exhaustive):
        assert fn([1, 3, 4], 0).count == 0


def test_single_coin_of_one():
    assert dynamic([1], 1000).count == 1000
    assert greedy([1], 1000).count == 1000


def test_twenty_denominations_is_allowed_and_twenty_one_is_not():
    coins = list(range(1, 21))
    assert dynamic(coins, 400).count == 20
    with pytest.raises(ValueError):
        dynamic(list(range(1, 22)), 10)


def test_amount_limit_and_bad_input_are_rejected():
    with pytest.raises(ValueError):
        dynamic([1, 2], 10**6 + 1)
    with pytest.raises(ValueError):
        greedy([0, 1], 5)
    with pytest.raises(ValueError):
        greedy([], 5)
    with pytest.raises(ValueError):
        greedy([1], -1)


def test_largest_allowed_amount():
    assert dynamic(PKR, 10**6).count == 200  # 200 x Rs 5,000
    assert greedy(PKR, 10**6).count == 200


# ---------- adverse cases ----------

def test_greedy_fails_without_a_coin_of_one():
    assert greedy([3, 4], 6).count is None  # takes 4, then 2 is left
    assert dynamic([3, 4], 6).count == 2  # 3 + 3


def test_unreachable_amount_is_reported_by_every_algorithm():
    for fn in (greedy, dynamic, memoized, exhaustive):
        assert fn([4, 6], 7).count is None


def test_memo_survives_recursion_far_past_the_default_limit():
    result, depth = memoized_with_depth([1], 100_000)
    assert result.count == 100_000
    assert depth == 100_000  # 100x the default limit of 1,000
    assert sys.getrecursionlimit() < 100_000  # limit restored afterwards


def test_exhaustive_stops_at_its_time_limit():
    with pytest.raises(ExhaustiveTimeout):
        exhaustive(PKR, 2000, time_limit=0.05)


# ---------- greedy safety (canonical systems) ----------

@pytest.mark.parametrize("coins", [PKR, [1, 5, 10, 25], [1, 2, 4, 8, 16]], ids=str)
def test_canonical_systems_have_no_counterexample(coins):
    report = find_counterexample(coins)
    assert report.canonical and report.complete


@pytest.mark.parametrize(
    "coins, smallest",
    [(PKR_75, 125), ([1, 3, 4], 6), ([1, 15, 25], 30), ([1, 7, 10], 14)],
    ids=str,
)
def test_non_canonical_systems_report_their_smallest_counterexample(coins, smallest):
    report = find_counterexample(coins)
    assert report.counterexample == smallest
    # and nothing below it is a counterexample
    for a in range(1, smallest):
        assert greedy(coins, a).count == dynamic(coins, a).count


# ---------- sample inputs shipped in tests/inputs ----------

def test_sample_input_files_run_through_the_cli(capsys):
    from run_algorithm import main

    for path in sorted((ROOT / "tests" / "inputs").glob("*.json")):
        if "1e6" in path.name:
            continue  # the large input is a timing demo, covered above
        assert main(["--algorithm", "all", "--input", str(path), "--repeat", "1", "--time-limit", "0.2"]) == 0
        json.loads(path.read_text())  # every sample is valid JSON
    assert "greedy" in capsys.readouterr().out
