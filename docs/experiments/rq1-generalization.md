# RQ1: generalization

[Home](../../README.md) / [Experiments](experiments.md)

Each method trained on a pool of layouts and evaluated on layouts it has never seen.

- **Answers:** RQ1

## Design

- **Task.** Each run trains on a pool of 500 generated training layouts for 2,000,000 steps and is evaluated on the 500 validation layouts ([the layouts](../problem/layouts.md)).
- **One pool per seed.** The 5,000 training layouts are cut in ten pools of 500. Seed k trains on pool k, the same for every method, so two methods of a seed are compared on the same layouts ([the paired test](../setup/statistics.md)).
- **Learners.** DQN, VDN and QMIX, each with its [tuned settings](../setup/tuning.md).
- **Methods.** The plain learner on both rewards; "plain, dead-end termination"; the five reward terms on both rewards; and, on the environment reward only, jump-start, the reverse curriculum, demonstration replay, imitation only, and DQfD on VDN and QMIX. No intervention has dead-end termination.
- **Size.** 53 runs a seed, 10 seeds.
- **Tests.** 16 comparisons of a method against plain on its reward, and 6 of joint exit only against the environment reward.

## State

Finished on 24 December 2026: ten seeds, 530 runs, none failed. IPPO and MAPPO are left out for now: their plain learner learns almost nothing with any setting tried ([tuning](../setup/tuning.md)).

The scores and the tests are on the validation layouts for now. The test layouts are not opened: the final policy of each run is evaluated on them once, together with the runs of RQ3 (`final --on test` in [`sgl/results.py`](../../sgl/results.py)), and the tests are made again on those scores.

## Results

**Ten seeds, tested on the validation layouts.** Twelve of the 16 comparisons with plain are "better", one is "worse" (imitation only) and three are "not separated" (demonstration replay, DQfD, dead-end termination). The numbers of the article will be those of the test layouts.

![Joint success at the end of training, ten seeds](../../results/rq1/final.png)

Joint success on the 500 validation layouts, mean of the last five evaluations and of seeds 0 to 9, with the same on the 500 layouts a run trains on in brackets ([`summary.csv`](../../results/rq1/summary.csv)). Sorted by the mean of the learners.

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| crossings potential, joint exit only | 0.62 (0.91) | 0.66 (0.95) | 0.69 (0.93) | 0.66 |
| reverse curriculum | 0.64 (0.92) | 0.65 (0.93) | 0.64 (0.88) | 0.64 |
| crossings potential | 0.61 (0.90) | 0.57 (0.89) | 0.62 (0.89) | 0.60 |
| step penalty, joint exit only | 0.58 (0.90) | 0.57 (0.94) | 0.61 (0.92) | 0.59 |
| cooperation bonus | 0.58 (0.89) | 0.55 (0.90) | 0.60 (0.89) | 0.58 |
| jump-start | 0.59 (0.85) | 0.52 (0.72) | 0.60 (0.81) | 0.57 |
| T* shaping | 0.56 (0.92) | 0.52 (0.93) | 0.61 (0.93) | 0.57 |
| PBRS | 0.50 (0.89) | 0.53 (0.91) | 0.59 (0.90) | 0.54 |
| step penalty | 0.58 (0.88) | 0.55 (0.85) | 0.49 (0.75) | 0.54 |
| plain, dead-end termination | 0.56 (0.90) | 0.41 (0.84) | 0.60 (0.87) | 0.52 |
| cooperation bonus, joint exit only | 0.47 (0.88) | 0.51 (0.91) | 0.57 (0.83) | 0.52 |
| T* shaping, joint exit only | 0.40 (0.89) | 0.48 (0.93) | 0.62 (0.94) | 0.50 |
| plain | 0.56 (0.85) | 0.44 (0.73) | 0.34 (0.56) | 0.44 |
| demonstration replay | 0.62 (0.91) | 0.21 (0.44) | 0.50 (0.73) | 0.44 |
| DQfD | not run | 0.36 (0.80) | 0.39 (1.00) | 0.38 |
| PBRS, joint exit only | 0.20 (0.44) | 0.43 (0.87) | 0.29 (0.48) | 0.30 |
| imitation only | 0.22 (1.00) | 0.18 (1.00) | 0.24 (1.00) | 0.21 |
| plain, joint exit only | 0.05 (0.12) | 0.24 (0.55) | 0.06 (0.12) | 0.12 |

