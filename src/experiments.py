"""Controlled experiments E1 to E5. Writes raw results to data/*.csv.

    python src/experiments.py            # run all five (about 5 minutes on an M4)
    python src/experiments.py e1 e4      # run only some

Every setting (coin systems, sizes, repetitions, seed, time limits) is read
from config/experiment_config.json, so a run can be reproduced exactly.

E1  run time against amount A (10^2 .. 10^6), canonical and non-canonical PKR
E2  run time against number of denominations k (3 .. 20) at A = 10^5
E3  growth of exhaustive search with A and k, against memo and DP
E4  greedy optimality gap on named systems for A = 1 .. 5,000, and how often
    a random coin system is safe for greedy
E5  peak memory and recursion depth, including the adverse system D = {1}

Timing rules (manual section 7): inputs are built before the clock starts,
time.perf_counter_ns is used, each point is the median of 10 runs, and memory
is measured in a separate run (peak RSS of a child process, see measure.py).
"""

from __future__ import annotations

import csv
import json
import os
import platform
import random
import sys
import time
from functools import partial
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coinchange import ALGORITHMS, ExhaustiveTimeout, dp_table, exhaustive, find_counterexample, greedy  # noqa: E402
from coinchange.exhaustive import exhaustive_with_calls  # noqa: E402
from coinchange.measure import interleaved_medians, median_time_ms, peak_memory_kib  # noqa: E402
from coinchange.memo import memoized_with_depth  # noqa: E402

CONFIG = json.loads((ROOT / "config" / "experiment_config.json").read_text())
DATA = ROOT / "data"
SYSTEMS: dict[str, list[int]] = CONFIG["systems"]
REPEATS: int = CONFIG["repeats"]


def write_csv(name: str, rows: list[dict]) -> None:
    DATA.mkdir(exist_ok=True)
    path = DATA / name
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"  wrote {path.relative_to(ROOT)} ({len(rows)} rows)")


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- E1
def e1_runtime_vs_amount() -> None:
    cfg = CONFIG["e1_runtime_vs_amount"]
    rows = []
    # Polynomial algorithms: every (system, algorithm, A) point timed in round-robin rounds.
    keys, tasks = [], []
    for sys_name in cfg["systems"]:
        for algo in cfg["algorithms"]:
            if algo == "exhaustive":
                continue
            for amount in cfg["amounts"]:
                keys.append((sys_name, algo, amount))
                tasks.append((ALGORITHMS[algo], SYSTEMS[sys_name], amount))
    for (sys_name, algo, amount), (ms, res) in zip(keys, interleaved_medians(tasks, REPEATS)):
        rows.append(dict(system=sys_name, k=len(SYSTEMS[sys_name]), algorithm=algo, amount=amount,
                         median_ms=f"{ms:.6f}", coins_used=res.count, status="ok"))
        log(f"  E1 {sys_name:<15} {algo:<10} A={amount:>8}  {ms:10.3f} ms  coins={res.count}")
    # Exhaustive: grow A until one run passes the time limit.
    if "exhaustive" in cfg["algorithms"]:
        fn = partial(exhaustive, time_limit=cfg["exhaustive_time_limit_s"])
        for sys_name in cfg["systems"]:
            coins = SYSTEMS[sys_name]
            for amount in cfg["amounts"]:
                try:
                    ms, res = median_time_ms(fn, coins, amount, REPEATS)
                except ExhaustiveTimeout:
                    rows.append(dict(system=sys_name, k=len(coins), algorithm="exhaustive", amount=amount,
                                     median_ms="", coins_used="", status="timed out"))
                    log(f"  E1 {sys_name:<15} exhaustive A={amount:>8}  timed out, stopping this line")
                    break
                rows.append(dict(system=sys_name, k=len(coins), algorithm="exhaustive", amount=amount,
                                 median_ms=f"{ms:.6f}", coins_used=res.count, status="ok"))
                log(f"  E1 {sys_name:<15} exhaustive A={amount:>8}  {ms:10.3f} ms  coins={res.count}")
    write_csv("e1_runtime_vs_amount.csv", rows)


