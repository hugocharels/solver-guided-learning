"""The properties of the layouts, without any training, and the worked example of the article.

    uv run figures/layout_properties.py

layout-properties.csv  the nine properties (sgl/properties.py) of the first 600 generated training layouts (random
                       play on the first 200 only, 300 episodes each) and of the eight hand-written layouts
layout-properties.png  how four of them are spread over the generated layouts: one bar chart each
layout-example/        the solver's shortest solution of generated layout 151, one picture per step
No test layout is read.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from lle import Action, World  # noqa: E402
from PIL import Image  # noqa: E402

from sgl import layouts, properties, solver  # noqa: E402

HERE = Path(__file__).parent
N, N_PLAY, EPISODES = 600, 200, 300
EXAMPLE = 151  # short, and nobody waits: each property can be read off one picture of its solution
DRAWN = {"length of the solution": "steps", "temptation": "steps", "dead ends in random play": "share of the random episodes", "deaths in random play": "share of the random episodes"}


def row(layout: str, play: bool) -> dict:
    return properties.of(layout) | (properties.random_play(layout, EPISODES) if play else {})


generated = [row(layout, i < N_PLAY) for i, layout in enumerate(layouts.split("train", size=N))]
written = {name.replace("-", " "): row(layouts.hand_written(name), True) for name in layouts.HAND_WRITTEN}
columns = [*generated[0]]
with open(HERE / "layout-properties.csv", "w", newline="") as f:
    table = csv.writer(f)
    table.writerow(["source", "layout", *columns])
    table.writerows(["generated", i, *(r.get(c, "") for c in columns)] for i, r in enumerate(generated))
    table.writerows(["hand-written", name, *(r.get(c, "") for c in columns)] for name, r in written.items())
for c in columns:  # the ranges written in the article's table of properties
    values = np.array([g[c] for g in generated if c in g], dtype=float)
    print(f"{c:<26} {values.min():g} to {values.max():g}, median {np.median(values):g}")

fig, axes = plt.subplots(1, len(DRAWN), figsize=(12, 3.1))
for ax, (c, unit) in zip(axes, DRAWN.items()):
    values = np.array([g[c] for g in generated if c in g], dtype=float)
    whole = unit == "steps"
    ax.hist(values, bins=np.arange(values.min() - 0.5, values.max() + 1.5) if whole else np.linspace(0, 1, 21), color="#8a8a8a")
    ax.set_title(f"{c}\n({len(values)} layouts)", fontsize=10)
    ax.set_xlabel(unit, fontsize=9)
    ax.tick_params(labelsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
axes[0].set_ylabel("number of layouts", fontsize=9.5)
fig.tight_layout()
fig.savefig(HERE / "layout-properties.png", dpi=160)

example = layouts.generated(EXAMPLE)
world = World(example)
plan = solver.plan(world, solver.t_star_of(example))
folder = HERE / "layout-example"
folder.mkdir(exist_ok=True)
world.reset()
for step, joint in enumerate([None, *plan]):
    if joint is not None:
        world.step([Action(a) for a in joint])
    picture = Image.fromarray(world.get_image())
    picture.resize((picture.width * 3, picture.height * 3), Image.NEAREST).save(folder / f"step-{step}.png")
print("written: layout-properties.csv, layout-properties.png, layout-example/ (layout", EXAMPLE, "in", len(plan), "steps)")
