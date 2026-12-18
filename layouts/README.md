# Layouts

[Home](../README.md)

The layouts of the study, as text files in the format of LLE. They are described in [the layouts](../docs/problem/layouts.md) and read by [`src/sgl/layouts.py`](../src/sgl/layouts.py).

| Path | What it is |
| --- | --- |
| `generated/0000.txt` to `5999.txt` | 6,000 generated 5x5 layouts with two agents and one laser, all different, each certified to require cooperation. Training: 0 to 4,999. Validation: 5,000 to 5,499. Test: 5,500 to 5,999. |
| `hand-written/` | Eight 5x5 layouts, one per difficulty. |
| `dead-end-study/` | Six 5x5 layouts where a dead end is easy to reach. |
| `level-6.txt` | Level 6 of LLE without its gems: 13x12, four agents, three lasers. |

In a file, `S0` and `S1` are the starts of the agents, `X` an exit, `@` a wall, `.` an empty tile, and `L0E` a laser of the colour of agent 0 that points east.

The generated layouts were drawn by LLE's generator with seeds 0, 1, 2, ..., one per layout, duplicates skipped. `uv run python -m sgl.layouts` draws them again and compares them with the files.

The test layouts are for the final numbers only: the code gives them only when asked with `open_test=True`.