# ---------------------------------------------------------------- E2
def random_system(rng: random.Random, k: int, max_coin: int) -> list[int]:
    """A coin system with a coin of 1 (so every amount is formable) plus k - 1 distinct values."""
    return sorted([1, *rng.sample(range(2, max_coin + 1), k - 1)])


def e2_runtime_vs_k() -> None:
    cfg = CONFIG["e2_runtime_vs_k"]
    rng = random.Random(CONFIG["seed"])
    amount = cfg["amount"]
    keys, tasks = [], []
    for k in cfg["ks"]:
        coins = random_system(rng, k, cfg["max_coin"])
        for algo in cfg["algorithms"]:
            keys.append((k, coins, algo))
            tasks.append((ALGORITHMS[algo], coins, amount))
    rows = []
    for (k, coins, algo), (ms, res) in zip(keys, interleaved_medians(tasks, REPEATS)):
        rows.append(dict(k=k, coins=" ".join(map(str, coins)), algorithm=algo, amount=amount,
                         median_ms=f"{ms:.6f}", coins_used=res.count))
        log(f"  E2 k={k:>2} {algo:<7} {ms:10.3f} ms  coins={res.count}")
    write_csv("e2_runtime_vs_k.csv", rows)


# ---------------------------------------------------------------- E3
def e3_exhaustive_growth() -> None:
    cfg = CONFIG["e3_exhaustive_growth"]
    base = SYSTEMS[cfg["prefixes_of"]]
    rows = []
    for k in cfg["ks"]:
        coins = base[:k]
        for amount in cfg["amounts"]:
            # one probe run decides whether 10 repeats are affordable
            start = time.perf_counter()
            try:
                res, calls = exhaustive_with_calls(coins, amount, time_limit=cfg["time_limit_s"])
            except ExhaustiveTimeout:
                rows.append(dict(k=k, coins=" ".join(map(str, coins)), amount=amount, algorithm="exhaustive",
                                 median_ms="", calls="", coins_used="", status="timed out"))
                log(f"  E3 k={k} A={amount:>5} exhaustive timed out")
                break
            probe = time.perf_counter() - start
            reps = REPEATS if probe < 0.5 else 3
            ms, _ = median_time_ms(partial(exhaustive, time_limit=cfg["time_limit_s"]), coins, amount, reps)
            rows.append(dict(k=k, coins=" ".join(map(str, coins)), amount=amount, algorithm="exhaustive",
                             median_ms=f"{ms:.6f}", calls=calls, coins_used=res.count, status=f"ok ({reps} runs)"))
            for algo in ("memo", "dp"):
                ms2, r2 = median_time_ms(ALGORITHMS[algo], coins, amount, REPEATS)
                assert r2.count == res.count, "exact algorithms disagree"
                rows.append(dict(k=k, coins=" ".join(map(str, coins)), amount=amount, algorithm=algo,
                                 median_ms=f"{ms2:.6f}", calls="", coins_used=r2.count, status="ok"))
            log(f"  E3 k={k} A={amount:>5} exhaustive {ms:10.3f} ms  calls={calls}")
            if probe > cfg["stop_after_run_s"]:
                break
    write_csv("e3_exhaustive_growth.csv", rows)


# ---------------------------------------------------------------- E4
def gap_profile(coins: list[int], max_amount: int) -> tuple[np.ndarray, np.ndarray]:
    """Greedy and optimal coin counts for every A in 1..max_amount (NaN = not formable)."""
    dp, _, inf = dp_table(coins, max_amount)  # one O(kA) pass gives every optimum
    opt = np.array([np.nan if v >= inf else v for v in dp[1:]], dtype=float)
    grd = np.array([np.nan if (c := greedy(coins, a).count) is None else c for a in range(1, max_amount + 1)], dtype=float)
    return grd, opt


