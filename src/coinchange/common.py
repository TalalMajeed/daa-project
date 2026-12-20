"""Common stuff used by all the algorithms (Result class + input validation).

Problem (T8): we have k denominations D = {d1..dk}, unlimited of each, and an
amount A. Find the min number of coins that add up to exactly A, or say its
not possible.

All algorithms return a Result so we can compare them directly in tests etc.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

# limits we gave in the proposal
MAX_K = 20
MAX_AMOUNT = 10**6


@dataclass
class Result:
    """Result of running one algorithm on (coins, amount).

    count: no. of coins, None if no combination exists
    used:  {coin: how many}, largest first e.g. {100: 1, 20: 1, 5: 1}.
           using a dict so greedy stays O(k) even if answer has 1000s of coins
    exact: False only for greedy
    """

    algorithm: str
    amount: int
    count: int | None
    used: dict[int, int] = field(default_factory=dict)
    exact: bool = True

    @property
    def feasible(self) -> bool:
        return self.count is not None

    def total(self) -> int:
        # should always equal amount if feasible
        return sum(c * q for c, q in self.used.items())

    def describe(self) -> str:
        # e.g. '3 coins: 100 x1, 20 x1, 5 x1'
        if not self.feasible:
            return "no combination of these coins makes this amount"
        parts = ", ".join(f"{c} x{q}" for c, q in self.used.items())
        return f"{self.count} coins: {parts}" if parts else "0 coins"


def validate(coins: list[int], amount: int, *, enforce_limits: bool = True) -> list[int]:
    """Validate input, return coins sorted with duplicates removed.

    raises ValueError on bad coins / negative amount, and on k > 20 or
    A > 10^6 unless enforce_limits=False
    """
    if not coins:
        raise ValueError("at least one denomination is required")
    if any((not isinstance(c, int)) or c <= 0 for c in coins):
        raise ValueError(f"denominations must be positive integers, got {coins}")
    if not isinstance(amount, int) or amount < 0:
        raise ValueError(f"amount must be a non-negative integer, got {amount}")
    unique = sorted(set(coins))
    if enforce_limits:
        if len(unique) > MAX_K:
            raise ValueError(f"k = {len(unique)} exceeds the limit of {MAX_K}")
        if amount > MAX_AMOUNT:
            raise ValueError(f"A = {amount} exceeds the limit of {MAX_AMOUNT}")
    return unique


def rebuild(choice: list[int], amount: int) -> dict[int, int]:
    """Go back through choice[] from amount to 0 and count coins.

    choice[a] = last coin used to get to a. O(no. of coins in answer)
    """
    used: Counter[int] = Counter()
    a = amount
    while a > 0:
        c = choice[a]
        used[c] += 1
        a -= c
    return dict(sorted(used.items(), reverse=True))
