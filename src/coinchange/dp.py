"""Bottom up DP for min coin change.

Recurrence:
    dp[0] = 0
    dp[a] = 1 + min(dp[a - c]) over all coins c <= a,  a = 1..A
    dp[a] = INF if nothing works

Pseudocode:
    sort D ascending
    dp[0..A] = INF, dp[0] = 0, choice[0..A] = 0
    for a = 1 to A:
        for c in D while c <= a:
            if dp[a-c] + 1 < dp[a]:
                dp[a] = dp[a-c] + 1, choice[a] = c
    if dp[A] == INF -> infeasible
    else backtrack choice[] from A to get the coins

Time: O(kA). outer loop runs A times, inner at most k times, each step O(1).
      sorting is O(k log k) and rebuild is O(A) at worst, both smaller than kA.
Space: O(A) for dp and choice (2 lists of A+1 ints). peak memory measured
       in experiments.py (E5)

Correctness (induction on a):
    claim: after iteration a, dp[a] = min coins to make a.
    base case: dp[0] = 0 (no coins)
    step: an optimal answer for a has some last coin c, the rest makes a - c
    and needs >= dp[a-c] coins by the hypothesis. so optimum = 1 + dp[a-c] for
    some c, and since we try every c we get the min. if no c works dp[a] stays
    INF, which is correct since a can't be formed.
"""

from __future__ import annotations

from .common import Result, rebuild, validate


def dp_table(coins: list[int], amount: int) -> tuple[list[int], list[int], int]:
    """returns (dp, choice, INF). separate function so E4 can reuse the whole table"""
    ordered = validate(coins, amount, enforce_limits=False)  # ascending
    inf = amount + 1  # answer can never be bigger than amount
    dp = [inf] * (amount + 1)
    choice = [0] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):
        best, pick = inf, 0
        for c in ordered:
            if c > a:
                break  # sorted so rest are bigger too
            cand = dp[a - c] + 1
            if cand < best:
                best, pick = cand, c
        dp[a], choice[a] = best, pick
    return dp, choice, inf


def dynamic(coins: list[int], amount: int) -> Result:
    """min coins using bottom up dp"""
    validate(coins, amount)
    dp, choice, inf = dp_table(coins, amount)
    if dp[amount] >= inf:
        return Result("dp", amount, None, {})
    return Result("dp", amount, dp[amount], rebuild(choice, amount))
