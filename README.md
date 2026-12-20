# CS-251 Semester Project: Coin Change (Topic T8, Group 08)

Comparative design and experimental analysis of four algorithms for the minimum coin change problem, with a case study on real cash bills from Khaapa, the student-run tuck shop at K2 Block, NUST H-12.

**Course:** CS-251 Design and Analysis of Algorithms, BSCS-13, Section A, Fall 2026

| Member | CMS ID | Contribution |
|---|---|---|
| Muhammad Talal Majeed (coordinator) | 481401 | Greedy and DP (`greedy.py`, `dp.py`), greedy-safety check (`canonical.py`), CLI, complexity analysis, report |
| Muhammad Hammad | 467513 | Exhaustive and memoized search (`exhaustive.py`, `memo.py`), correctness tests (`tests/test_algorithms.py`) |
| Muhammad Zain Ikhlaq | 467999 | Experiments (`experiments.py`, `measure.py`), case-study data and validation (`case_study.py`), graphs and tables (`plots.py`) |

## 1. Problem

Given **k** coin denominations D = {d1, ..., dk} with an unlimited supply of each and an amount **A**, find the **fewest coins** that sum exactly to A, or report that A cannot be formed.

- **Input:** a list of positive integers D and a non-negative integer A.
- **Output:** the minimum number of coins and how many of each coin, or "not possible".
- **Constraints:** k <= 20 and A <= 10^6 (enforced in `src/coinchange/common.py`).
- **Correctness criterion:** the coins sum to exactly A, and no combination with fewer coins exists.
- **Uses:** fewest-coin change, and testing whether a coin system is safe for greedy.

## 2. Algorithms

| Algorithm | File | Approach | Time | Space | Optimal? |
|---|---|---|---|---|---|
| Greedy | `src/coinchange/greedy.py` | Sort D descending, take each coin `A // c` times | O(k log k) | O(k) | Only for canonical systems |
| Bottom-up DP | `src/coinchange/dp.py` | `dp[a] = 1 + min dp[a - c]` for a = 1..A | O(kA) | O(A) | Always |
| Memoized recursion | `src/coinchange/memo.py` | Same recurrence top-down with an array memo | O(kA) | O(A) plus up to A stack frames | Always |
| Exhaustive search | `src/coinchange/exhaustive.py` | Enumerate every multiset of coins in non-increasing order | Exponential in k (about A^k / (k! * d1 ... dk) nodes) | O(A / min D) | Always |
| Greedy-safety check | `src/coinchange/canonical.py` | Compare greedy with DP for every A < dk + d(k-1) (Kozen and Zaks, 1994) | O(k (dk + d(k-1))) | O(dk) | Complete for systems with a coin of 1 |

Each module's docstring holds the pseudocode, the complexity argument tied to its loops and arrays, and the correctness argument.

**Recursion limit (risk in the proposal):** the memoized search raises Python's recursion limit to A + 1,000 for the duration of one call and restores it afterwards. With the largest coin tried first, the deepest chain is about A / max(D) frames for systems with a coin of 1; the adverse system D = {1} reaches 10^6 frames at A = 10^6 and still completes on Python 3.12 (`data/e5_memory.csv`).

**Time limit (risk in the proposal):** exhaustive search stops with `ExhaustiveTimeout` after 5 seconds by default (`--time-limit`).

## 3. Folder layout

```
CS251_Project_Group08_T8/
  README.md                  this file
  requirements.txt           exact library versions
  config/experiment_config.json   every experiment setting (systems, sizes, seed, repeats, limits)
  src/
    run_algorithm.py         CLI: run one algorithm on one input file
    experiments.py           experiments E1 to E5, writes data/*.csv
    case_study.py            Khaapa case study and its validation
    plots.py                 graphs and tables in results/ from data/
    coinchange/              the algorithms (greedy, dp, memo, exhaustive, canonical, measure, common)
  tests/
    test_algorithms.py       43 correctness tests (pytest)
    inputs/*.json            sample inputs for the CLI
    case_study/khaapa_cash_bills.csv   case-study input
  data/                      raw results (CSV) and environment.json
  results/                   figures (PNG) and tables (CSV and Markdown); results/slides/ holds the slide charts
  report/                    final report (PDF and DOCX)
  presentation/              slides (PDF, 14 pages), the Figma link and the speaking plan
```

## 4. Setup (clean environment)

Python 3.12 is required. From this folder:

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 5. Exact run steps

