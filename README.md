# u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-entry

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Pikerty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Pikerty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of 2D grid mazes, written for speed in pure Python 3.13 (standard library only). For each maze it answers the minimum number of 4-directional steps from `S` to `E`, or `-1` when `E` is unreachable.

Two engines share one padded-grid layout, picked per maze by its branch-cell count (cells with 3+ open neighbours, counted with four shifted bitset ands):

- **Open mazes** (rooms, caves, random walls): bidirectional BFS with each frontier held as a single Python int bitset, so a whole BFS level expands in a few C-speed shifts/ands. It always grows the smaller frontier and stops at the first level that touches the other side, which is the exact optimum; pocket-unreachable mazes end when the pocket side empties.
- **Corridor mazes** (serpentine, perfect/braided): Dijkstra over the junction graph. Corridors between junctions are walked once, straight-first, and become single weighted edges, so cost tracks corridor cells instead of path length times grid width.

Parsing is bytes-level throughout (`bytes.split`, `bytes.translate`, `int(..., 2)`), and the program is deterministic: same input, same output bytes, every run.

## Run it

```sh
python3 main.py
# reads /input/<id>.in, writes /output/<id>.out
# (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the directories)
```

Local sample check (stdin fallback, not used by the grader):

```sh
python3 main.py < sample.txt
# 8
# -1
```

---

<sub>Entered on [make.fun](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
