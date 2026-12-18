# Level 6

[Home](../../README.md) / [Experiments](experiments.md)

The methods on level 6 of LLE: a larger layout with four agents and several lasers.

- **Answers:** RQ4

## The layout

Level 6 of LLE is 13x12 with four agents and three lasers. Its four gems are removed: a gem rewards something other than joint success and adds steps. The solver's shortest solution has 21 steps, with six crossings of a blocked beam. It is one layout, so this experiment measures fit only.

![Level 6 of LLE without its gems](../../figures/level-6.png)

## The solver

$T^*$ is computed once for every placement of the four agents (about $3.6 \times 10^8$ states), backwards from the goal states, and kept in a file the runs share ([the solver](../problem/solver.md); code: [`sgl/dense_solver.py`](../../sgl/dense_solver.py)).

## Design

- 1,000,000 steps, an evaluation every 10,000 steps on the level itself, time limit 78.
- The learner settings are those of the level 6 experiment of Yannick Molinghen's PhD thesis (not in the references yet); they are not tuned here.
- DQN, VDN and QMIX, five seeds, nine methods: plain, $T^*$ shaping on both rewards, the crossings potential, the cooperation bonus, the step penalty, PBRS, jump-start and the reverse curriculum.

Two reward terms were set on this level: the two potentials use discount 1, a choice that comes from this level and is now the rule for the new runs ([why](../interventions/tstar-shaping.md)), and the step penalty is divided so that an episode in which nothing is done costs what it costs on a 5x5 layout.

## State

Five seeds finished on three learners. Not tested.

## Results

An indication only (five seeds, no test). Evaluations passed of the 100 made during training, mean of the five seeds: 67 means solved at 67 of the 100 evaluations, not a success rate of 67% at the end.

| Method | DQN | VDN | QMIX |
| --- | --- | --- | --- |
| $T^*$ shaping, joint exit only | 67 | 64 | 70 |
| $T^*$ shaping | 41 | 62 | 61 |
| Crossings potential | 57 | 63 | 56 |
| Reverse curriculum | 12 | 60 | 59 |
| Jump-start | 65 | 26 | 1 |
| PBRS | 7 | 43 | 14 |
| Plain, cooperation bonus, step penalty | 0 | 0 | 0 |

IPPO and MAPPO are not in these seeds: in a first seed (an indication) their plain learner almost never got an agent out in training. That first seed also ran the data interventions and "plain, dead-end termination" on level 6; their rows are in the table of [`results/level-6/`](../../results/level-6) but are not reported, and those runs (with MAPPO's critic on the state) cannot be made with this repository.

## Code

Experiment `level-6` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list level-6`.

## Tables and figures

The table of the runs, the script that draws the figures and the figures are in [`results/level-6/`](../../results/level-6).

## See also

- [RQ4: scope](../questions/rq4-scope.md)
- [The environment (LLE)](../problem/environment.md)
