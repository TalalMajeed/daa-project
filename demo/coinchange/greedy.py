"""Greedy coin change: repeatedly take the largest coin that still fits.

Pseudocode
    sort D in decreasing order                       # O(k log k)
    remaining <- A
    for each coin c in D:                            # k iterations
        q <- floor(remaining / c)                    # take c as many times as it fits
        if q > 0: record (c, q); remaining <- remaining - q * c
    if remaining = 0: return the recorded coins
    else: report failure (greedy found no exact combination)

Complexity (tied to this code)
    Time  O(k log k): one sort, then one pass with a single integer division
          per denomination. Taking c "q times" is one division, not q steps,
          so the run time does not grow with A.
    Space O(k): the sorted copy of D and the {coin: count} answer.

Correctness
    Greedy always returns a valid combination when it succeeds (every step
    subtracts coins that fit), but it is optimal only for *canonical* coin
    systems such as the standard PKR set. For non-canonical systems it can
    use more coins than needed (PKR + Rs 75: 125 -> 100 + 20 + 5, three notes,
    while 75 + 50 uses two) or fail outright when no coin 1 exists
    ({4, 3} with A = 6: takes 4, then 2 is left). See canonical.py.
"""

from __future__ import annotations

from .common import Result, validate


def greedy(coins: list[int], amount: int) -> Result:
    """Largest-coin-first change for `amount`. Not always optimal; see module docstring."""
    ordered = sorted(validate(coins, amount), reverse=True)  # O(k log k)
    remaining = amount
    used: dict[int, int] = {}
    for c in ordered:  # O(k) loop, one division per coin
        q, remaining = divmod(remaining, c)
        if q:
            used[c] = q
    if remaining:
        return Result("greedy", amount, None, {}, exact=False)
    return Result("greedy", amount, sum(used.values()), used, exact=False)
