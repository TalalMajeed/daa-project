"""Is a coin system safe for greedy? Find the smallest counterexample.

A coin system is *canonical* when greedy gives the optimum for every amount.
Kozen and Zaks (1994) proved that if a system containing 1 is not canonical,
its smallest counterexample x satisfies d3 + 1 < x < d_k + d_(k-1), where
d_k and d_(k-1) are the two largest coins. So checking every amount below
d_k + d_(k-1) is a complete test, not a sample.

Method
    1. Fill the DP table once up to the bound: O(k * (d_k + d_(k-1))).
    2. Run greedy on each amount in that range: O(k) each.
    3. Report the first amount where greedy uses more coins than DP (or fails).

For systems without a coin of 1 the theorem does not apply; we scan up to a
caller-given limit and say that the answer covers only that range.
"""

from __future__ import annotations

from dataclasses import dataclass

from .common import validate
from .dp import dp_table
from .greedy import greedy


@dataclass
class CanonicalReport:
    coins: list[int]
    checked_up_to: int  # every amount 1 .. checked_up_to was compared
    complete: bool  # True when the Kozen-Zaks bound makes the check a proof
    counterexample: int | None  # smallest amount where greedy is not optimal
    greedy_count: int | None
    optimal_count: int | None

    @property
    def canonical(self) -> bool:
        return self.counterexample is None


def find_counterexample(coins: list[int], limit: int | None = None) -> CanonicalReport:
    """Smallest amount where greedy is worse than optimal, or None if canonical."""
    ordered = validate(coins, 0)
    has_one = ordered[0] == 1
    if has_one and len(ordered) >= 2:
        bound = ordered[-1] + ordered[-2] - 1  # Kozen-Zaks: check 1 .. bound
        complete = True
    elif has_one:
        bound, complete = 1, True  # D = {1} is trivially canonical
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
