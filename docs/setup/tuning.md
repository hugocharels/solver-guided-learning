# Tuning of the learners

[Home](../../README.md) / [Experimental setup](setup.md)

The settings of the plain learner are searched first, scored on the validation layouts; every method of a learner then runs with the setting kept.

## Why

The first runs used learner settings chosen by hand. For the main experiment the plain learner is tuned first, and every method of a learner then runs with the setting kept: an intervention is not allowed its own learner settings.

## How

A random search per learner, on the task of [RQ1](../experiments/rq1-generalization.md) with the plain learner on the environment reward: 2,000,000 steps, 500 training layouts, evaluation on the 500 validation layouts.

- 20 settings per learner on seed 100: setting 0 is the earlier hand-set one, the 19 others are drawn at random with a fixed seed (for DQN, VDN and QMIX over the learning rate, the target update, the batch size, the memory size, the length of the fall of random actions and the discount, and the size of the mixer for QMIX; IPPO and MAPPO have their own list);
- the three best of each learner are run on seeds 101 and 102;
- the setting with the best mean over the three seeds is kept.

The score is joint success on the validation layouts, mean of the last five evaluations (the exit rate for IPPO, whose plain learner never reaches 0.01). 130 runs in all, finished; one run of IPPO on seed 100 (setting 10) was cut and is missing.

## Settings kept

| Learner | Setting | Learning rate | Target update (tau) | Batch | Memory | Mixer | Mean of 3 seeds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DQN | 12 | 1.93e-4 | 0.0488 | 64 | 200,000 | | 0.52 |
| VDN | 16 | 7.04e-5 | 0.0323 | 128 | 50,000 | | 0.44 |
| QMIX | 8 | 1.7e-4 | 0.0344 | 32 | 50,000 | 128 | 0.25 |

All three: discount 0.99, random actions falling to their floor over the first quarter of the run.

The scores of every setting are in [`results/tuning/ranking.csv`](../../results/tuning/ranking.csv), written from the runs' evaluations by [`results/tuning/rank.py`](../../results/tuning/rank.py).

IPPO and MAPPO were tuned too, and their plain learner learns almost nothing with any of the 20 settings (best mean of three seeds: 0.01 exit rate for IPPO, 0.09 joint success for MAPPO). They are left out of [RQ1](../experiments/rq1-generalization.md) for now.

## Short runs keep the hand-set settings

The settings above were chosen on runs of 2,000,000 steps. In the check below, on VDN, they learn much less in 50,000 steps on one layout than the earlier hand-set settings, so for now the [short runs](../experiments/rq2-short-runs.md) keep the hand-set settings (for VDN: learning rate 5e-4, tau 0.01, batch 64, random actions at their floor after a tenth of the run).

The check behind this choice, an indication and not a test: VDN on 10 validation layouts, 3 seeds, 50,000 steps, share of the run during which the layout is solved (30 runs a cell). Table and script: [`results/short-run-settings/`](../../results/short-run-settings).

| Method | Hand-set settings | Tuned settings |
| --- | --- | --- |
| Demonstration replay | 0.70 | 0.10 |
| Demonstration replay, joint exit only | 0.75 | 0.14 |
| Plain | 0.18 | 0.00 |
| Plain, joint exit only | 0.16 | 0.01 |

## Code

Experiment `tuning` in [`sgl/experiments.py`](../../sgl/experiments.py), with `SEARCH`, `setting`, `BEST_THREE`, `KEPT` and `HAND_SET`; the defaults of each learner are in [`sgl/learners.py`](../../sgl/learners.py).

## See also

- [The layouts](../problem/layouts.md)
