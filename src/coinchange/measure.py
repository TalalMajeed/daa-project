"""Timing and memory helpers (used by cli, experiments and case study).

Following section 7 of the manual:
- only the algorithm call is timed, inputs are made before
- time.perf_counter_ns
- repeat and take median
- repeats are interleaved round robin over all points, so if the laptop gets
  busy (or the OS moves us to efficiency cores) it hits every point a bit
  instead of messing up a few
- memory measured in a separate run so it doesnt affect timing

Memory = how much peak RSS grows in a fresh child process during one call.
Tried tracemalloc first but with memo's deep recursion (10^4 to 10^5 frames)
it was >1000x slower (61 s for one call at A = 30000) and it doesnt even count
the frame stack. Peak RSS gets both arrays and stack.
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
    """returns (median ms, last result)"""
    samples: list[int] = []
    result: Result | None = None
    gc_was_on = gc.isenabled()
    gc.disable()  # dont want gc running mid timing
    try:
        for _ in range(repeats):
            start = time.perf_counter_ns()
            result = fn(coins, amount)
            samples.append(time.perf_counter_ns() - start)
            gc.collect()
    finally:
        if gc_was_on:
            gc.enable()
    assert result is not None
    return statistics.median(samples) / 1e6, result


def interleaved_medians(tasks: list[tuple[Algorithm, list[int], int]], repeats: int = 10) -> list[tuple[float, Result]]:
    """Times all tasks round robin (each round runs every task once).
    returns (median ms, last result) per task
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
    return rss / 1024 if sys.platform == "darwin" else float(rss)  # mac gives bytes, linux gives KiB


def _child(fn: Algorithm, coins: list[int], amount: int, out) -> None:
    gc.collect()
    before = _max_rss_kib()
    fn(coins, amount)
    out.send(_max_rss_kib() - before)
    out.close()


def peak_memory_kib(fn: Algorithm, coins: list[int], amount: int) -> float:
    """Extra peak RSS (KiB) for one call, run in a new process.

    child already has inputs loaded so the difference is just the algorithm.
    anything under ~100 KiB is basically 0 (page size resolution)
    """
    ctx = mp.get_context("spawn")
    recv, send = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(fn, coins, amount, send))
    proc.start()
    send.close()
    value = recv.recv()
    proc.join()
    return max(value, 0.0)
