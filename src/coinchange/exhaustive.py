"""exhaustive search, tries every combination (no memo)

to avoid counting the same combination twice we pick coins in non increasing
order, i.e. after using coin d_j only d_j or smaller coins can come next.
every combination that sums to A gets checked and we keep the smallest one.

pseudocode (D sorted decreasing, path = coins picked so far):
    search(a, i):
        if a == 0:
            if len(path) < len(best): best = path
            return
        for j = i to k-1 where D[j] <= a:
            push D[j]
            search(a - D[j], j)
            pop

time: exponential in k. one node in the call tree per combination with
      total <= A, which is roughly A^k / (k! * d1 * ... * dk). so adding a
      coin multiplies work by about A / (k*d). for fixed k its polynomial in
      A but A only takes log A bits so its still exponential in input size.
space: O(A / min(D)) for the stack + current path

why not just f(a) = 1 + min f(a - c)? because that tries every ordering
(3+4 and 4+3 both), ~1.7^A calls for {1,2,5}, over a billion at A = 40.
fixing the order removes duplicates without storing anything. memo.py is
the version that does store stuff.

time limit: we count calls and check the clock every 4096 calls, if it goes
past time_limit we raise ExhaustiveTimeout so experiments dont hang.

correctness: every multiset that sums to A can be written in non increasing
order which is exactly one path in the tree, and we keep the smallest, so its
optimal. tests use it as the reference for dp and memo.
"""

from __future__ import annotations

import sys
import time

from .common import Result, validate


class ExhaustiveTimeout(RuntimeError):
    pass


def exhaustive(coins: list[int], amount: int, time_limit: float = 5.0) -> Result:
    # raises ExhaustiveTimeout if it takes too long
    result, _ = exhaustive_with_calls(coins, amount, time_limit)
    return result


def exhaustive_with_calls(coins: list[int], amount: int, time_limit: float = 5.0) -> tuple[Result, int]:
    # same thing but also returns no. of calls (for E3)
    ordered = sorted(validate(coins, amount), reverse=True)
    k = len(ordered)
    deadline = time.perf_counter() + time_limit
    calls = 0
    path: list[int] = []
    best: list[int] | None = None

    def search(a: int, i: int) -> None:
        nonlocal calls, best
        calls += 1
        if calls & 4095 == 0 and time.perf_counter() > deadline:
            raise ExhaustiveTimeout(f"exhaustive search passed {time_limit} s at A = {amount}")
        if a == 0:
            if best is None or len(path) < len(best):
                best = path.copy()
            return
        for j in range(i, k):
            c = ordered[j]
            if c <= a:
                path.append(c)
                search(a - c, j)
                path.pop()

    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_limit, amount + 1_000))
    try:
        search(amount, 0)
    finally:
        sys.setrecursionlimit(old_limit)

    if best is None:
        return Result("exhaustive", amount, None, {}), calls
    used: dict[int, int] = {}
    for c in best:
        used[c] = used.get(c, 0) + 1
    return Result("exhaustive", amount, len(best), used), calls
