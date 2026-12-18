"""The cooperation sequence diagram of each hand-written layout: figures/hand-written-diagrams/<index>-<name>.png and
legend.png, the pictures the article puts next to each layout.

    uv run figures/cooperation_diagrams.py

A diagram is drawn from the solver's shortest solution. One lifeline per agent, and on it, in their order (there is
no scale of time, so a column is one date of the solution):
    blocks   the helper first stands in the beam of its colour
    crosses  the helped agent enters the blocked beam
    out      the agent reaches its exit
with the band during which the helper must stay in its beam, an arrow from the block to the crossing (it must come
first), and a bracket above a lifeline while one wrong move of that agent alone, the other following the solution,
kills an agent (a cross) or makes the level impossible (a barred circle). A duration is written when it is longer
than one step.

The object under the drawing is general (agents, a condition one provides and another uses, constraints on the order
of these events): the article describes it so. Here it is built from LLE only.
"""
import math
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from lle import Action, World  # noqa: E402

from sgl import layouts, solver  # noqa: E402

OUT = Path(__file__).parent / "hand-written-diagrams"
STAY = Action.STAY.value
ACTION = {a.value: a for a in (Action.NORTH, Action.SOUTH, Action.EAST, Action.WEST, Action.STAY)}
COLOURS, NAMES = ("#d62728", "#e0b000", "#2a78d6", "#2ca02c"), ("red", "yellow", "blue", "green")  # LLE's agents
RISK = "#222222"  # the brackets of the two risks, in black: red would be confused with the red agent
GLYPH = {"fatal": "✕", "dead end": "⊘"}
WORDS = ("blocks", "crosses", "out")
LEGEND = ("blocks: stands in the beam of its colour", "must stay in the beam", "crosses the blocked beam", "out: reaches its exit", "must happen before",
          "one wrong move here kills an agent", "one wrong move here makes the level impossible")  # fmt: skip


# ---- the object

@dataclass
class Agent:
    name: str
    colour: str
    finish: float  # when it reaches its goal
    dangers: list[tuple[float, float, str]] = field(default_factory=list)  # (start, end, "fatal" or "dead end")


@dataclass
class Provide:  # an agent keeps a condition true that another needs (here: it blocks a beam)
    agent: int
    start: float
    end: float


@dataclass
class Use:  # another agent relies on it (here: it crosses the blocked beam)
    agent: int
    provide: int
    start: float
    end: float


@dataclass
class Graph:
    agents: list[Agent]
    provides: list[Provide]
    uses: list[Use]

    def hold(self, p: int) -> float:
        """How long provide p has to be kept: from its start to the end of the last use of it."""
        ends = [u.end for u in self.uses if u.provide == p]
        return max(ends) - self.provides[p].start if ends else 0.0

    def edges(self):
        """The constraints on the order: the provide comes before the use, and is kept until the use ends."""
        for u in self.uses:
            p = self.provides[u.provide]
            yield "before", (p.agent, p.start), (u.agent, u.start)
            yield "hold", (p.agent, p.start), (p.agent, u.end)

    def times(self) -> list[float]:
        """Every date of the graph, in order: each gets a column."""
        out = {0.0} | {a.finish for a in self.agents} | {p.start for p in self.provides} | {t for u in self.uses for t in (u.start, u.end)}
        out |= {t for a in self.agents for t0, t1, _ in a.dangers for t in (t0, min(t1, a.finish))}
        return sorted(out)


# ---- from LLE

def _beams(world):
    """laser id -> (agent of its colour, the tiles of its beam)."""
    out = {}
    for laser in world.lasers:
        _, tiles = out.setdefault(laser.laser_id, (laser.agent_id, set()))
        tiles.add(tuple(laser.pos))
    return out


def _play(world, plan):
    """The states of the solution: for each step from 0, the state, the positions, who has exited and who is helped."""
    world.reset()
    snapshot = lambda: (world.get_state(), [tuple(p) for p in world.agents_positions], [a.has_arrived for a in world.agents], solver.helped(world))  # noqa: E731
    states = [snapshot()]
    for joint in plan:
        world.step([ACTION[a] for a in joint])
        states.append(snapshot())
    world.reset()
    return states


