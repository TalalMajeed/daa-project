"""Check if greedy is safe for a coin system (canonical or not).

canonical = greedy gives the optimal answer for every amount.
Kozen & Zaks (1994): if the system has a 1 and isn't canonical, the smallest
counterexample x is in d3 + 1 < x < dk + d(k-1). so we only have to check
amounts below dk + d(k-1), and then its an actual proof not just a sample.

steps:
  1. build the dp table once up to the bound, O(k * (dk + d(k-1)))
  2. run greedy on every amount in that range, O(k) each
  3. return first amount where greedy uses more coins than dp (or fails)

if there's no 1 coin the theorem doesn't hold, so we just scan up to a limit
and mark the result as not complete.
"""

from __future__ import annotations

from dataclasses import dataclass

from .common import validate
from .dp import dp_table
from .greedy import greedy


@dataclass
class CanonicalReport:
    coins: list[int]
    checked_up_to: int  # checked 1..checked_up_to
    complete: bool  # true if KZ bound applies (so its a proof)
    counterexample: int | None  # first amount greedy gets wrong
    greedy_count: int | None
    optimal_count: int | None

    @property
    def canonical(self) -> bool:
        return self.counterexample is None


def find_counterexample(coins: list[int], limit: int | None = None) -> CanonicalReport:
    """returns smallest amount where greedy loses to dp (None if canonical)"""
    ordered = validate(coins, 0)
    has_one = ordered[0] == 1
    if has_one and len(ordered) >= 2:
        bound = ordered[-1] + ordered[-2] - 1  # KZ bound
        complete = True
    elif has_one:
        bound, complete = 1, True  # just {1}, nothing to check
    else:
        bound, complete = limit or 2 * ordered[-1] * len(ordered), False
    if limit is not None and limit < bound:
        bound, complete = limit, False
    dp, _, inf = dp_table(ordered, bound)
    for a in range(1, bound + 1):
        g = greedy(ordered, a).count
        opt = None if dp[a] >= inf else dp[a]
        if g != opt:
            return CanonicalReport(ordered, a, complete, a, g, opt)
    return CanonicalReport(ordered, bound, complete, None, None, None)
