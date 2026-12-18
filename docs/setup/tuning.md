# Tuning of the learners

[Home](../../README.md) / [Experimental setup](setup.md)

The settings of the plain learner are searched first, scored on the validation layouts; every method of a learner then runs with the setting kept.

## Why

The first runs used learner settings chosen by hand. For the main experiment the plain learner is tuned first, and every method of a learner then runs with the setting kept: an intervention is not allowed its own learner settings.

## How

A random search per learner, on the task of [RQ1](../experiments/rq1-generalization.md) with the plain learner on the environment reward ([the tuning experiment](../experiments/tuning.md)):

- 20 settings per learner, one seed each;
- the three best are run on two more seeds;
- the setting with the best mean over the three seeds is kept.

The score is joint success on the validation layouts, mean of the last five evaluations.

## Settings kept

| Learner | Learning rate | Target update (tau) | Batch | Memory | Mean of 3 seeds |
| --- | --- | --- | --- | --- | --- |
| DQN | 1.93e-4 | 0.0488 | 64 | 200,000 | 0.52 |
| VDN | 7.04e-5 | 0.0323 | 128 | 50,000 | 0.44 |
| QMIX | 1.7e-4 | 0.0344 | 32 | 50,000 | 0.25 |

All three: discount 0.99, random actions falling to their floor over the first quarter of the run.

IPPO and MAPPO were tuned too, and their plain learner learns almost nothing with any of the 20 settings (best mean of three seeds: 0.01 for IPPO, 0.09 for MAPPO). They are left out of [RQ1](../experiments/rq1-generalization.md) for now.

## Short runs keep the hand-set settings

The settings above were chosen on runs of 2,000,000 steps. In the check below, on VDN, they learn much less in 50,000 steps on one layout than the earlier hand-set settings, so for now the [short runs](../experiments/rq2-short-runs.md) keep the hand-set settings (for VDN: learning rate 5e-4, tau 0.01, batch 64, random actions at their floor after a tenth of the run).

The check behind this choice, an indication and not a test: VDN on 10 validation layouts, 3 seeds, 50,000 steps, share of the run during which the layout is solved (30 runs a cell).

| Method | Hand-set settings | Tuned settings |
| --- | --- | --- |
| Demonstration replay | 0.70 | 0.10 |
| Demonstration replay, joint exit only | 0.75 | 0.14 |
| Plain | 0.18 | 0.00 |
| Plain, joint exit only | 0.16 | 0.01 |

## Code

`SEARCH`, `setting`, `KEPT` and `HAND_SET` in [`sgl/experiments.py`](../../sgl/experiments.py); the defaults of each learner are in [`sgl/learners.py`](../../sgl/learners.py).

## See also

- [The tuning runs](../experiments/tuning.md)
- [The layouts](../problem/layouts.md)
