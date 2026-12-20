"""Exhaustive search: enumerate every combination of coins, with no memo.

The recursion builds each combination (multiset) of coins exactly once by
choosing coins in non-increasing order: after using coin d_j, only coins
d_j, d_(j+1), ... (equal or smaller) may follow. Every combination whose sum
is exactly A is compared, and the one with the fewest coins is kept.

Pseudocode (D sorted in decreasing order, path = coins chosen so far)
    search(a, i):
        if a = 0: if |path| < |best|: best <- path; return
        for j <- i to k - 1 with D[j] <= a:
            push D[j]; search(a - D[j], j); pop

Complexity (tied to this code)
    Time  exponential in k. The call tree has one node for every combination
          of coins whose total is at most A. With coin values d_1..d_k that
          is about A^k / (k! * d_1 * ... * d_k) nodes, so each extra
          denomination multiplies the work by roughly A / (k * d). For a
          fixed k it is a polynomial of degree k in A, which is exponential
          in the size of the input (A takes only log A bits to write down).
    Space O(A / min(D)): the recursion stack and the current path.

Why not the plain recursion f(a) = 1 + min f(a - c)? That tries every
*ordering* of the same coins (3 + 4 and 4 + 3 separately), about 1.7^A calls
for D = {1, 2, 5}, which is past a billion calls already at A = 40. Fixing the
order removes the duplicates without storing anything, so this is still a
memory-free exhaustive search; memo.py is the version that stores answers.

Time limit (risk from the proposal)
    Every call counts towards a budget and the clock is checked every 4,096
    calls; past `time_limit` seconds the search stops with ExhaustiveTimeout
    instead of hanging the experiment.

Correctness
    Every multiset of coins that sums to A is generated (any multiset can be
    listed in non-increasing order, and that order is one root-to-leaf path),
    and the smallest is kept, so the answer is optimal by definition. It is
    the reference that DP and memo are cross-checked against in the tests.
"""

from __future__ import annotations

import sys
import time

from .common import Result, validate


class ExhaustiveTimeout(RuntimeError):
    """Raised when the exhaustive search runs past its time limit."""


def exhaustive(coins: list[int], amount: int, time_limit: float = 5.0) -> Result:
    """Exact minimum coins by trying every combination; raises ExhaustiveTimeout past time_limit."""
    result, _ = exhaustive_with_calls(coins, amount, time_limit)
    return result


def exhaustive_with_calls(coins: list[int], amount: int, time_limit: float = 5.0) -> tuple[Result, int]:
    """Like exhaustive(), and also return the number of combinations visited (calls)."""
    ordered = sorted(validate(coins, amount), reverse=True)
    k = len(ordered)
    deadline = time.perf_counter() + time_limit
    calls = 0
    path: list[int] = []
    best: list[int] | None = None

    def search(a: int, i: int) -> None:
        nonlocal calls, best
        calls += 1
        if calls & 4095 == 0 and time.perf_counter() > deadline:
            raise ExhaustiveTimeout(f"exhaustive search passed {time_limit} s at A = {amount}")
        if a == 0:
            if best is None or len(path) < len(best):
                best = path.copy()
            return
        for j in range(i, k):
            c = ordered[j]
            if c <= a:
                path.append(c)
                search(a - c, j)
                path.pop()

    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_limit, amount + 1_000))
    try:
        search(amount, 0)
    finally:
        sys.setrecursionlimit(old_limit)

    if best is None:
        return Result("exhaustive", amount, None, {}), calls
    used: dict[int, int] = {}
    for c in best:
        used[c] = used.get(c, 0) + 1
    return Result("exhaustive", amount, len(best), used), calls
