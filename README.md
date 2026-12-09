[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zenryumaken/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zenryumaken/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — fastest exact solver

An exact single-source shortest path solver in pure Python 3.13 (stdlib
only), optimised for least CPU time: one Dijkstra run per distinct query
source, stopping as soon as every target asked from that source is settled,
with answers cached by repeated query pair. Three solvers share the work,
chosen per graph: packed-int Dijkstra for general graphs, tuple-heap
Dijkstra for chain-like graphs (few edges per node), and circular-bucket
Dial's algorithm when all weights are small (<= 1000) and there are few
sources.

## Run it

```sh
python3 main.py
```

With no arguments it reads `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and
writes the answers to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`).
Standard input is never read and standard output is never used — a program
that only prints its answers scores zero.

Input format: first line `N M Q`, then `M` lines `u v w` (directed edge
`u -> v` of weight `w`), then `Q` lines `s t` (query). Nodes are `0..N-1`.
For each query it writes the exact minimum total weight from `s` to `t`,
or `-1` if unreachable; `s == t` is `0`. Answers are exact integers (never
floats: totals can pass 2^53, up to ~1e16).

## How it is fast

- **Packed ints, no tuples in the hot loop (general graphs).** An edge
  packs as `(w << 15) | v` and a heap entry as `(d << 15) | u`
  (`N < 2**15`), so Dijkstra's inner loop does no tuple allocation or
  unpacking.
- **Tuple heap for chain-like graphs.** When `M < 1.5 * N` the frontier
  stays tiny, so tuple heap entries beat packed big-int keys (which cost
  more once distances reach ~1e16 on the long chain). Same early stop,
  same stamps.
- **Dial's buckets for small weights.** When the largest weight is <= 1000
  and there are at most 10 sources, a circular bucket queue of `maxw + 1`
  buckets replaces the heap: bucket append/pop instead of `log n` heap
  ops. (With many sources the bucket scan would dominate, so that case
  stays on the heap.)
- **One Dijkstra per distinct source, early stop.** Queries are grouped by
  source, then by target; the search stops the moment the source's last
  asked target is settled. Repeated query pairs are answered from one slot.
- **No per-source O(N) setup.** Distances and target marks use generation
  stamps, so a case with hundreds of sources (small graphs) pays no fresh
  `N`-list per source.
- **Cheap startup.** Only `os` and `heapq` are imported; parsing is
  `map(int, data.split())`. (A `_json` C-scanner parse was measured faster
  per byte, but `import json` costs ~15 ms of startup — more than it saves
  — and importing the private `_json` scanner costs ~10 ms, so both were
  dropped.)
- **Chain contraction was measured and rejected.** Collapsing degree-1
  chains before Dijkstra is correct (verified against the packed solver),
  but its preprocessing costs more than it saves: 94.9 ms vs 77.9 ms
  in-process on the 20k-node chain, and slower on every other shape, so
  the entry keeps the plain tuple-heap branch instead.

## Verification

- All 4 kit examples pass byte-identical (`grade-local --driver process`,
  Python 3.13: 100/100, 4/4 cases, L1 regrade reproduced byte for byte).
- 612 fresh fuzz cases pass against an independent plain-heapq Dijkstra
  reference (300 general + 312 targeting the branch gates: Dial's
  boundaries at max weight 1000/1001 and 10/11 sources, tuple-branch
  boundary ratios, chains with weights giving answers past 2^53):
  zero weights, self-loops, parallel edges (lightest first / middle /
  last), unreachable nodes, `s == t`, repeated pairs, long chains,
  fan-out, all-zero graphs, and disconnected components.
- Two full runs are byte-identical (deterministic).

## Local timings (this VM, Python 3.13.0)

Median CPU time over 11 fresh-process runs per test, net of a do-nothing
null entry (null median ~19 ms), vs v1 (packed-only solver) measured
beside it in the same run:

| test | v1 | this solver | change |
| --- | --- | --- | --- |
| practice (kit) | 101.9 ms | 101.6 ms | ~0 |
| random sparse, 2 sources | 101.4 ms | 102.1 ms | ~0 |
| 20k chain, 3 sources | 104.9 ms | 100.1 ms | -4.8 ms |
| wide fan-out, 2 sources | 122.6 ms | 107.7 ms | -14.9 ms |
| 50k repeated queries, 6 sources | 121.1 ms | 121.3 ms | ~0 |
| many ties (0/1/2), 3 sources | 100.8 ms | 83.7 ms | -17.1 ms |
| road grid, 3 sources | 68.4 ms | 69.8 ms | ~0 |
| many sources (291) | 39.0 ms | 40.0 ms | ~0 |
| no edges | 3.3 ms | 4.0 ms | +0.7 ms |
| dev total (4 kit examples) | 111.0 ms | 111.8 ms | ~0 |
| synthetic hidden-like total (8 tests) | 661.6 ms | 628.6 ms | -33.0 ms |

The wins are Dial's on the small-weight tests (ties, fan-out) and the
tuple heap on the long chain. The dev total is flat because the kit
examples contain no small-weight or chain-like test — only the practice
case, which is already at its floor for this algorithm (parse ~13 ms,
build ~11 ms, Dijkstra ~55 ms in-process). Timings on this shared VM are
noisy (±10% run to run); compare only against a baseline measured beside
it on the same machine, never against board `cpu_us` directly.
