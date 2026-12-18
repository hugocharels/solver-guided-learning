"""The pictures of the layouts at their start, drawn by LLE: figures/kinds/, figures/dead_ends/ and figures/level6.png.

    uv run figures/draw_layouts.py
"""
from pathlib import Path

from lle import World
from PIL import Image

from sgl import layouts

HERE = Path(__file__).parent


def draw(layout: str, path: Path, scale: int = 1):
    world = World(layout)
    world.reset()
    image = Image.fromarray(world.get_image())
    image.resize((image.width * scale, image.height * scale), Image.NEAREST).save(path)


for i, name in enumerate(layouts.HAND_WRITTEN):
    draw(layouts.hand_written(name), HERE / "kinds" / f"{i}-{name.replace('-', '_')}.png", scale=4)
for i, name in enumerate(layouts.DEAD_END_STUDY):
    draw(layouts.dead_end_study(name), HERE / "dead_ends" / f"{i}-{name.replace('-', '_')}.png", scale=4)
draw(layouts.level_6(), HERE / "level6.png")
print("pictures written in", HERE)
