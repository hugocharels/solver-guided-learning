# The solver

[Home](../../README.md) / [Problem](problem.md)

Gives, for a state of a layout, $T^*$: the fewest steps left to joint success, or that joint success can no longer be reached.

## What it gives

The solver that certifies a layout is exhaustive: a state is the positions of the two agents and who is alive, and a 5x5 layout has a few hundred reachable states. For every state $s$ of a training layout it gives:

- **$T^*(s)$**, the fewest joint steps to joint success, infinite when joint success is no longer possible;
- the **dead ends**: the states where both agents are alive and $T^*$ is infinite, for example after an agent has exited alone while its teammate still needed it;
- **$n(s)$**, the fewest required crossings still to make on a shortest way to joint success;
- **the plan**: from any state, the first joint action, in a fixed order, that leads to a state whose $T^*$ is one lower. The plan of a layout is always the same path.

This information exists only for layouts that were solved, with full access to the layout. Agents that are deployed do not have it.

## Which intervention uses what

| From the solver | Used by |
| --- | --- |
| $T^*$ | [$T^*$ shaping](../interventions/tstar-shaping.md), [jump-start](../interventions/jump-start.md), [reverse curriculum](../interventions/reverse-curriculum.md) |
| Dead ends | [dead-end termination](../interventions/dead-end-termination.md) |
| Crossings left, $n$ | [crossings potential](../interventions/crossings-potential.md), [step penalty](../interventions/step-penalty.md) |
| The plan | [jump-start](../interventions/jump-start.md), [reverse curriculum](../interventions/reverse-curriculum.md), [demonstration replay](../interventions/demonstration-replay.md), [imitation loss](../interventions/imitation-loss.md), [DQfD](../interventions/dqfd.md), [imitation only](../interventions/imitation-only.md) |
| Nothing | [cooperation bonus](../interventions/cooperation-bonus.md), [PBRS](../interventions/pbrs.md) |

## On a larger layout

The exhaustive solver lists the states reached from the start by playing every joint action, which takes too long with four agents. On [level 6](../experiments/level-6.md) $T^*$ is computed once for every placement of the four agents, backwards from the goal states, and kept in a file the runs share.

## Code

[`sgl/solver.py`](../../sgl/solver.py): the exact solver of a small layout. [`sgl/dense_solver.py`](../../sgl/dense_solver.py): the solver of level 6.

## See also

- [Required cooperation](required-cooperation.md)
- [Glossary](../glossary.md)
- [$T^*$ shaping](../interventions/tstar-shaping.md)
