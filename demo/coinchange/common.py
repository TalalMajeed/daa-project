"""Shared types and input checks for the coin change algorithms.

Problem (Topic T8): given k coin denominations D = {d1, ..., dk} with an
unlimited supply of each, and an amount A, find the fewest coins whose values
sum exactly to A, or report that A cannot be formed.

Every algorithm in this package returns a `Result`, so outputs can be compared
directly in tests, experiments and the case study.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

# Limits from the approved proposal: k <= 20 and A <= 10^6.
MAX_K = 20
MAX_AMOUNT = 10**6


@dataclass
class Result:
    """Outcome of one algorithm on one (coins, amount) instance.

    count  -- number of coins used, or None when no combination was found.
    used   -- how many of each coin, largest coin first, e.g. {100: 1, 20: 1, 5: 1}
              (empty when count is None). A dict keeps greedy's output O(k)
              even when the answer holds thousands of coins.
    exact  -- True for algorithms that always return the true optimum
              (DP, memoized, exhaustive); False for greedy.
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
        """Sum of the coins used; equals `amount` for every feasible result."""
        return sum(c * q for c, q in self.used.items())

    def describe(self) -> str:
        """Human-readable answer, e.g. '3 coins: 100 x1, 20 x1, 5 x1'."""
        if not self.feasible:
            return "no combination of these coins makes this amount"
        parts = ", ".join(f"{c} x{q}" for c, q in self.used.items())
        return f"{self.count} coins: {parts}" if parts else "0 coins"


def validate(coins: list[int], amount: int, *, enforce_limits: bool = True) -> list[int]:
    """Check an instance and return the denominations as a sorted, de-duplicated list.

    Raises ValueError for empty or non-positive denominations, a negative
    amount, or (when enforce_limits is True) k > 20 or A > 10^6.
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
    """Walk a choice table back from `amount` to 0 and count the coins used.

    choice[a] holds the last coin added to reach a in an optimal solution.
    Runs in O(number of coins in the answer), at most A steps.
    """
    used: Counter[int] = Counter()
    a = amount
    while a > 0:
        c = choice[a]
        used[c] += 1
        a -= c
    return dict(sorted(used.items(), reverse=True))
