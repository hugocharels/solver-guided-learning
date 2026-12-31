# Experiments

[Home](../../README.md)

What is done, running and planned, for the experiments that are in the article or will be. Updated 29 December 2026: change a row when its state changes.

| Experiment | For | State | Runs | Result | Tables |
| --- | --- | --- | --- | --- | --- |
| [Dead-end termination study](dead-end-study.md) | the design: termination is a baseline | done | 600 of 600 (10 seeds) | tested: 13 of 30 better, none worse | [`results/dead-end-study/`](../../results/dead-end-study) |
| [Tuning](../setup/tuning.md) | the setup: learner settings | done | 130 (20 settings x 5 learners on one seed, the three best on two more; one IPPO run cut) | a choice of settings, not a result | [`results/tuning/`](../../results/tuning) |
| [Short-run settings check](../setup/tuning.md#why-the-short-runs-have-their-own-settings) | the setup: settings of the short runs | done | 240 (VDN, 10 layouts, 3 seeds, hand-set and tuned) | an indication: the settings of the long runs are too slow for the short ones | [`results/short-run-settings/`](../../results/short-run-settings) |
| [Tuning of the short runs](../setup/tuning.md#tuning-of-the-short-runs) | the setup: settings of the short runs | done | 840 (20 settings x 3 learners on one seed, the three best and the hand-set one on two more; 10 layouts) | a choice of settings: all three learners change | [`results/short-run-tuning/`](../../results/short-run-tuning) |
| [RQ1: generalization](rq1-generalization.md) | [RQ1](../questions/rq1-effect.md) | done | 530 (ten seeds) | tested on the test layouts: 12 of 16 methods better than plain, 1 worse | [`results/rq1/`](../../results/rq1) |
| RQ1, three times longer | [RQ1](../questions/rq1-effect.md): better, or only faster | running since 29 December 2026 | 36 (plain, crossings potential on both rewards, reverse curriculum x 3 learners x 3 seeds, 6,000,000 steps), then 84 more (seeds 3 to 9) after RQ4 | seeds 0 to 2 described, seeds 3 to 9 to be tested | [`results/rq1-longer/`](../../results/rq1-longer) |
| [RQ2: short runs on one layout](rq2-short-runs.md) | [RQ2](../questions/rq2-where.md) | done | 4,800 (DQN, VDN, QMIX, 10 seeds); 7,200 on the generated layouts | hand-written, tested: 64 of 144 comparisons better than plain, 2 worse; generated, described: four interventions still work on long layouts | [`results/rq2-short-runs/`](../../results/rq2-short-runs), [`results/rq2-generated-layouts/`](../../results/rq2-generated-layouts) |
| RQ2 on the layouts of RQ1 | [RQ2](../questions/rq2-where.md) | done | none: it reads the runs of RQ1 | described, not tested: on joint exit only, the terms around the crossing gain less on long solutions | [`results/rq2-properties/`](../../results/rq2-properties) |
| RQ3: count, then a pilot | [RQ3](../questions/rq3-composition.md) | done | 48 (a pilot of 27, then seven more seeds of the combination that passed) | tested on the test layouts: not separated from the best single intervention | [`results/rq3/`](../../results/rq3) |
| RQ3: one intervention per layout | [RQ3](../questions/rq3-composition.md) | done | 60 (3 learners x 10 seeds, then the same with the same total reward on every layout) | tested on the validation layouts: worse than the best single intervention and than the combination; same total: described, still below | [`results/rq3/`](../../results/rq3) |
| RQ4: generated 7x7 layouts | [RQ4](../questions/rq4-scope.md) | running since 29 December 2026 | 300 (4 kinds of cooperation x plain and the four best interventions x 3 learners x 5 seeds) | 16 tests, fixed before the results | |
| [Level 6](level-6.md) | [RQ4](../questions/rq4-scope.md), a case study | done | 135 (9 methods x 3 learners x 5 seeds) | an indication, not tested | [`results/level-6/`](../../results/level-6) |

## Which code made the runs

The runs above were made with the code of the earlier repository. The experiments of [`sgl/experiments.py`](../../sgl/experiments.py) give each of them exactly the same settings (checked on all 1,093 runs of the five experiments: learner settings, steps, layouts, method and data intervention), so the runs still to make can be made with this repository.