The tests ([`tests.csv`](../../results/rq1/tests.csv), [the rule](../setup/statistics.md)): the difference with plain on the same reward, the learners together, 30 pairs (20 for DQfD).

| Method | Difference (95% interval) | Corrected p | Verdict |
| --- | --- | --- | --- |
| crossings potential, joint exit only | +0.54 (+0.49 to +0.59) | < 0.001 | better |
| step penalty, joint exit only | +0.47 (+0.41 to +0.53) | < 0.001 | better |
| cooperation bonus, joint exit only | +0.40 (+0.33 to +0.47) | < 0.001 | better |
| T* shaping, joint exit only | +0.38 (+0.32 to +0.44) | < 0.001 | better |
| reverse curriculum | +0.20 (+0.14 to +0.25) | < 0.001 | better |
| PBRS, joint exit only | +0.19 (+0.11 to +0.26) | < 0.001 | better |
| crossings potential | +0.15 (+0.11 to +0.20) | < 0.001 | better |
| cooperation bonus | +0.13 (+0.08 to +0.19) | < 0.001 | better |
| jump-start | +0.12 (+0.08 to +0.17) | < 0.001 | better |
| T* shaping | +0.12 (+0.06 to +0.18) | 0.001 | better |
| PBRS | +0.10 (+0.04 to +0.16) | 0.019 | better |
| step penalty | +0.09 (+0.06 to +0.14) | < 0.001 | better |
| plain, dead-end termination | +0.08 (+0.01 to +0.14) | 0.090 | not separated |
| demonstration replay | -0.00 (-0.10 to +0.10) | 1.00 | not separated |
| DQfD | -0.01 (-0.11 to +0.08) | 1.00 | not separated |
| imitation only | -0.23 (-0.28 to -0.17) | < 0.001 | worse |

The two rewards: joint exit only minus the environment reward.

| Method | Difference (95% interval) | Corrected p | Verdict |
| --- | --- | --- | --- |
| crossings potential | +0.06 (+0.03 to +0.09) | < 0.001 | better |
| step penalty | +0.05 (+0.01 to +0.09) | 0.018 | better |
| cooperation bonus | -0.06 (-0.10 to -0.03) | < 0.001 | worse |
| T* shaping | -0.07 (-0.10 to -0.04) | < 0.001 | worse |
| PBRS | -0.24 (-0.30 to -0.17) | < 0.001 | worse |
| plain | -0.33 (-0.40 to -0.26) | < 0.001 | worse |

What the ten seeds show:

