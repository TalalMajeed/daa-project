"""Runs the project's own algorithms (src/coinchange) in a separate Python process.

A separate process keeps the web page's work out of the timings, and lets us
stop a run that takes too long. Requests and answers are lines of JSON.
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from coinchange import ALGORITHMS, ExhaustiveTimeout, exhaustive, find_counterexample, validate  # noqa: E402
from coinchange.measure import median_time_ms  # noqa: E402

MAX_WEB_AMOUNT, MAX_WEB_COIN = 100_000, 10_000  # keep one visitor from tying up the server


def check(coins: list[int], amount: int) -> list[int]:
    """validate() plus the smaller limits of the web demo."""
    coins = validate(coins, amount)
    if amount > MAX_WEB_AMOUNT or coins[-1] > MAX_WEB_COIN:
        raise ValueError("too large for the web demo")
    return coins


def time_all(coins: list[int], amount: int, names: list[str], repeats: int, limit: float) -> dict:
    """Median ms and answer of each named algorithm; None when exhaustive search ran out of time."""
    out = {}
    for name in names:
        fn = partial(exhaustive, time_limit=limit) if name == "exhaustive" else ALGORITHMS[name]
        try:
            ms, r = median_time_ms(fn, coins, amount, 1 if name == "exhaustive" else repeats)
            out[name] = {"ms": ms, "count": r.count, "used": list(r.used.items())}
        except ExhaustiveTimeout:
            out[name] = None
    return out


def canonical(coins: list[int]) -> dict:
    r = find_counterexample(coins)
    return {"canonical": r.canonical, "complete": r.complete, "upto": r.checked_up_to,
            "at": r.counterexample, "greedy": r.greedy_count, "best": r.optimal_count}


class Engine:
    """One worker process; calls wait their turn."""

    def __init__(self) -> None:
        self.lock, self.proc = threading.Lock(), None

    def call(self, name: str, *args, timeout: float = 30):
        with self.lock:
            if self.proc is None or self.proc.poll() is not None:
                self.proc = subprocess.Popen([sys.executable, __file__], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            killer = threading.Timer(timeout, self.proc.kill)
            killer.start()
            try:
                self.proc.stdin.write(json.dumps([name, args]) + "\n")
                self.proc.stdin.flush()
                reply = self.proc.stdout.readline()
            except OSError:
                reply = ""
            finally:
                killer.cancel()
        if not reply:
            raise TimeoutError("the run took too long")
        return json.loads(reply)


if __name__ == "__main__":
    for request in sys.stdin:
        fn, arguments = json.loads(request)
        print(json.dumps({"time_all": time_all, "canonical": canonical}[fn](*arguments)), flush=True)