**Step 1. Run the tests** (about 10 seconds):

```bash
python -m pytest tests -q
```

Expected: `43 passed`.

**Step 2. Run one algorithm on one input** (standard form from the manual):

```bash
python src/run_algorithm.py --algorithm dp --input tests/inputs/hand_134_A6.json
```

`--algorithm` is `greedy`, `dp`, `memo`, `exhaustive` or `all`. Other options: `--repeat N` (timed runs, median shown, default 10), `--time-limit S` (exhaustive cut-off, default 5 s), `--check-greedy` (is this coin system safe for greedy?). Instead of `--input`, the instance can be typed directly: `--coins 1 3 4 --amount 6`.

Input file format:

```json
{"coins": [1, 3, 4], "amount": 6}
{"coins": [1, 2, 5, 10, 20, 50, 75, 100, 500, 1000, 5000], "amounts": [125, 380]}
```

Example (the demo used in the presentation):

```bash
python src/run_algorithm.py --algorithm all --input tests/inputs/pkr_with_75.json --check-greedy
```

prints, for each amount, the algorithm, the median run time in ms, the peak extra memory in KiB and the coins used, then: `Greedy is NOT safe: smallest counterexample A = 125 (greedy 3 coins, optimum 2).`

**Step 3. Reproduce the case study** (about 1 second):

```bash
python src/case_study.py
```

**Step 4. Reproduce the experiments** (about 5 minutes on an Apple M4; run one at a time with, for example, `python src/experiments.py e1`):

```bash
python src/experiments.py
```

**Step 5. Rebuild the graphs and tables:**

```bash
python src/plots.py
```

The presentation charts (green and gold theme) are rebuilt with `python src/plots.py --slides`.

## 6. Sample inputs (`tests/inputs/`)

| File | What it shows |
|---|---|
| `hand_134_A6.json` | Hand-checked case from the proposal: greedy 3 coins, optimum 2 (3 + 3) |
| `pkr_standard.json` | Standard PKR notes, five amounts including 0; greedy is optimal |
| `pkr_with_75.json` | PKR with the Rs 75 note; greedy loses at Rs 125 |
| `classic_1_15_25_A30.json` | Textbook counterexample: greedy 25 + 1 x5 (6 coins), optimum 15 + 15 |
| `greedy_fails_no_one.json` | D = {3, 4}, A = 6: greedy takes 4 and gets stuck; optimum 3 + 3 |
| `infeasible_4_6_A7.json` | A = 7 cannot be made from {4, 6}; every algorithm reports it |
| `pkr_large_A1e6.json` | Largest allowed amount, for timing the DP and memo at A = 10^6 |

## 7. Correctness evidence

- **Hand-checked cases:** D = {1, 3, 4} with A = 6 and 7, US coins at 63, {1, 15, 25} at 30, PKR at 380.
- **Cross-check:** DP, memo and exhaustive search agree on every A from 0 to 40 on 10 coin systems (canonical, non-canonical and without a coin of 1); greedy, when it answers, is always a valid combination and never beats the optimum.
- **Boundary and adverse cases:** A = 0, D = {1}, k = 20 (allowed) and 21 (rejected), A = 10^6, invalid input, no coin of 1, unreachable amounts, memo recursion 100 times past the default limit, exhaustive time limit.
- **Greedy safety:** the canonical check confirms PKR, US coins and powers of 2 are canonical and finds the exact smallest counterexample for PKR + Rs 75 (125), {1, 3, 4} (6), {1, 15, 25} (30) and {1, 7, 10} (14).
- **Proofs:** DP correctness by induction on a (in `dp.py` and the report); greedy safety by the Kozen and Zaks bound.

## 8. Experimental setup

| Setting | Value |
|---|---|
| Machine | Apple M4 (10 cores), 16 GB RAM, macOS 27.0.1 |
| Software | Python 3.12.14, NumPy 2.5.5, Matplotlib 3.11.2, pytest 9.2.0 |
| Timer | `time.perf_counter_ns`, median of 10 runs; GC paused inside the timed region |
| Excluded from timing | input generation, file loading, plotting |
| Memory | growth of peak RSS in a fresh child process during one call (separate from timing runs) |
| Random seed | 251 (random coin systems in E2 and E4) |
| Stopping limits | exhaustive 5 s (E1) and 10 s (E3); E3 stops a line once one run exceeds 1 s |

