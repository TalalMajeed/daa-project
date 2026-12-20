"""Fair measurement helpers shared by the CLI, the experiments and the case study.

Rules from the project manual, section 7:
  * time only the algorithm call: inputs are built before the clock starts;
  * use a high-resolution monotonic timer (time.perf_counter_ns);
  * repeat short runs and report the median;
  * interleave the repeats across all measured points (round-robin), so a
    burst of background load on a shared laptop, or the OS moving the
    process between performance and efficiency cores, is spread over every
    point instead of inflating a few of them;
  * measure memory in a separate run, so measuring never distorts the timing.

Memory is the growth of the peak resident set size (RSS) of a fresh child
process during one call. We first tried tracemalloc, but with the memo's
recursion 10^4 to 10^5 frames deep it became over 1,000 times slower (61 s for
one call at A = 30,000), and it does not count the interpreter's frame stack
at all. Peak RSS counts the arrays and the recursion stack together.
"""

from __future__ import annotations

import gc
import multiprocessing as mp
import resource
import statistics
import sys
import time
from typing import Callable

from .common import Result

Algorithm = Callable[[list[int], int], Result]


def median_time_ms(fn: Algorithm, coins: list[int], amount: int, repeats: int = 10) -> tuple[float, Result]:
    """Run fn(coins, amount) `repeats` times; return (median milliseconds, last result)."""
    samples: list[int] = []
    result: Result | None = None
    gc_was_on = gc.isenabled()
    gc.disable()  # a collection in the middle of one run is noise, not algorithm cost
    try:
        for _ in range(repeats):
            start = time.perf_counter_ns()
            result = fn(coins, amount)
            samples.append(time.perf_counter_ns() - start)
            gc.collect()  # collect between runs, outside the timed region
    finally:
        if gc_was_on:
            gc.enable()
    assert result is not None
    return statistics.median(samples) / 1e6, result


def interleaved_medians(tasks: list[tuple[Algorithm, list[int], int]], repeats: int = 10) -> list[tuple[float, Result]]:
    """Time every (fn, coins, amount) task `repeats` times in round-robin order.

    Round r runs task 0, 1, ..., n-1 once each; the result for each task is the
    median over its `repeats` runs (in ms) and the result of its last run.
    """
    samples: list[list[int]] = [[] for _ in tasks]
    last: list[Result | None] = [None] * len(tasks)
    gc_was_on = gc.isenabled()
    gc.disable()
    try:
        for _ in range(repeats):
            for i, (fn, coins, amount) in enumerate(tasks):
                start = time.perf_counter_ns()
                last[i] = fn(coins, amount)
                samples[i].append(time.perf_counter_ns() - start)
                gc.collect()
    finally:
        if gc_was_on:
            gc.enable()
    return [(statistics.median(s) / 1e6, r) for s, r in zip(samples, last)]  # type: ignore[misc]


def _max_rss_kib() -> float:
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss / 1024 if sys.platform == "darwin" else float(rss)  # macOS reports bytes, Linux KiB


def _child(fn: Algorithm, coins: list[int], amount: int, out) -> None:
    gc.collect()
    before = _max_rss_kib()
    fn(coins, amount)
    out.send(_max_rss_kib() - before)
    out.close()


def peak_memory_kib(fn: Algorithm, coins: list[int], amount: int) -> float:
    """Extra peak RSS, in KiB, used by one fn(coins, amount) call in a fresh process.

    The child process starts with the interpreter and inputs already loaded, so
    the difference is the algorithm's own arrays and recursion stack. Values
    under about 100 KiB are below the page-level resolution and read as ~0.
    """
    ctx = mp.get_context("spawn")
    recv, send = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(fn, coins, amount, send))
    proc.start()
    send.close()
    value = recv.recv()
    proc.join()
    return max(value, 0.0)