def e4_greedy_gap() -> None:
    cfg = CONFIG["e4_greedy_gap"]
    n = cfg["max_amount"]
    summary, per_amount = [], []
    for name in cfg["systems"]:
        coins = SYSTEMS[name]
        grd, opt = gap_profile(coins, n)
        formable = ~np.isnan(opt)
        greedy_failed = formable & np.isnan(grd)
        both = formable & ~np.isnan(grd)
        gap = grd[both] - opt[both]
        report = find_counterexample(coins, limit=n)
        summary.append(dict(
            system=name, coins=" ".join(map(str, coins)), k=len(coins),
            amounts_formable=int(formable.sum()),
            greedy_suboptimal=int((gap > 0).sum()),
            greedy_no_answer=int(greedy_failed.sum()),
            pct_not_optimal=f"{100 * ((gap > 0).sum() + greedy_failed.sum()) / formable.sum():.2f}",
            max_extra_coins=int(gap.max()) if gap.size else 0,
            mean_extra_coins=f"{gap.mean():.4f}" if gap.size else "0",
            smallest_counterexample=report.counterexample or "",
            proof_complete=report.complete,
        ))
        for a in range(1, n + 1):
            g, o = grd[a - 1], opt[a - 1]
            per_amount.append(dict(system=name, amount=a,
                                   greedy="" if np.isnan(g) else int(g), optimal="" if np.isnan(o) else int(o)))
        log(f"  E4 {name:<22} suboptimal={summary[-1]['greedy_suboptimal']:>5} "
            f"no-answer={summary[-1]['greedy_no_answer']:>5} first={report.counterexample}")
    write_csv("e4_greedy_gap_summary.csv", summary)
    write_csv("e4_greedy_gap_per_amount.csv", per_amount)

    # How often is a random system (with a coin of 1) safe for greedy?
    rng = random.Random(CONFIG["seed"])
    rand_rows = []
    for k in cfg["random_ks"]:
        canonical = 0
        for _ in range(cfg["random_systems_per_k"]):
            coins = random_system(rng, k, cfg["random_max_coin"])
            canonical += find_counterexample(coins).canonical  # complete check (Kozen-Zaks bound)
        rand_rows.append(dict(k=k, systems=cfg["random_systems_per_k"], canonical=canonical,
                              pct_canonical=f"{100 * canonical / cfg['random_systems_per_k']:.1f}"))
        log(f"  E4 random k={k:>2}: {canonical}/{cfg['random_systems_per_k']} canonical")
    write_csv("e4_random_systems_canonical.csv", rand_rows)


# ---------------------------------------------------------------- E5
def e5_memory() -> None:
    cfg = CONFIG["e5_memory"]
    systems = {name: SYSTEMS[name] for name in cfg["systems"]}
    systems["{1} (adverse)"] = cfg["adverse_system"]
    rows = []
    for name, coins in systems.items():
        for amount in cfg["amounts"]:
            _, depth = memoized_with_depth(coins, amount)
            for algo in cfg["algorithms"]:
                kib = peak_memory_kib(ALGORITHMS[algo], coins, amount)
                rows.append(dict(system=name, algorithm=algo, amount=amount, peak_kib=f"{kib:.1f}",
                                 memo_max_depth=depth if algo == "memo" else ""))
            log(f"  E5 {name:<15} A={amount:>8}  memo depth={depth}")
    write_csv("e5_memory.csv", rows)


def environment() -> None:
    import matplotlib

    info = dict(
        machine=platform.machine(), processor=platform.processor() or "arm",
        cpu="Apple M4 (10 cores), 16 GB RAM", os=platform.platform(),
        python=platform.python_version(), numpy=np.__version__, matplotlib=matplotlib.__version__,
        seed=CONFIG["seed"], repeats=REPEATS, timer="time.perf_counter_ns, median of repeats",
        memory="peak RSS growth in a fresh child process, separate run",
        load_average_at_start=[round(x, 2) for x in os.getloadavg()],
        note="shared laptop with other applications open; repeats are interleaved round-robin",
        date=time.strftime("%Y-%m-%d"),
    )
    DATA.mkdir(exist_ok=True)
    (DATA / "environment.json").write_text(json.dumps(info, indent=2) + "\n")
    print("  wrote data/environment.json")


EXPERIMENTS = {"e1": e1_runtime_vs_amount, "e2": e2_runtime_vs_k, "e3": e3_exhaustive_growth,
               "e4": e4_greedy_gap, "e5": e5_memory}

if __name__ == "__main__":
    chosen = sys.argv[1:] or list(EXPERIMENTS)
    environment()
    for key in chosen:
        log(f"Running {key} ...")
        t0 = time.perf_counter()
        EXPERIMENTS[key]()
        log(f"  {key} took {time.perf_counter() - t0:.1f} s")
