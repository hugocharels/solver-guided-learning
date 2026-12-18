"""How easy a dead end is to reach: both agents act uniformly at random on each hand-written layout.

    uv run figures/random_play.py

Writes random-play.csv: for each layout, over 20,000 episodes of 25 steps, the share of the episodes that enter a
dead end (every agent alive, joint success no longer possible) and the share that end with a death
(`sgl.properties.random_play`, with a fixed seed, so the file is the same every time).
"""
import csv
from pathlib import Path

from sgl import layouts, properties

EPISODES = 20_000

rows = []
for study, names, read in (("hand-written", layouts.HAND_WRITTEN, layouts.hand_written), ("dead-end study", layouts.DEAD_END_STUDY, layouts.dead_end_study)):
    for name in names:
        r = properties.random_play(read(name), EPISODES)
        rows.append(dict(study=study, layout=name, dead_end=round(r["dead ends in random play"], 3), death=round(r["deaths in random play"], 3)))
with open(Path(__file__).parent / "random-play.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"{r['study']:15s} {r['layout']:18s} dead end {r['dead_end']:.3f}  death {r['death']:.3f}")
