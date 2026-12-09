"""64-Maze Blitz entry: exact shortest S->E steps for a batch of grid mazes.

Contract (kit RULES): the grader runs this file once per test case with
only that case mounted. It reads the batch from /input/<id>.in (the only
file in /input) and writes one answer per maze to /output/<id>.out:
the minimum number of 4-directional steps from 'S' to 'E', or -1 when
'E' is unreachable. Standard input/output are not used in grading; the
stdin path below exists only so the listing's free-sample pipe check
(`python3 main.py < sample.txt`) also works locally.

Input format: line 1 is T (1..64). Each maze starts with "R C"
(2..120 each), then R lines of C characters: '.' open, '#' wall,
'S' start, 'E' exit, exactly one S and one E per maze.

Algorithm: breadth-first search per maze over a flat grid padded
with a one-cell wall border (so neighbour steps are plain offsets
and bit shifts never wrap a row), in one of two engines chosen per
maze by its shape:

* Open mazes (rooms, caves, random walls): bidirectional BFS with
  each frontier held as one Python int used as a bitset over the
  padded grid. Expanding a whole BFS level is a handful of C-speed
  big-int shifts/ands -- the four neighbours of a frontier are
  (f<<1)|(f>>1)|(f<<W)|(f>>W), masked to open, unvisited cells --
  instead of a Python loop over every cell. The search grows from
  both S and E, always expanding the smaller frontier
  (int.bit_count), and stops at the first level whose new cells
  touch the other side's visited set; that level's cheapest touch
  is the exact shortest path (any shorter path would have touched
  a level earlier). Pocket-unreachable mazes end as soon as the
  pocket side's frontier empties, without flooding the open side.
* Corridor mazes (serpentine, perfect/braided: few cells have 3+
  open neighbours, so frontiers stay tiny and bitset levels would
  mostly shift empty words): Dijkstra over the junction graph.
  Cells with 3+ open neighbours (plus S and E) are the only nodes;
  a corridor between two nodes is walked once, straight-first, at
  a couple of bytearray accesses per cell, and becomes one weighted
  edge. A serpentine maze collapses to a single walk; a perfect
  maze to a few hundred heap nodes. Corridor cells are marked
  visited in place as they are walked, so every cell is touched
  once and the heap only ever holds junctions.

The branch-cell count that picks the engine is itself four shifted
ands of the open bitset. Parsing is bytes-level throughout:
data.split() tokenises the batch in C, bytes.translate turns the
padded grid into a '0'/'1' bit string, and int(..., 2) packs it.
"""

import heapq
import os
import sys

# '#' -> '0', every other byte -> '1' (open). Full 256-entry table.
_TABLE = bytes(48 if i == 35 else 49 for i in range(256))
# '1' -> 1, everything else -> 0 (for bin() bit strings).
_BIN_TABLE = bytes(1 if i == 49 else 0 for i in range(256))
_WALL = 35  # ord('#')


def _solve_segments(padded, w, s_pos, e_pos, branch, n):
    """Dijkstra over junctions; corridors walked once, straight-first."""
    grid = bytearray(padded)
    grid[s_pos] = _WALL
    junc = bytearray(bin(branch)[2:].zfill(n).encode().translate(_BIN_TABLE))
    dist = [-1] * n
    dist[s_pos] = 0
    heap = [(0, s_pos)]
    heappush = heapq.heappush
    heappop = heapq.heappop
    while heap:
        du, u = heappop(heap)
        if du != dist[u]:
            continue
        if u == e_pos:
            return du
        for v in (u - 1, u + 1, u - w, u + w):
            if grid[v] == _WALL:
                continue
            # Walk the corridor u -> v -> ... to a junction, E, or a
            # dead end. Non-junction cells have at most one open
            # neighbour besides the one we came from, so trying the
            # straight step before the two turns always finds it.
            cur = v
            step = v - u
            length = 1
            while cur != e_pos and not junc[cur]:
                grid[cur] = _WALL
                nxt = cur + step
                if grid[nxt] == _WALL:
                    if step == 1 or step == -1:
                        nxt = cur + w
                        if grid[nxt] == _WALL:
                            nxt = cur - w
                            if grid[nxt] == _WALL:
                                break
                    else:
                        nxt = cur + 1
                        if grid[nxt] == _WALL:
                            nxt = cur - 1
                            if grid[nxt] == _WALL:
                                break
                step = nxt - cur
                cur = nxt
                length += 1
            if cur == e_pos or junc[cur]:
                nd = du + length
                if dist[cur] < 0 or nd < dist[cur]:
                    dist[cur] = nd
                    heappush(heap, (nd, cur))
    return -1


def solve_maze(rows, r, c):
    """Fewest 4-directional steps from S to E in one maze, or -1."""
    w = c + 2
    border = b"#" * w
    padded = b"".join([border] + [b"#" + row + b"#" for row in rows] + [border])
    n = len(padded)
    s_pos = padded.find(83)  # 'S'
    e_pos = padded.find(69)  # 'E'
    open_mask = int(padded.translate(_TABLE), 2)

    # Corridor mazes have almost no branch cells (3+ open neighbours);
    # route them to the per-cell BFS, everything else to the bitsets.
    a = open_mask & (open_mask << 1)
    b = open_mask & (open_mask >> 1)
    cc = open_mask & (open_mask << w)
    d = open_mask & (open_mask >> w)
    branch = (a & b & cc) | (a & b & d) | (a & cc & d) | (b & cc & d)
    if branch.bit_count() * 3 < open_mask.bit_count():
        return _solve_segments(padded, w, s_pos, e_pos, branch, n)

    s_bit = 1 << (n - 1 - s_pos)
    e_bit = 1 << (n - 1 - e_pos)
    fa_list = [s_bit]
    fb_list = [e_bit]
    vis_a = s_bit
    vis_b = e_bit
    rem_a = open_mask ^ s_bit
    rem_b = open_mask ^ e_bit
    fa = s_bit
    fb = e_bit
    da = 0
    db = 0
    while fa and fb:
        if fa.bit_count() <= fb.bit_count():
            fa = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & rem_a
            da += 1
            meet = fa & vis_b
            if meet:
                lb = 0
                for fbl in fb_list:
                    if meet & fbl:
                        return da + lb
                    lb += 1
            vis_a |= fa
            rem_a ^= fa
            fa_list.append(fa)
        else:
            fb = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & rem_b
            db += 1
            meet = fb & vis_a
            if meet:
                la = 0
                for fal in fa_list:
                    if meet & fal:
                        return db + la
                    la += 1
            vis_b |= fb
            rem_b ^= fb
            fb_list.append(fb)
    return -1


def solve_batch(data):
    """Solve every maze in one input batch; returns a list of ints."""
    tokens = data.split()
    if not tokens:
        return []
    t = int(tokens[0])
    answers = []
    i = 1
    for _ in range(t):
        r = int(tokens[i])
        c = int(tokens[i + 1])
        rows = tokens[i + 2 : i + 2 + r]
        i += 2 + r
        answers.append(solve_maze(rows, r, c))
    return answers


def render(answers):
    return ("\n".join(map(str, answers)) + "\n").encode() if answers else b""


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    names = []
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))

    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as f:
                answers = solve_batch(f.read())
            out_path = os.path.join(out_dir, name[:-3] + ".out")
            with open(out_path, "wb") as f:
                f.write(render(answers))
        return

    # Local fallback (never used by the grader): piped sample on stdin.
    if not sys.stdin.isatty():
        answers = solve_batch(sys.stdin.buffer.read())
        sys.stdout.buffer.write(render(answers))


if __name__ == "__main__":
    main()