def _wrong_moves(world, table, plan, states):
    """For each agent, the steps at which one wrong move of it alone, the other following the solution, kills an agent,
    and those at which it makes the level impossible."""
    out = {i: dict(fatal=set(), dead_end=set()) for i in range(world.n_agents)}
    for t, joint in enumerate(plan):
        world.reset()
        world.set_state(states[t][0])
        available = world.available_actions()
        for i in range(world.n_agents):
            if states[t][2][i]:
                continue  # it has exited
            for a in available[i]:
                if a.value == joint[i]:
                    continue
                world.reset()
                world.set_state(states[t][0])
                moves = [ACTION[x] for x in joint]
                moves[i] = a
                try:
                    world.step(moves)
                except Exception:  # the other agent's move is no longer possible next to this one
                    continue
                state = world.get_state()
                if not all(state.agents_alive):
                    out[i]["fatal"].add(t)
                elif table[solver.key(state)] == math.inf:
                    out[i]["dead_end"].add(t)
    world.reset()
    return out


def _intervals(steps, kind):
    """Steps 3, 4, 5 -> one interval (3, 6, kind)."""
    out = []
    for t in sorted(steps):
        if out and out[-1][1] == t:
            out[-1] = (out[-1][0], float(t + 1), kind)
        else:
            out.append((float(t), float(t + 1), kind))
    return out


def from_layout(layout: str) -> Graph:
    world = World(layout)
    table = solver.t_star_of(layout)
    plan = solver.plan(world, table)
    states = _play(world, plan)
    exit_at = [next(t for t, s in enumerate(states) if s[2][i]) for i in range(world.n_agents)]
    wrong = _wrong_moves(world, table, plan, states)
    agents = [Agent(NAMES[i], COLOURS[i], float(exit_at[i]), _intervals(wrong[i]["fatal"], "fatal") + _intervals(wrong[i]["dead_end"], "dead end")) for i in range(world.n_agents)]
    provides, uses = [], []
    for laser, (helper, tiles) in sorted(_beams(world).items()):
        in_beam = [t for t, s in enumerate(states) if s[1][helper] in tiles]
        for j in range(world.n_agents):
            crossing = [t for t, s in enumerate(states) if (j, laser) in s[3]]
            if crossing:
                provides.append(Provide(helper, float(in_beam[0]), float(crossing[-1] + 1)))
                uses.append(Use(j, len(provides) - 1, float(crossing[0]), float(crossing[-1] + 1)))
    return Graph(agents, provides, uses)


# ---- the drawing

def _steps(d: float) -> str:
    return f"{int(round(d))} step{'' if round(d) == 1 else 's'}"


