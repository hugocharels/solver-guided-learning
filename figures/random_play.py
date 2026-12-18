"""How easy a dead end is to reach: both agents act uniformly at random on each hand-written layout.

    uv run figures/random_play.py

Writes random-play.csv: for each layout, over 20,000 episodes of 25 steps, the share of the episodes that enter a
dead end (every agent alive, joint success no longer possible) and the share that end with a death. The episodes are
drawn with a fixed seed, so the file is the same every time.
"""
import csv
import math
import random
from pathlib import Path

from lle import World

from sgl import layouts, solver

EPISODES, SEED = 20_000, 0


def random_play(layout: str) -> dict[str, float]:
    table, world, rng = solver.t_star_of(layout), World(layout), random.Random(SEED)
    dead_end = death = 0
    for _ in range(EPISODES):
        world.reset()
        for _ in range(layouts.TIME_LIMIT):
            world.step([rng.choice(actions) for actions in world.available_actions()])
            state = world.get_state()
            if not all(state.agents_alive):
                death += 1
                break
            t = table[solver.key(state)]
            if t == math.inf:  # a dead end: the episode would go on, but it has entered one
                dead_end += 1
                break
            if t == 0:
                break
    return dict(dead_end=round(dead_end / EPISODES, 3), death=round(death / EPISODES, 3))


rows = [dict(study="hand-written", layout=name) | random_play(layouts.hand_written(name)) for name in layouts.HAND_WRITTEN]
rows += [dict(study="dead-end study", layout=name) | random_play(layouts.dead_end_study(name)) for name in layouts.DEAD_END_STUDY]
with open(Path(__file__).parent / "random-play.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"{r['study']:15s} {r['layout']:18s} dead end {r['dead_end']:.3f}  death {r['death']:.3f}")
