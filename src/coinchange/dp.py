"""Bottom-up dynamic programming for minimum coin change.

Recurrence
    dp[0] = 0
    dp[a] = 1 + min{ dp[a - c] : c in D, c <= a }     for a = 1 .. A
    dp[a] = INF when no coin leads to a formable smaller amount

Pseudocode
    D <- sorted(D)                                    # ascending, O(k log k)
    dp[0..A] <- INF; dp[0] <- 0; choice[0..A] <- 0
    for a <- 1 to A:                                  # A iterations
        for c in D while c <= a:                      # at most k iterations
            if dp[a - c] + 1 < dp[a]:
                dp[a] <- dp[a - c] + 1; choice[a] <- c
    if dp[A] = INF: report infeasible
    else: walk choice[] back from A to list the coins

Complexity (tied to this code)
    Time  O(kA): the nested loop above does at most k constant-time updates for
          each of the A amounts. Sorting adds O(k log k) and rebuilding the
          answer adds O(dp[A]) <= O(A), both dominated by kA.
    Space O(A): two Python lists of A + 1 integers (dp and choice). Peak
          memory is measured in experiments.py (E5).

Correctness (induction on a)
    Claim: after iteration a, dp[a] is the fewest coins summing to a.
    Base: dp[0] = 0, the empty combination.
    Step: any optimal combination for a > 0 has some last coin c <= a, and the
    rest is a combination for a - c, which by the induction hypothesis needs
    at least dp[a - c] coins. So the optimum is 1 + dp[a - c] for some c, and
    the inner loop tries every c, so it finds the minimum. If no c gives a
    finite value, a is not formable and dp[a] stays INF.
"""

from __future__ import annotations

from .common import Result, rebuild, validate


def dp_table(coins: list[int], amount: int) -> tuple[list[int], list[int], int]:
    """Fill dp[0..amount] and choice[0..amount]; return (dp, choice, INF).

    dp[a] == INF marks an amount that cannot be formed. Exposed separately so
    the optimality-gap study can read every amount 1..A from one O(kA) pass.
    """
    ordered = validate(coins, amount, enforce_limits=False)  # ascending
    inf = amount + 1  # more coins than any real answer can use
    dp = [inf] * (amount + 1)
    choice = [0] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):  # A iterations
        best, pick = inf, 0
        for c in ordered:  # <= k iterations
            if c > a:
                break  # coins are ascending, so no later coin fits either
            cand = dp[a - c] + 1
            if cand < best:
                best, pick = cand, c
        dp[a], choice[a] = best, pick
    return dp, choice, inf


def dynamic(coins: list[int], amount: int) -> Result:
    """Exact minimum number of coins for `amount` by bottom-up DP."""
    validate(coins, amount)
    dp, choice, inf = dp_table(coins, amount)
    if dp[amount] >= inf:
        return Result("dp", amount, None, {})
    return Result("dp", amount, dp[amount], rebuild(choice, amount))
