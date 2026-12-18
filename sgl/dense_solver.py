"""The solver of a layout too large for `solver.py`: T* of every placement of the agents, as one array.

`solver.py` lists the states reached from the start, which takes too long with four agents. Here T* is computed
for every placement at once: an array V[p0, p1, ...] with one axis per agent over the free cells of the layout holds
the number of joint steps to joint success, or INF. It is computed once, backwards from the goal states, and kept in
a file that the runs share. Level 6 without its gems has 138 free cells and four agents: 363 million states, a file
of 363 MB, about 17 minutes to build; a lookup then takes a few microseconds.

    uv run python -m sgl.dense_solver layouts/level-6.txt     # builds the file of a layout

How a sweep works. A state is valid when the agents stand on distinct cells and none is in a live beam of another
colour (a beam is cut at the agent of its colour). One joint step moves every agent by at most one cell, so
T* = k + 1 for a valid state with a successor at T* = k: the minimum over joint moves is taken one agent axis at a
time. An agent on an exit stays there. LLE does not let an agent move into a cell another agent stands on at the
start of the step (no following, no swap); the axis-by-axis minimum allows it, so a state with two agents side by
side is checked joint move by joint move.

Differences with `solver.py` (none on T*: tests/test_dense_solver.py compares every reachable state of small layouts):
- Joint success is searched within `horizon` steps (LLE's time limit by default): beyond it T* is infinite.
- The array also holds states that cannot be reached from the start.
- T* does not depend on the gems, and neither does the array.
- The solver's action is the first joint move, agent by agent in the order stay, north, south, east, west, that
  brings joint success one step closer; `solver.py` takes the first in LLE's order of available actions.
- The crossings left are those of the solution these actions give, not the fewest over all shortest solutions.
"""

import hashlib
import itertools
import math
import os
import re
import time
from pathlib import Path

import numpy as np
from lle import Action

from .solver import Key

INF = 255
BIG = 10_000  # rank of a cell that is not in a beam
DIRECTIONS = (("N", (-1, 0), Action.NORTH), ("S", (1, 0), Action.SOUTH), ("E", (0, 1), Action.EAST), ("W", (0, -1), Action.WEST))
CACHE = 500_000  # crossings remembered
FOLDER = Path(os.environ.get("SGL_TSTAR_DIR", Path(__file__).resolve().parents[1] / "cache" / "tstar"))  # not in git
VERSION = 1  # in the file name: change it when the array would differ


def _is_wall(cell: str) -> bool:
    return cell == "@" or re.fullmatch(r"L\d+[NSEW]", cell) is not None


def n_states(layout: str) -> int:
    rows = [row.split() for row in layout.strip().splitlines()]
    cells = sum(not _is_wall(c) for row in rows for c in row)
    return cells ** sum(re.fullmatch(r"S\d+", c) is not None for row in rows for c in row)


