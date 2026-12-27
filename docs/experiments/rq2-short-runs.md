# RQ2: short runs on one layout

[Home](../../README.md) / [Experiments](experiments.md)

Each method trained on one layout in a short run, to see how fast that layout is learned.

- **Answers:** RQ2

## Design

- **Task.** Each run trains one learner with one method on one of the eight hand-written layouts for 50,000 steps ([the layouts](../problem/layouts.md)).
- **Evaluation.** Every 1,000 steps the greedy policy plays the layout once ([metrics](../setup/metrics.md)).
- **Methods.** The plain learner, "plain, dead-end termination", the five reward terms, jump-start, the reverse curriculum and demonstration replay, each on both rewards. Termination is only in the second baseline.
- **Learners.** DQN, VDN and QMIX, as in RQ1, with [settings of their own](../setup/tuning.md#tuning-of-the-short-runs).
- **Potentials.** [$T^*$ shaping](../interventions/tstar-shaping.md) and the [crossings potential](../interventions/crossings-potential.md) use discount 1.
- **Size.** 480 runs a seed, 10 seeds. 60 generated layouts with two seeds each follow: 7,200 runs. They are chosen among the training layouts from their properties only (the D-optimal set for the ranks of eight properties).

## State

The hand-written layouts are done: 4,800 runs, 10 seeds, 0 failed (27 December 2026). They replace the 9,972 runs made with the hand-set settings, which also had IPPO and MAPPO (in the git history). The 60 generated layouts are running.

## Results

Each method against the plain learner on the same reward, on each layout, the three learners together ([the test](../setup/statistics.md#the-test-of-the-experiments-on-one-layout)): of 144 comparisons 64 are better, 2 worse, 78 not separated. Layouts of 8 where a method is better, and the share of the run during which the layout is solved (mean of the layouts and the learners):

| Method | Better, environment reward | Better, joint exit only | Share, environment reward | Share, joint exit only |
| --- | --- | --- | --- | --- |
| Plain | | | 0.34 | 0.27 |
| Plain, dead-end termination | 0 | 0 | 0.43 | 0.28 |
| $T^*$ shaping | 5 | 7 | 0.59 | 0.63 |
| Crossings potential | 0 | 7 | 0.43 | 0.56 |
| Cooperation bonus | 0 | 3 | 0.39 | 0.44 |
| Step penalty | 0 | 4 | 0.35 | 0.45 |
| PBRS | 0 (1 worse) | 0 (1 worse) | 0.41 | 0.26 |
| Jump-start | 6 | 6 | 0.63 | 0.66 |
| Reverse curriculum | 5 | 7 | 0.58 | 0.61 |
| Demonstration replay | 7 | 7 | 0.72 | 0.75 |

![Gain over plain on each layout](../../results/rq2-short-runs/gain.png)

- The largest gains are on late help and crossed exit. On hazard only jump-start and the reverse curriculum are better, on the environment reward, and PBRS is worse on both rewards.
- The crossings potential, the step penalty and the cooperation bonus are better than plain on joint exit only. Plain is weaker on that reward, but the three terms also solve more there in absolute value. The two rewards are not tested against each other.

## Code

Experiment `rq2-short-runs` in [`sgl/experiments.py`](../../sgl/experiments.py). It still has the earlier design (five learners, hand-set settings, the learner's discount): the runs shown here come from batch `rq2short` of the earlier repository. List its runs with `uv run python -m sgl.experiments list rq2-short-runs`.

## Tables and figures

The table of the runs, the tests, the scripts and the figures are in [`results/rq2-short-runs/`](../../results/rq2-short-runs).

## See also

- [RQ2: where](../questions/rq2-where.md)
- [The layouts](../problem/layouts.md)
