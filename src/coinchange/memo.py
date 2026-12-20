"""top down recursion + memo array

basically exhaustive.py but we store each sub amount's answer in memo[0..A]
the first time we solve it.

pseudocode:
    solve(a):
        if a == 0: return 0
        if memo[a] set: return memo[a]
        best = INF
        for c in D (biggest first) where c <= a:
            best = min(best, 1 + solve(a - c))
        memo[a] = best
        return best

time: O(kA), every sub amount 0..A solved once (after that its an O(1)
      lookup) and each one loops over at most k coins
space: O(A) for memo + choice, and the recursion stack can be up to A deep

recursion limit: python stops at 1000 by default but solve(A) -> solve(A-c)
-> ... can go way deeper. so we set the limit to A + 1000 during the call and
put it back after. trying the biggest coin first keeps the chain short
(about A / max(D) if theres a 1 coin). max depth is returned for E5.

correctness: same recurrence as dp.py, the memo just caches values and
doesnt change them, so the answer is the same as exhaustive.
"""

from __future__ import annotations

import sys

from .common import Result, rebuild, validate


def memoized(coins: list[int], amount: int) -> Result:
    """min coins using memoized recursion"""
    result, _ = memoized_with_depth(coins, amount)
    return result


def memoized_with_depth(coins: list[int], amount: int) -> tuple[Result, int]:
    # also returns max recursion depth
    ordered = sorted(validate(coins, amount), reverse=True)
    inf = amount + 1
    unset = -1
    memo = [unset] * (amount + 1)
    choice = [0] * (amount + 1)
    memo[0] = 0
    deepest = 0

    def solve(a: int, depth: int) -> int:
        nonlocal deepest
        if memo[a] != unset:
            return memo[a]
        if depth > deepest:
            deepest = depth
        best, pick = inf, 0
        for c in ordered:
            if c <= a:
                cand = solve(a - c, depth + 1) + 1
                if cand < best:
                    best, pick = cand, c
        memo[a], choice[a] = best, pick
        return best

    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_limit, amount + 1_000))
    try:
        best = solve(amount, 1)
    finally:
        sys.setrecursionlimit(old_limit)

    if best >= inf:
        return Result("memo", amount, None, {}), deepest
    return Result("memo", amount, best, rebuild(choice, amount)), deepest
