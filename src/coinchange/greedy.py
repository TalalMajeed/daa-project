"""Greedy: keep taking the biggest coin that fits.

Pseudocode:
    sort D descending
    remaining = A
    for each c in D:
        q = remaining // c
        if q > 0: record (c, q), remaining -= q*c
    if remaining == 0 return coins, else fail

Time: O(k log k) for the sort + one pass over k coins. we use division so
      taking a coin q times is one step, i.e. doesn't depend on A.
Space: O(k)

Note: greedy is only optimal for canonical systems (like normal PKR).
e.g. PKR + Rs 75 note, A = 125: greedy gives 100+20+5 (3) but 75+50 is 2.
and with no 1 coin it can just fail: {4, 3}, A = 6 -> takes 4, 2 left over.
see canonical.py
"""

from __future__ import annotations

from .common import Result, validate


def greedy(coins: list[int], amount: int) -> Result:
    """largest coin first, not always optimal"""
    ordered = sorted(validate(coins, amount), reverse=True)
    remaining = amount
    used: dict[int, int] = {}
    for c in ordered:
        q, remaining = divmod(remaining, c)
        if q:
            used[c] = q
    if remaining:
        return Result("greedy", amount, None, {}, exact=False)
    return Result("greedy", amount, sum(used.values()), used, exact=False)