class DenseTable:
    def __init__(self, layout: str, horizon: int | None = None, folder: Path | None = FOLDER, verbose: bool = False):
        """`folder`: where the array is kept between processes; None computes it in memory (small layouts, tests)."""
        rows = [row.split() for row in layout.strip().splitlines()]
        height, width = len(rows), len(rows[0])
        self.horizon = width * height // 2 if horizon is None else horizon
        if self.horizon >= INF:
            raise ValueError(f"the horizon must be below {INF}: got {self.horizon}")
        self.cells = [(y, x) for y in range(height) for x in range(width) if not _is_wall(rows[y][x])]
        self.index = {p: i for i, p in enumerate(self.cells)}
        n = len(self.cells)
        self.n_agents = sum(re.fullmatch(r"S\d+", c) is not None for row in rows for c in row)
        self.exit = np.array([rows[y][x] == "X" for y, x in self.cells])
        ids = np.arange(n)
        # the cell reached from each cell in each direction (itself when the way is closed)
        self.nbr = np.array([[self.index.get((y + dy, x + dx), i) for i, (y, x) in enumerate(self.cells)] for _, (dy, dx), _ in DIRECTIONS])
        self.moves = np.where(self.exit[None], ids[None], np.vstack([ids[None], self.nbr]))  # 5 x n: stay first; on an exit, stay
        self.actions = [Action.STAY.value] + [a.value for _, _, a in DIRECTIONS]
        self.beams: list[tuple[int, np.ndarray]] = []  # (colour, rank of each cell along the beam from its source)
        for y, x in itertools.product(range(height), range(width)):
            if source := re.fullmatch(r"L(\d+)([NSEW])", rows[y][x]):
                dy, dx = next(d for name, d, _ in DIRECTIONS if name == source[2])
                rank = np.full(n, BIG)
                yy, xx, k = y + dy, x + dx, 0
                while 0 <= yy < height and 0 <= xx < width and not _is_wall(rows[yy][xx]):
                    rank[self.index[yy, xx]] = k
                    yy, xx, k = yy + dy, xx + dx, k + 1
                self.beams.append((int(source[1]), rank))
        self._crossings: dict[tuple, int] = {}
        name = hashlib.sha256(f"{VERSION}|{self.horizon}|{' '.join(' '.join(r) for r in rows)}".encode()).hexdigest()[:16]
        self.file = None if folder is None else Path(folder) / f"{name}.npy"
        self.V = self._load_or_build(verbose)

    # ---- the array

    def _load_or_build(self, verbose: bool) -> np.ndarray:
        if self.file is None:
            return self._build(verbose)
        self.file.parent.mkdir(parents=True, exist_ok=True)
        lock = self.file.with_suffix(".lock")
        while not self.file.exists():
            try:  # one process builds; the others wait for its file
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            except FileExistsError:
                if time.time() - lock.stat().st_mtime > 4 * 3600:  # the builder died: take its place
                    lock.unlink(missing_ok=True)
                else:
                    time.sleep(10)
                continue
            try:
                tmp = self.file.with_suffix(f".{os.getpid()}.tmp.npy")
                np.save(tmp, self._build(verbose))
                os.replace(tmp, self.file)
            finally:
                lock.unlink(missing_ok=True)
        return np.load(self.file, mmap_mode="r")

    def _build(self, verbose: bool) -> np.ndarray:
        n, A = len(self.cells), self.n_agents
        shape, ids = (n,) * A, np.arange(n)

        def along(a: int, values: np.ndarray) -> np.ndarray:  # `values` of the cell of agent a, broadcast over the others
            return values.reshape([n if i == a else 1 for i in range(A)])

        valid = np.ones(shape, dtype=bool)
        for a, b in itertools.combinations(range(A), 2):
            valid &= along(a, ids) != along(b, ids)
        for colour, rank in self.beams:
            for a in range(A):
                if a != colour:  # dead: in the beam, nearer its source than the agent of its colour
                    valid &= ~((along(a, rank) < BIG) & (along(a, rank) < along(colour, rank)))
        goal = valid.copy()
        for a in range(A):
            goal &= along(a, self.exit)
        V = np.full(shape, INF, dtype=np.uint8)
        V[goal] = 0
        del goal
        adjacent = np.zeros((n, n), dtype=bool)
        for d in range(4):
            adjacent[ids, self.nbr[d]] = True
        adjacent[ids, ids] = False
        start = time.time()
        for k in range(self.horizon):
            W = V  # INF on the states that are not valid
            for a in range(A):
                out = W.copy()
                for d in range(4):
                    np.minimum(out, np.take(W, self.nbr[d], axis=a), out=out)
                on_exit = tuple(self.exit if i == a else slice(None) for i in range(A))
                out[on_exit] = W[on_exit]
                W = out
            flat = np.flatnonzero((V == INF) & valid & (W != INF))
            del W, out
            if flat.size == 0:
                break
            S = np.stack(np.unravel_index(flat, shape), axis=1)
            side = np.zeros(len(S), dtype=bool)
            for a, b in itertools.combinations(range(A), 2):
                side |= adjacent[S[:, a], S[:, b]]
            reached = ~side
            T = S[side]  # two agents side by side: is one of the successors found reached by a move LLE allows?
            found = np.zeros(len(T), dtype=bool)
            for joint in itertools.product(range(5), repeat=A):
                if found.all():
                    break
                rest = np.flatnonzero(~found)
                Q = T[rest]
                N = np.stack([self.moves[joint[a], Q[:, a]] for a in range(A)], axis=1)
                legal = np.ones(len(Q), dtype=bool)
                for a, b in itertools.permutations(range(A), 2):
                    legal &= ~((N[:, a] != Q[:, a]) & (N[:, a] == Q[:, b]))
                found[rest[legal & (V[tuple(N.T)] != INF)]] = True
            reached[np.flatnonzero(side)[found]] = True
            if not reached.any():
                break
            V.reshape(-1)[flat[reached]] = k + 1
            if verbose:
                print(f"T* = {k + 1}: {int(reached.sum())} states, {time.time() - start:.0f} s", flush=True)
        return V

    # ---- the answers

    def _at(self, positions) -> tuple[int, ...]:
        return tuple(self.index[p] for p in positions)

    def __getitem__(self, k: Key) -> float:
        if not all(k[2]):
            return math.inf
        v = int(self.V[self._at(k[0])])
        return math.inf if v == INF else v

    def solvable(self, k: Key) -> bool:
        return self[k] != math.inf

    def _next(self, s: tuple[int, ...]) -> tuple[list[int], tuple[int, ...]] | None:
        """The first joint move that brings joint success one step closer: (LLE's action values, the state reached)."""
        t = int(self.V[s])
        if t == 0 or t == INF:
            return None
        options = []
        for a, p in enumerate(s):
            mine = [(self.actions[0], p)]
            for d in range(1, 5):
                q = int(self.moves[d, p])
                if q != p and q not in s:  # LLE: not into a cell that an agent stands on
                    mine.append((self.actions[d], q))
            options.append(mine)
        for joint in itertools.product(*options):
            target = tuple(q for _, q in joint)
            if len(set(target)) == len(target) and int(self.V[target]) == t - 1:
                return [a for a, _ in joint], target
        raise RuntimeError(f"no step towards joint success from {[self.cells[p] for p in s]}: the array is wrong")

    def action(self, k: Key) -> list[int] | None:
        """A joint action that brings joint success one step closer; None at T* = 0 or inf."""
        if not all(k[2]):
            return None
        found = self._next(self._at(k[0]))
        return None if found is None else found[0]

    def _helped(self, s: tuple[int, ...]) -> set[tuple[int, int]]:
        """Pairs (agent, beam): the agent stands in a beam of another colour that the agent of its colour cuts."""
        return {(a, b) for b, (colour, rank) in enumerate(self.beams) for a, p in enumerate(s) if a != colour and rank[p] < BIG and rank[s[colour]] < rank[p]}

    def crossings(self, k: Key) -> float:
        """Beam crossings on the rest of the solution that `action` gives from this state (inf without one)."""
        t = self[k]
        if t == 0 or t == math.inf:
            return t
        s = self._at(k[0])
        path, counts = [], []  # the states walked and the crossings made on leaving each
        while s not in self._crossings and (found := self._next(s)) is not None:
            before = self._helped(s)
            path.append(s)
            s = found[1]
            counts.append(len(self._helped(s) - before))
        left = self._crossings.get(s, 0)
        if len(self._crossings) + len(path) >= CACHE:
            self._crossings.clear()
        for state, made in zip(reversed(path), reversed(counts)):
            left += made
            self._crossings[state] = left
        return left


class DenseCrossings:
    """The crossings left of every state, like `solver.crossings_left`, from the array. Dead ends and deaths get the
    crossings of the start state (`solver.py` gives them the largest value of any state, which is not known here)."""

    def __init__(self, table: DenseTable, start: Key):
        self.table = table
        self.worst = table.crossings(start)

    def __getitem__(self, k: Key) -> float:
        n = self.table.crossings(k) if all(k[2]) else math.inf
        return self.worst if n == math.inf else n


if __name__ == "__main__":  # build the file of a layout: python -m sgl.dense_solver <layout file>
    import sys

    table = DenseTable(Path(sys.argv[1]).read_text(encoding="utf-8"), verbose=True)
    print(table.file, table.V.shape)