def panel(ax, g: Graph, width: int, size: float = 10.0):
    """One diagram on one axis: one lifeline per agent, the events in their order at equal distances."""
    n = len(g.agents)
    rank = {t: r for r, t in enumerate(g.times())}
    lane = lambda i: (n - 1 - i) * 1.25  # noqa: E731
    leaves = {(p.agent, p.start) for u in g.uses for p in [g.provides[u.provide]] if u.agent > p.agent}  # an arrow goes down from the event
    arrives = {(u.agent, u.start) for u in g.uses if g.provides[u.provide].agent > u.agent}  # an arrow comes up to the event

    def word(i, t, text):  # under the event; beside the arrow when one is under it, one line lower when one arrives
        aside = (i, t) in leaves | arrives
        ax.text(rank[t] - (0.12 if aside else 0), lane(i) - (0.4 if (i, t) in arrives else 0.2), text, color=g.agents[i].colour, fontsize=size, ha="right" if aside else "center", va="top", linespacing=1.1)

    for i, a in enumerate(g.agents):
        y = lane(i)
        ax.plot([rank[0.0], rank[a.finish]], [y, y], color=a.colour, lw=1.6, zorder=1)
        ax.scatter([rank[0.0]], [y], marker="|", s=90, color=a.colour, zorder=5)
        ax.scatter([rank[a.finish]], [y], marker="s", s=70, color=a.colour, zorder=5)
        word(i, a.finish, WORDS[2])
        drawn = []
        for t0, t1, kind in sorted(a.dangers, key=lambda d: d[2] != "fatal"):  # a second bracket over the same dates goes above the first
            t1 = min(t1, a.finish)
            if t1 > t0:
                up = 0.26 + 0.32 * sum(1 for s0, s1 in drawn if s0 < t1 and t0 < s1)
                drawn.append((t0, t1))
                x0, x1 = rank[t0] + 0.08, rank[t1] - 0.08
                ax.plot([x0, x0, x1, x1], [y + up - 0.07, y + up, y + up, y + up - 0.07], color=RISK, lw=1.0, zorder=3)
                middle = (rank[t0] + rank[t1]) / 2  # between two columns, where no arrow passes
                ax.text(middle - (0.5 if middle == int(middle) else 0), y + up + 0.01, GLYPH[kind], color=RISK, fontsize=size + 2, ha="center", va="bottom")
    for kind, a, b in g.edges():
        if kind == "hold":
            ax.plot([rank[a[1]], rank[b[1]]], [lane(a[0])] * 2, color=g.agents[a[0]].colour, lw=8, alpha=0.4, solid_capstyle="butt", zorder=2)
        else:
            ax.annotate("", xy=(rank[b[1]], lane(b[0])), xytext=(rank[a[1]], lane(a[0])), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2, shrinkA=6, shrinkB=6), zorder=4)
    for k, p in enumerate(g.provides):
        ax.scatter([rank[p.start]], [lane(p.agent)], marker="o", s=70, color=g.agents[p.agent].colour, zorder=5)
        word(p.agent, p.start, WORDS[0] + (f"\n{_steps(g.hold(k))}" if g.hold(k) > 1 else ""))
    for u in g.uses:
        ax.scatter([rank[u.start]], [lane(u.agent)], marker="D", s=60, color=g.agents[u.agent].colour, zorder=5)
        word(u.agent, u.start, WORDS[1] + (f"\n{_steps(u.end - u.start)}" if u.end - u.start > 1 else ""))
    ax.set_xlim(-0.5, width - 0.4)
    ax.set_ylim(-1.15, lane(0) + 1.0)
    ax.set_xticks([])
    ax.set_yticks([lane(i) for i in range(n)], [a.name for a in g.agents], fontsize=size + 1)
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.annotate("", xy=(width - 0.45, -1.1), xytext=(-0.45, -1.1), arrowprops=dict(arrowstyle="->", color="#999999", lw=0.8))
    ax.text(width - 0.45, -1.06, "time", color="#999999", fontsize=size, ha="right", va="bottom")


def legend(fig, size: float = 9.0, **where):
    mark = lambda **kw: plt.Line2D([], [], **{"color": "#555555", **kw})  # noqa: E731
    fig.legend(
        [mark(marker="o", ls=""), mark(lw=8, alpha=0.4), mark(marker="D", ls=""), mark(marker="s", ls=""), mark(lw=1.2, marker=">", markevery=[1]),
         mark(marker=f"${GLYPH['fatal']}$", ls="", color=RISK, markersize=size), mark(marker=f"${GLYPH['dead end']}$", ls="", color=RISK, markersize=size + 1)],
        LEGEND, ncol=4, fontsize=size, frameon=False, **where,
    )  # fmt: skip


if __name__ == "__main__":
    graphs = {name: from_layout(layouts.hand_written(name)) for name in layouts.HAND_WRITTEN}
    OUT.mkdir(parents=True, exist_ok=True)
    width = max(len(g.times()) for g in graphs.values())
    for i, (name, g) in enumerate(graphs.items()):
        fig, ax = plt.subplots(figsize=(4.0, 2.5))
        panel(ax, g, width)
        fig.tight_layout(pad=0.3)
        fig.savefig(OUT / f"{i}-{name}.png", dpi=200)
        plt.close(fig)
    fig = plt.figure(figsize=(11.5, 0.7))
    legend(fig, loc="center")
    fig.savefig(OUT / "legend.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("diagrams written in", OUT)
