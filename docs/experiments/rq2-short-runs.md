# RQ2: short runs on one layout

[Home](../../README.md) / [Experiments](experiments.md)

Each method trained on one layout in a short run, to see how fast that layout is learned.

- **Answers:** RQ2

## Design

- **Task.** Each run trains one learner with one method on one of the eight hand-written layouts for 50,000 steps ([the layouts](../problem/layouts.md)).
- **Evaluation.** Every 1,000 steps the greedy policy plays the layout once ([metrics](../setup/metrics.md)).
- **Methods.** The plain learner, "plain, dead-end termination", the five reward terms, jump-start, the reverse curriculum and the data intervention of the learner, each on both rewards. Termination is only in the second baseline.
- **Learners.** DQN, VDN and QMIX since 23 December 2026, as in RQ1 (the runs made before also have IPPO and MAPPO), with [settings of their own](../setup/tuning.md#tuning-of-the-short-runs); the runs shown below were made with the hand-set ones.
- **Potentials.** [$T^*$ shaping](../interventions/tstar-shaping.md) and the [crossings potential](../interventions/crossings-potential.md) use discount 1; the runs shown below used the learner's (0.99).
- **Size.** 480 runs a seed, 10 seeds (20 were planned until 23 December 2026). 60 generated layouts with two seeds each follow: 7,200 runs. They are chosen among the training layouts from their properties only (the D-optimal set for the ranks of eight properties).

## State

The 9,972 runs made with the hand-set settings, those of IPPO and MAPPO included, are the ones the figures show. The [tuning](../setup/tuning.md#tuning-of-the-short-runs) changed the settings of the three learners, so all the runs of the design are being made again since 26 December 2026: the hand-written layouts first, then the generated ones.

## Results

None reported here: the comparisons are tested only when every seed is finished.

## Code

Experiment `rq2-short-runs` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq2-short-runs`.

## Tables and figures

The table of the runs, the script that draws the figures and the figures are in [`results/rq2-short-runs/`](../../results/rq2-short-runs).

## See also

- [RQ2: where](../questions/rq2-where.md)
- [The layouts](../problem/layouts.md)