- Every method learns its training layouts better than the validation layouts: most are near 0.9 on the first and 0.5 to 0.7 on the second.
- The gain is not the same on the three learners: most of it is on QMIX and VDN, whose plain learner is lower. On DQN, on the environment reward, only the reverse curriculum (+0.08), demonstration replay (+0.06), the crossings potential (+0.05), jump-start (+0.03), the step penalty (+0.02) and the cooperation bonus (+0.02) have an interval above 0. T* shaping gains nothing there (0.00) and PBRS loses (-0.06, interval -0.09 to -0.02), although both are "better" with the learners together.
- On joint exit only the plain learner is low (0.12), so "better than plain" says less there: PBRS on joint exit only is better than its baseline and still below the plain learner on the environment reward (0.30 against 0.44).
- The reward matters, and not in one direction: the crossings potential and the step penalty do better on joint exit only; plain, T* shaping, the cooperation bonus and PBRS do worse.
- Pairs of learner and seed in which a method is above the plain learner on its reward, of 30: reverse curriculum 30, crossings potential 28, jump-start 28; on joint exit only crossings potential, step penalty and T* shaping 30, cooperation bonus 29, PBRS 26.
- The data interventions fail in some runs. Demonstration replay ends at 0.11 or below in eight of its 30 runs: VDN in seeds 0, 1, 3, 4, 6 and 9 (0.06, 0.00, 0.00, 0.10, 0.11 and 0.04, against 0.38, 0.48, 0.42 and 0.53 in seeds 2, 5, 7 and 8) and QMIX in seeds 1 and 5 (0.00, against 0.60 to 0.65). On its own training layouts it is at 0.00 in four of them (VDN seeds 1 and 3, QMIX seeds 1 and 5) and at 0.07 to 0.30 in the four others. DQfD on VDN ends at 0.00 in seeds 1 and 5 (0.39 to 0.49 in the others). On DQN replay is at 0.59 to 0.64 in the ten seeds. A check outside the study, on seeds 0 and 1: with the gradient norm clipped at 10, replay on QMIX learns in both seeds (0.64 and 0.63) and replay on VDN still does not (0.03 and 0.00); with DQN's settings, replay on VDN learns in both (0.59 and 0.58); with VDN's settings and DQN's learning rate alone, it learns too (0.60 and 0.47), and with DQN's batch size, target rate or memory alone it does not (0.05 and 0.02; 0.00 and 0.00; 0.00 and 0.00). So the failure on VDN comes with VDN's learning rate (7.04e-5, against 1.93e-4 for DQN); why is not known. Raising VDN's learning rate to DQN's for every method does not help the others (also outside the study, VDN, seeds 0 and 1, validation joint success, new rate against the chosen one): plain 0.00 and 0.01 against 0.37 and 0.56, crossings potential on joint exit only 0.24 and 0.19 against 0.67 and 0.64, jump-start 0.18 and 0.03 against 0.59 and 0.57, reverse curriculum 0.13 and 0.59 against 0.69 and 0.65, T* shaping 0.40 and 0.39 against 0.52 and 0.43; crossings potential 0.60 and 0.04 against 0.50 and 0.60, DQfD 0.41 and 0.00 against 0.44 and 0.00. So the replay failure on VDN is kept as a result, not fixed by changing the setting.
- A second setting per learner, outside the study, two seeds (0 and 1): with the best setting of the tuning that was not kept, T* shaping, the crossings potential, jump-start, the reverse curriculum and demonstration replay are above plain on the three learners in both seeds, except T* shaping on VDN in seed 1. In that order, against plain, seed 0: DQN 0.58, 0.60, 0.66, 0.69, 0.62 against 0.57; VDN 0.62, 0.60, 0.58, 0.62, 0.60 against 0.53; QMIX 0.56, 0.55, 0.58, 0.59, 0.55 against 0.30. Seed 1: DQN 0.56, 0.59, 0.61, 0.65, 0.63 against 0.40; VDN 0.48, 0.60, 0.55, 0.63, 0.64 against 0.50; QMIX 0.57, 0.49, 0.61, 0.60, 0.62 against 0.31.
- Imitation only solves all its training layouts (1.00) and generalizes least among the methods that learn.
- The plain learner on joint exit only learns almost nothing: at most 0.04 in 17 of its 30 runs, 0.10 to 0.42 in the 13 others.
- Seeds of the same method can be far apart: the plain learner on VDN is at 0.37, 0.56, 0.53, 0.46, 0.58, 0.45, 0.22, 0.59, 0.10 and 0.52.

![Joint success on the validation layouts along training, ten seeds](../../results/rq1/curves.png)

![Fit against generalization, ten seeds](../../results/rq1/fit-vs-generalization.png)

Tables, script and figures: [`results/rq1/`](../../results/rq1). Draw again with `uv run results/rq1/plot.py`. The runs are made on the workstation of the earlier repository: `results/rq1/import_table.py` copies its table here.

## Code

Experiment `rq1` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq1`.

## See also

- [RQ1: effect](../questions/rq1-effect.md)
- [Statistics](../setup/statistics.md)
- [The layouts](../problem/layouts.md)
