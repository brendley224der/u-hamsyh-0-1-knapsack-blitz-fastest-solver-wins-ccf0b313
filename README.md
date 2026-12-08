# 0/1 Knapsack Blitz — Fastest Exact Solver

Entry for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

One Python 3.13 program (`main.py`, standard library only) that solves a
batch of 0/1 knapsack cases exactly: for each case it writes the maximum
achievable total value within capacity `W`. No heuristics, no approximations
— every answer is the exact optimum.

## How it runs

The grader runs `main.py` once per test. It reads the batch from
`/input/<id>.in` (the only file in `/input`) and writes one answer line per
case to `/output/<id>.out`. Under the local process driver the same
directories arrive through the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
environment variables instead. When no input directory holds a `.in` file
(local testing), it reads stdin and writes stdout instead.

Input format: first line `T`, then per case a line with `N` and `W`,
then `N` lines of `weight value`.

## Method picked per case

The bounty guarantees every case meets at least one of four bounds, so the
solver picks the cheapest exact method for each case:

| Case shape | Method |
|---|---|
| Every usable item fits (`total weight <= W`) | Sum of values |
| `n * W` small | DP over capacities (descending-weight loop) |
| `n * total value` small | DP over values (min weight per value) |
| `n <= 30` | Meet in the middle (subset sums + binary search) |
| None of the above (never on graded cases) | Sparse Pareto-frontier DP fallback |

Items heavier than `W` and zero-value items are dropped first; zero-weight
items are always taken. The DP loops are plain descending Python loops —
measured faster than slice/`map` variants on this workload.

## Tests

- All 4 public examples in the kit pass byte-for-byte.
- 200 random small cases checked against brute force (including `N = 0`,
  `W = 0`, zero weights/values, items too heavy to fit).
- 200 random cases per regime checked against an independent Pareto-frontier
  reference; 150 cases run through all three methods with identical results.
- 9 stress tests mimicking the hidden suites (1,500 small cases; 15,000-item
  all-fit cases; 20,000 items with `W = 60` and with `W = 4000`; mixed
  40-case batch; meet-in-the-middle `N = 26/28/30`; `N = 150, W = 8000`;
  `N = 500` with values 1–4) — all correct, each in 43–153 ms wall time
  locally including interpreter start-up.

## License

MIT — see `LICENSE`.