| Experiment | Question | Inputs |
|---|---|---|
| E1 | How does run time grow with A? | PKR standard (k = 10) and PKR with Rs 75 (k = 11), A = 10^2 to 10^6 |
| E2 | How does run time grow with k? | Random systems with a coin of 1, k = 3 to 20, A = 10^5 |
| E3 | How fast does exhaustive search blow up? | First k PKR coins, k = 3 to 6, A = 10 to 1,000 |
| E4 | How often and by how much is greedy wrong? | 8 named systems, A = 1 to 5,000; 500 random systems for each k = 3 to 10 |
| E5 | Memory and recursion depth | PKR, {1, 3, 4} and the adverse {1}, A = 10^3 to 10^6 |

Raw results are in `data/`; figures and tables in `results/`. The interpretation of every figure is in the report, section 6.

## 9. Case study

- **Context:** giving the fewest notes and coins for bills at Khaapa, the student-run tuck shop at K2 Block, NUST H-12.
- **Input:** `tests/case_study/khaapa_cash_bills.csv`, the totals of all 1,141 non-voided cash bills from 5 to 29 October 2026 (139 distinct amounts, Rs 3 to Rs 2,640). Only amounts and counts are included; no names, times or items.
- **Mapping:** bill total = A; notes and coins in circulation = D.
- **Systems:** standard PKR {1, 2, 5, 10, 20, 50, 100, 500, 1000, 5000}, and the same set with the Rs 75 commemorative note issued by the State Bank of Pakistan in 2022.
- **Validated output:** `data/case_study_per_amount.csv` (greedy and optimal combination for every bill amount), `data/case_study_validation_1_5000.csv` (every amount from Rs 1 to 5,000 where greedy loses with the Rs 75 note), `results/case_study_summary.csv`.

## 10. Results summary

Full numbers: `results/table1` to `table6` (CSV and Markdown); interpretation: report section 8.

| Finding | Evidence |
|---|---|
| DP and memo grow linearly in A (O(kA)) | E1: DP 0.077 ms at A = 10^2 to 664 ms at A = 10^6 (PKR); slope about 1 on the log-log plot (`fig1`) |
| Memo is slower than DP for the same bound | E1: 1.8 to 3.2 times slower for A >= 10^3, from Python call overhead |
| Greedy does not depend on A | E1: about 0.03 ms at every A up to 10^6 |
| Run time grows linearly with k | E2: DP 24.5 ms (k = 3) to 122.9 ms (k = 20) at A = 10^5 (`fig2`) |
| Exhaustive search is exponential in k | E3: at A = 300, 470,516 calls (k = 3) against 22,481,738 (k = 6) (`fig3`); with 10 PKR coins it passes 5 s before A = 300 |
| Greedy is exact only on canonical systems | E4: 0% wrong for PKR, US coins, powers of 2; 12% for PKR with Rs 75 (always by 1 note); 59.7% for {1, 15, 25}; no answer for 70% of amounts with {4, 7, 10} (`fig4`) |
| Canonical systems are rare | E4: 117 of 500 random systems canonical at k = 3, 2 of 500 at k = 5, 0 of 500 for k >= 6 |
| Memo's recursion depth is the real risk | E5: 215 frames for PKR at A = 10^6, but 1,000,000 frames and 336 MiB for D = {1}, against 46 MiB for DP (`fig5`) |
| Case study | standard PKR: 3,097 notes for all bills, greedy optimal (proved); with Rs 75: 2,896 optimal, greedy 2,912 (16 extra notes on 16 bills); 600 of the amounts Rs 1 to 5,000 are greedy failures, the first at Rs 125 (`fig6`) |

**Which algorithm, when:** greedy for a canonical system (check it once with `--check-greedy`); bottom-up DP for any other system; memoized recursion only where deep recursion is safe; exhaustive search only as a test reference for small inputs.

## 11. References

- T. H. Cormen, C. E. Leiserson, R. L. Rivest and C. Stein, *Introduction to Algorithms*, 4th ed., MIT Press, 2022 (dynamic programming, greedy algorithms).
- D. Kozen and S. Zaks, "Optimal bounds for the change-making problem," *Theoretical Computer Science*, 123(2), 377 to 388, 1994.
- D. Pearson, "A polynomial-time algorithm for the change-making problem," *Operations Research Letters*, 33(3), 231 to 234, 2005.
- State Bank of Pakistan, Rs 75 commemorative banknote, issued 2022.
