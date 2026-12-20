"""CLI to run an algorithm on an input file.

usage (format from the manual):
    python src/run_algorithm.py --algorithm <name> --input <file>

name = greedy, dp, memo, exhaustive or all. input file is json:
    {"coins": [1, 3, 4], "amount": 6}
or multiple amounts:
    {"coins": [1, 2, 5, 10, 20, 50, 75, 100, 500, 1000, 5000], "amounts": [125, 380]}

prints k, A, result, median time and extra memory (~0 if under 64 KiB).
--check-greedy also tells you if greedy is safe for the coin system.
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from coinchange import ALGORITHMS, ExhaustiveTimeout, exhaustive, find_counterexample  # noqa: E402
from coinchange.measure import median_time_ms, peak_memory_kib  # noqa: E402


def load_instance(path: Path) -> tuple[list[int], list[int]]:
    data = json.loads(path.read_text())
    coins = data["coins"]
    amounts = data["amounts"] if "amounts" in data else [data["amount"]]
    return coins, amounts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Minimum coin change (CS-251 T8, Group 08)")
    parser.add_argument("--algorithm", required=True, choices=[*ALGORITHMS, "all"])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="JSON file with coins and amount(s)")
    source.add_argument("--coins", type=int, nargs="+", help="denominations, e.g. --coins 1 3 4")
    parser.add_argument("--amount", type=int, nargs="+", help="amount(s), used with --coins")
    parser.add_argument("--repeat", type=int, default=10, help="timed runs; the median is shown (default 10)")
    parser.add_argument("--time-limit", type=float, default=5.0, help="seconds before exhaustive search gives up (default 5)")
    parser.add_argument("--check-greedy", action="store_true", help="also test whether greedy is safe for this coin system")
    args = parser.parse_args(argv)

    if args.input:
        coins, amounts = load_instance(args.input)
    else:
        if not args.amount:
            parser.error("--amount is required with --coins")
        coins, amounts = args.coins, args.amount

    names = list(ALGORITHMS) if args.algorithm == "all" else [args.algorithm]
    k = len(set(coins))
    print(f"Coins (k = {k}): {sorted(set(coins))}")
    for amount in amounts:
        print(f"\nAmount A = {amount}")
        print(f"{'algorithm':<11} {'median ms':>10} {'extra KiB':>9}  result")
        for name in names:
            fn = ALGORITHMS[name]
            if name == "exhaustive":
                fn = partial(exhaustive, time_limit=args.time_limit)
            try:
                ms, result = median_time_ms(fn, coins, amount, args.repeat)
                kib = peak_memory_kib(fn, coins, amount)
            except ExhaustiveTimeout as exc:
                print(f"{name:<11} {'-':>10} {'-':>9}  timed out ({exc})")
                continue
            except ValueError as exc:
                print(f"error: {exc}", file=sys.stderr)
                return 2
            mem = f"{kib:.0f}" if kib >= 64 else "~0"
            print(f"{name:<11} {ms:>10.4f} {mem:>9}  {result.describe()}")

    if args.check_greedy:
        report = find_counterexample(coins)
        scope = "all amounts" if report.complete else f"amounts 1 to {report.checked_up_to} only"
        if report.canonical:
            print(f"\nGreedy is optimal for {scope} (checked 1 to {report.checked_up_to}).")
        else:
            print(
                f"\nGreedy is NOT safe: smallest counterexample A = {report.counterexample} "
                f"(greedy {report.greedy_count} coins, optimum {report.optimal_count})."
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
