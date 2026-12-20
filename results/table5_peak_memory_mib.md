| System | Algorithm | A=1,000 | A=10,000 | A=100,000 | A=1,000,000 |
|---|---|---|---|---|---|
| PKR standard | Greedy | ~0 | ~0 | ~0 | ~0 |
| PKR standard | Bottom-up DP | ~0 | ~0 | 1.28 | 15.06 |
| PKR standard | Memoized recursion | ~0 | ~0 | 1.25 | 15.08 |
| {1, 3, 4} | Greedy | ~0 | ~0 | ~0 | ~0 |
| {1, 3, 4} | Bottom-up DP | ~0 | ~0 | 4.30 | 45.62 |
| {1, 3, 4} | Memoized recursion | ~0 | 0.66 | 9.27 | 95.31 |
| {1} (adverse) | Greedy | ~0 | ~0 | ~0 | ~0 |
| {1} (adverse) | Bottom-up DP | ~0 | ~0 | 4.30 | 45.66 |
| {1} (adverse) | Memoized recursion | ~0 | 2.91 | 33.27 | 336.27 |
