# RQ2: short runs on one layout

[Home](../../README.md) / [Experiments](experiments.md)

Each method trained on one layout in a short run, to see how fast that layout is learned.

- **Answers:** RQ2

## Design

- **Task.** Each run trains one learner with one method on one of the eight hand-written layouts for 50,000 steps ([the layouts](../problem/layouts.md)).
- **Evaluation.** Every 1,000 steps the greedy policy plays the layout once ([metrics](../setup/metrics.md)).
- **Methods.** The plain learner, "plain, dead-end termination", the five reward terms, jump-start, the reverse curriculum and the data intervention of the learner, each on both rewards. Termination is only in the second baseline.
- **Learners.** DQN, VDN and QMIX since 23 December 2026, as in RQ1 (the runs made before also have IPPO and MAPPO), with the hand-set settings ([why](../setup/tuning.md)).
- **Potentials.** [$T^*$ shaping](../interventions/tstar-shaping.md) and the [crossings potential](../interventions/crossings-potential.md) use the learner's discount (0.99) in these runs, not 1.
- **Size.** 480 runs a seed, 10 seeds (20 were planned until 23 December 2026). 60 generated layouts with two seeds each are to be added: 7,200 runs, not coded.

## State

About 10,000 runs are finished, those of IPPO and MAPPO included. Paused until [the short runs are tuned](../setup/tuning.md#tuning-of-the-short-runs-planned): the runs of a learner are kept if it keeps the hand-set setting, except those of $T^*$ shaping and the crossings potential, which were made with discount 0.99 and are to be made again with discount 1.

## Results

None reported here: the comparisons are tested only when every seed is finished.

## Code

Experiment `rq2-short-runs` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq2-short-runs`.

## Tables and figures

The table of the runs, the script that draws the figures and the figures are in [`results/rq2-short-runs/`](../../results/rq2-short-runs).

## See also

- [RQ2: where](../questions/rq2-where.md)
- [The layouts](../problem/layouts.md)
