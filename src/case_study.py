"""Case study: min PKR notes/coins for Khaapa bills (tuck shop at K2, NUST H-12)

    python src/case_study.py

data: tests/case_study/khaapa_cash_bills.csv, all 1141 cash bills from
      5 to 29 Oct 2026 (139 distinct amounts, Rs 3 to Rs 2640)
bill total = A, notes in circulation = D

two systems:
  PKR standard   {1, 2, 5, 10, 20, 50, 100, 500, 1000, 5000}
  PKR + Rs 75    (commemorative note, SBP 2022)

validation:
  1. greedy vs dp for every amount 1..5000 in both systems (from proposal)
  2. kozen zaks check (makes 1 a proof for all amounts)
  3. Rs 125 and Rs 2640 checked by hand

outputs data/case_study_per_amount.csv, data/case_study_validation_1_5000.csv
and results/case_study_summary.csv
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coinchange import dp_table, dynamic, find_counterexample, greedy  # noqa: E402

CONFIG = json.loads((ROOT / "config" / "experiment_config.json").read_text())
SYSTEMS = {
    "PKR standard": CONFIG["systems"]["PKR standard"],
    "PKR with Rs 75": CONFIG["systems"]["PKR with Rs 75"],
}
BILLS = ROOT / "tests" / "case_study" / "khaapa_cash_bills.csv"


def load_bills() -> list[tuple[int, int]]:
    lines = [ln for ln in BILLS.read_text().splitlines() if ln and not ln.startswith("#")]
    reader = csv.DictReader(lines)
    return [(int(r["amount_rs"]), int(r["bills"])) for r in reader]


def fmt(used: dict[int, int]) -> str:
    return " + ".join(f"{c}x{q}" if q > 1 else str(c) for c, q in used.items())


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path.relative_to(ROOT)}")


def main() -> None:
    bills = load_bills()
    n_bills = sum(n for _, n in bills)
    print(f"{len(bills)} distinct amounts, {n_bills} bills, Rs {bills[0][0]} to Rs {bills[-1][0]}")

    per_amount, summary = [], []
    for name, coins in SYSTEMS.items():
        notes_greedy = notes_opt = bills_worse = amounts_worse = 0
        for amount, count in bills:
            g, d = greedy(coins, amount), dynamic(coins, amount)
            assert g.total() == amount and d.total() == amount
            worse = g.count - d.count
            notes_greedy += g.count * count
            notes_opt += d.count * count
            if worse:
                bills_worse += count
                amounts_worse += 1
            per_amount.append(dict(system=name, amount_rs=amount, bills=count,
                                   greedy_notes=g.count, greedy_combination=fmt(g.used),
                                   optimal_notes=d.count, optimal_combination=fmt(d.used),
                                   greedy_extra=worse))

        # validation 1 + 2
        dp, _, inf = dp_table(coins, 5000)
        mismatches = [a for a in range(1, 5001) if greedy(coins, a).count != dp[a]]
        kz = find_counterexample(coins)
        summary.append(dict(
            system=name, k=len(coins), bills=n_bills, distinct_amounts=len(bills),
            notes_greedy=notes_greedy, notes_optimal=notes_opt,
            extra_notes_greedy=notes_greedy - notes_opt,
            bills_where_greedy_worse=bills_worse, amounts_where_greedy_worse=amounts_worse,
            mean_notes_per_bill_optimal=f"{notes_opt / n_bills:.3f}",
            validation_1_5000_mismatches=len(mismatches),
            first_mismatch=mismatches[0] if mismatches else "",
            kozen_zaks_canonical=kz.canonical,
        ))
        print(f"{name}: optimal {notes_opt} notes, greedy {notes_greedy} "
              f"({bills_worse} bills worse); 1..5000 mismatches = {len(mismatches)}, first = "
              f"{mismatches[0] if mismatches else '-'}; canonical = {kz.canonical}")

        if name == "PKR with Rs 75":
            write(ROOT / "data" / "case_study_validation_1_5000.csv",
                  [dict(amount_rs=a, greedy_notes=greedy(coins, a).count, optimal_notes=dp[a]) for a in mismatches])

    # validation 3, hand checked
    pkr75 = SYSTEMS["PKR with Rs 75"]
    assert dynamic(pkr75, 125).used == {75: 1, 50: 1}  # greedy does 100+20+5
    assert greedy(pkr75, 125).count == 3
    assert dynamic(SYSTEMS["PKR standard"], 2640).used == {1000: 2, 500: 1, 100: 1, 20: 2}
    print("hand checks passed: Rs 125 -> 75 + 50; Rs 2,640 -> 1000x2 + 500 + 100 + 20x2")

    write(ROOT / "data" / "case_study_per_amount.csv", per_amount)
    write(ROOT / "results" / "case_study_summary.csv", summary)


if __name__ == "__main__":
    main()
