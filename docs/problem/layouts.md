# The layouts

[Home](../../README.md) / [Problem](problem.md)

5x5 grids with two agents and one laser, generated and certified to require cooperation, split into training, validation and test layouts.

## The generated layouts

6,000 generated 5x5 layouts with two agents and one laser, each certified to require cooperation. They are split in:

- **training**: layouts 0 to 4,999;
- **validation**: layouts 5,000 to 5,499, used for every choice made during the study;
- **test**: layouts 5,500 to 5,999, used for the final numbers and for no choice.

Used in [RQ1](../experiments/rq1-generalization.md).

## The eight hand-written layouts

Layouts that require cooperation differ in what the agents must do to solve them. Eight hand-written 5x5 layouts each show one difficulty. Agent 0 is red and agent 1 yellow; outlined squares are exits, black tiles are walls.

| Reference | Temptation | Exposure | Detour |
| --- | --- | --- | --- |
| ![reference](../../figures/kinds/0-reference.png) | ![temptation](../../figures/kinds/1-temptation.png) | ![exposure](../../figures/kinds/2-exposure.png) | ![detour](../../figures/kinds/3-detour.png) |

| Hazard | Late help | Mutual dependence | Crossed exit |
| --- | --- | --- | --- |
| ![hazard](../../figures/kinds/4-hazard.png) | ![late help](../../figures/kinds/5-late_help.png) | ![mutual dependence](../../figures/kinds/6-mutual_dependence.png) | ![crossed exit](../../figures/kinds/7-crossed_exit.png) |

| Layout | Shortest solution | What the agents must do | Random play enters a dead end |
| --- | --- | --- | --- |
| Reference | 4 steps | one agent blocks the beam and the other crosses; nothing else | 10% |
| Temptation | 4 steps | the helper starts next to an exit and must not leave before its teammate has crossed | 67% |
| Exposure | 12 steps | the helper must keep blocking while its teammate walks several steps inside the beam | 0.0% |
| Detour | 5 steps | the helper must walk away from the exit next to it to block the beam | 53% |
| Hazard | 5 steps | the helped agent starts next to the beam and must wait until it is blocked | 0.0% |
| Late help | 8 steps | the helper must first walk to a beam that is far from it | 21% |
| Mutual dependence | 4 steps | two lasers: each agent blocks a beam for the other | 0.4% |
| Crossed exit | 6 steps | the helper must block on its teammate's side | 15% |

Last column: the share of episodes that enter a dead end when both agents act uniformly at random (20,000 episodes of 25 steps per layout).

One layout stands for each difficulty, so a result on it says how fast *that layout* is learned, not how a whole type of layout behaves.

Used in [the short runs of RQ2](../experiments/rq2-short-runs.md).

## The six layouts of the dead-end study

Six hand-written 5x5 layouts with one laser: both exits are behind the beam for the helped agent, and the helper is drawn to an exit in its own way. With random actions 59% to 89% of the episodes enter a dead end, against 10% on the reference layout.

| Beside exit | Between exits | Three exits | Exit on path | Hold the beam | Door |
| --- | --- | --- | --- | --- | --- |
| ![beside exit](../../figures/dead_ends/0-beside_exit.png) | ![between exits](../../figures/dead_ends/1-between_exits.png) | ![three exits](../../figures/dead_ends/2-three_exits.png) | ![exit on path](../../figures/dead_ends/3-exit_on_path.png) | ![hold the beam](../../figures/dead_ends/4-hold_the_beam.png) | ![door](../../figures/dead_ends/5-door.png) |

- **Beside exit**: the helper starts one step from an exit.
- **Between exits**: it starts between the two exits.
- **Three exits**: three of its four moves lead to a dead end.
- **Exit on path**: an exit lies on its straight way to the beam.
- **Hold the beam**: it starts in the beam, next to an exit, and must wait.
- **Door**: the beam closes the only door of a wall.

Used in [the dead-end termination study](../experiments/dead-end-study.md).

## Level 6

13x12, four agents, three lasers, without its gems. See [level 6](../experiments/level-6.md).

## Files and code

The layouts are text files in [`layouts/`](../../layouts/README.md), read by [`src/sgl/layouts.py`](../../src/sgl/layouts.py). Their pictures are drawn by [`figures/draw_layouts.py`](../../figures/draw_layouts.py).

## See also

- [Required cooperation](required-cooperation.md)
- [RQ1: generalization](../experiments/rq1-generalization.md)
