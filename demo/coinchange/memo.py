"""Top-down recursion with an array memo (memoized exhaustive search).

This is the exhaustive recursion of exhaustive.py plus one array, memo[0..A],
that stores each sub-amount's answer the first time it is solved.

Pseudocode
    solve(a):
        if a = 0: return 0
        if memo[a] is set: return memo[a]
        best <- INF
        for c in D (largest first) with c <= a:
            best <- min(best, 1 + solve(a - c))
        memo[a] <- best; return best

Complexity (tied to this code)
    Time  O(kA): each of the A + 1 sub-amounts is solved once (later calls hit
          the memo in O(1)), and solving one does at most k loop steps.
    Space O(A): the memo and choice lists, plus the recursion stack, which can
          be up to A frames deep.

Recursion limit (risk from the proposal)
    CPython stops at 1,000 nested calls by default, but the chain
    solve(A) -> solve(A - c) -> ... can be far deeper. We raise the limit to
    A + 1,000 for the duration of the call and restore it afterwards, and we
    try the largest coin first, which keeps the chain short in practice
    (about A / max(D) frames for systems that contain 1). The deepest frame
    reached is returned in `max_depth` so experiments can report it.

Correctness
    Same recurrence and induction as dp.py; the memo only avoids recomputing
    values, it never changes them, so the result equals the exhaustive search.
"""

from __future__ import annotations

import sys

from .common import Result, rebuild, validate


def memoized(coins: list[int], amount: int) -> Result:
    """Exact minimum coins for `amount` by memoized recursion."""
    result, _ = memoized_with_depth(coins, amount)
    return result


def memoized_with_depth(coins: list[int], amount: int) -> tuple[Result, int]:
    """Like memoized(), and also return the deepest recursion level reached."""
    ordered = sorted(validate(coins, amount), reverse=True)  # largest first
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
