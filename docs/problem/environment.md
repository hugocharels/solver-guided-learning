# The environment (LLE)

[Home](../../README.md) / [Problem](problem.md)

The Laser Learning Environment: a grid world where agents of a colour block the laser of their colour, and die in a laser of another colour.

## The rules

The Laser Learning Environment (LLE, [Molinghen et al. (2025)](../references.md)) is a cooperative grid world. Each agent has a colour, and so does each laser.

- A beam kills an agent of another colour that enters it.
- An agent of the beam's colour can stand in it: the beam is then blocked beyond that agent, and its teammate can cross.
- All steps are joint: the agents act at the same time, each from its own observation.
- Each agent has five actions (stay, north, south, east, west) and observes the grid from its own point of view (the "perspective" observation of LLE).
- LLE also has gems that pay a reward when collected; no layout of this study has any.

![The elements of a layout of LLE](../../figures/lle-annotated.png)

*The elements of a layout (from the environment's documentation). The red agent stands in the red beam and blocks it; the yellow agent can then cross.*

## How an episode ends

At joint success, when an agent dies, or at the time limit (25 steps on a 5x5 layout).

## Scope of the study

Layouts that require cooperation, 5x5, two agents and one laser. Two exceptions: one hand-written layout has two lasers ([the layouts](layouts.md)), and [level 6](../experiments/level-6.md) is 13x12 with four agents and three lasers.

## References

- **Molinghen et al. (2025).** Yannick Molinghen, Raphaël Avalos, Mark Van Achter, Ann Nowé, Tom Lenaerts. *Laser Learning Environment: A New Environment for Coordination-Critical Multi-agent Tasks*. Artificial Intelligence and Machine Learning (BNAIC/Benelearn 2023). <https://doi.org/10.1007/978-3-031-74650-5_8>

## See also

- [Required cooperation](required-cooperation.md)
- [The two rewards](rewards.md)
