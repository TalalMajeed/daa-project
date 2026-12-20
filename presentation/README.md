# Presentation: Coin Change (T8, Group 08)

- **Slides (editable, with speaker notes and click-by-click builds):** https://www.figma.com/slides/S7pI8zM2TKJmCoffUMKTSW
- **PDF copy:** `CS251_Group08_T8_Presentation.pdf` (14 slides, the final state of each section, 16:9)
- **Charts used on the slides:** `results/slides/*.png` (rebuild with `python src/plots.py --slides`)
- **Target length:** about 5 minutes, then individual questions

In Figma each section is one row of slides; every click adds the next point. Select all slides and set Transition to Smart animate so the points glide in.

## Speaking plan

| Section | Speaker | Time | Point to land |
|---|---|---|---|
| Title, overview | Talal | 0:30 | A problem every cashier solves, and why the obvious way can be wrong |
| 1. The scenario | Talal | 0:35 | Bill Rs 375, paid Rs 500, change Rs 125: give it back with the fewest notes |
| 1. The cashier's habit | Talal | 0:35 | Largest note first: 100, 20, 5 = 3 notes. This is greedy |
| 1. The twist | Talal | 0:40 | With a Rs 75 note, 75 + 50 = 2 notes; greedy never sees it. State the problem |
| 2. Four algorithms | Talal, Hammad | 0:40 | Greedy, DP, memoized, exhaustive; time and space from the code |
| 2. How DP thinks | Talal | 0:45 | Fill fewest(a) for {1, 3, 4} up to 6: answer 2 (3 + 3) |
| 3. Correctness | Hammad | 0:40 | Hand checks, cross-checks up to A = 40, proofs, stress tests: 43 tests pass |
| 4. Speed | Zain | 0:40 | DP and memo grow with A; greedy flat; memo 1.8 to 3.2 times slower |
| 4. Greedy errors | Zain | 0:35 | Canonical systems never lose; 0 of 500 random 6-coin systems are safe |
| 5. Case study | Zain | 0:40 | 1,141 Khaapa bills: greedy optimal today; with Rs 75, 16 extra notes |
| 5. Live demo | Hammad | 0:45 | Run the command below, then the tests |
| 6. Conclusion, thank you | Talal | 0:35 | Prove greedy safe once, otherwise use DP; questions |

## Demo steps (from the package root, virtual environment active)

```bash
python src/run_algorithm.py --algorithm all --input tests/inputs/pkr_with_75.json --check-greedy
```

```bash
python -m pytest tests -q
```

The live demo section's second slide holds the recorded output in case the live run fails.
