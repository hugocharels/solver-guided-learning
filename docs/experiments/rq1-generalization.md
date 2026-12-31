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

The scores and the tests are on the 500 test layouts, opened once on 28 December 2026 for the 530 runs of RQ1 and the 48 of RQ3 (the last five networks of each run). The opening is written in the earlier repository (`results/test-openings.jsonl`). No method and no setting may be changed from what they show.

## Results

**Ten seeds, tested on the test layouts.** Twelve of the 16 comparisons with plain are "better", one is "worse" (imitation only) and three are "not separated" (demonstration replay, DQfD, dead-end termination). The 22 verdicts are the same as on the validation layouts, where the scores are 0.01 to 0.03 higher.

![Joint success at the end of training, ten seeds](../../results/rq1/final.png)

Joint success on the 500 test layouts, mean of the last five networks and of seeds 0 to 9, with the same on the 500 layouts a run trains on in brackets ([`summary.csv`](../../results/rq1/summary.csv)). Sorted by the mean of the learners.

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| crossings potential, joint exit only | 0.60 (0.91) | 0.63 (0.95) | 0.67 (0.93) | 0.63 |
| reverse curriculum | 0.63 (0.92) | 0.63 (0.93) | 0.62 (0.88) | 0.63 |
| crossings potential | 0.59 (0.90) | 0.55 (0.89) | 0.59 (0.89) | 0.58 |
| step penalty, joint exit only | 0.57 (0.90) | 0.55 (0.94) | 0.59 (0.92) | 0.57 |
| cooperation bonus | 0.56 (0.89) | 0.54 (0.90) | 0.59 (0.89) | 0.56 |
| jump-start | 0.58 (0.85) | 0.51 (0.72) | 0.58 (0.81) | 0.56 |
| T* shaping | 0.54 (0.92) | 0.50 (0.93) | 0.59 (0.93) | 0.54 |
| step penalty | 0.56 (0.88) | 0.53 (0.85) | 0.49 (0.75) | 0.53 |
| PBRS | 0.48 (0.89) | 0.52 (0.91) | 0.57 (0.90) | 0.52 |
| plain, dead-end termination | 0.54 (0.90) | 0.39 (0.84) | 0.57 (0.87) | 0.50 |
| cooperation bonus, joint exit only | 0.44 (0.88) | 0.49 (0.91) | 0.55 (0.83) | 0.49 |
| T* shaping, joint exit only | 0.38 (0.89) | 0.46 (0.93) | 0.60 (0.94) | 0.48 |
| demonstration replay | 0.60 (0.91) | 0.21 (0.44) | 0.49 (0.73) | 0.43 |
| plain | 0.54 (0.85) | 0.42 (0.73) | 0.33 (0.56) | 0.43 |
| DQfD | not run | 0.35 (0.80) | 0.37 (1.00) | 0.36 |
| PBRS, joint exit only | 0.18 (0.44) | 0.41 (0.87) | 0.27 (0.48) | 0.29 |
| imitation only | 0.21 (1.00) | 0.16 (1.00) | 0.22 (1.00) | 0.20 |
| plain, joint exit only | 0.05 (0.12) | 0.23 (0.55) | 0.05 (0.12) | 0.11 |

The tests ([`tests.csv`](../../results/rq1/tests.csv), [the rule](../setup/statistics.md)): the difference with plain on the same reward, the learners together, 30 pairs (20 for DQfD).

| Method | Difference (95% interval) | Corrected p | Verdict |
| --- | --- | --- | --- |
| crossings potential, joint exit only | +0.52 (+0.47 to +0.57) | < 0.001 | better |
| step penalty, joint exit only | +0.46 (+0.40 to +0.51) | < 0.001 | better |
| cooperation bonus, joint exit only | +0.38 (+0.31 to +0.45) | < 0.001 | better |
| T* shaping, joint exit only | +0.37 (+0.31 to +0.42) | < 0.001 | better |
| reverse curriculum | +0.20 (+0.15 to +0.25) | < 0.001 | better |
| PBRS, joint exit only | +0.18 (+0.10 to +0.25) | < 0.001 | better |
| crossings potential | +0.15 (+0.10 to +0.19) | < 0.001 | better |
| cooperation bonus | +0.13 (+0.08 to +0.19) | < 0.001 | better |
| jump-start | +0.13 (+0.08 to +0.17) | < 0.001 | better |
| T* shaping | +0.11 (+0.06 to +0.17) | 0.002 | better |
| step penalty | +0.10 (+0.06 to +0.14) | < 0.001 | better |
| PBRS | +0.09 (+0.04 to +0.15) | 0.018 | better |
| plain, dead-end termination | +0.07 (+0.00 to +0.13) | 0.16 | not separated |
| demonstration replay | +0.00 (-0.10 to +0.10) | 1.00 | not separated |
| DQfD | -0.02 (-0.11 to +0.08) | 1.00 | not separated |
| imitation only | -0.23 (-0.28 to -0.18) | < 0.001 | worse |

The two rewards: joint exit only minus the environment reward.

| Method | Difference (95% interval) | Corrected p | Verdict |
| --- | --- | --- | --- |
| crossings potential | +0.06 (+0.03 to +0.09) | < 0.001 | better |
| step penalty | +0.04 (+0.01 to +0.09) | 0.048 | better |
| T* shaping | -0.07 (-0.10 to -0.03) | 0.001 | worse |
| cooperation bonus | -0.07 (-0.11 to -0.04) | < 0.001 | worse |
| PBRS | -0.23 (-0.29 to -0.18) | < 0.001 | worse |
| plain | -0.32 (-0.39 to -0.25) | < 0.001 | worse |

What the ten seeds show (the numbers of single seeds and of the checks outside the study are on the validation layouts):

- Every method learns its training layouts better than the test layouts: most are near 0.9 on the first and 0.5 to 0.7 on the second.
- The gain is not the same on the three learners: most of it is on QMIX and VDN, whose plain learner is lower. On DQN, on the environment reward, only the reverse curriculum (+0.10), demonstration replay (+0.06), the crossings potential (+0.05), jump-start (+0.04), the step penalty (+0.03) and the cooperation bonus (+0.02) have an interval above 0. T* shaping gains nothing there (0.00) and PBRS loses (-0.06, interval -0.08 to -0.03), although both are "better" with the learners together.
- On joint exit only the plain learner is low (0.11), so "better than plain" says less there: PBRS on joint exit only is better than its baseline and still below the plain learner on the environment reward (0.29 against 0.43).
- The reward matters, and not in one direction: the crossings potential and the step penalty do better on joint exit only; plain, T* shaping, the cooperation bonus and PBRS do worse.
- Pairs of learner and seed in which a method is above the plain learner on its reward, of 30: reverse curriculum 30, crossings potential 28, jump-start 28; on joint exit only crossings potential, step penalty and T* shaping 30, cooperation bonus 29, PBRS 26.
- The data interventions fail in some runs. Demonstration replay ends at 0.11 or below in eight of its 30 runs: VDN in seeds 0, 1, 3, 4, 6 and 9 (0.06, 0.00, 0.00, 0.10, 0.11 and 0.04, against 0.38, 0.48, 0.42 and 0.53 in seeds 2, 5, 7 and 8) and QMIX in seeds 1 and 5 (0.00, against 0.60 to 0.65). On its own training layouts it is at 0.00 in four of them (VDN seeds 1 and 3, QMIX seeds 1 and 5) and at 0.07 to 0.30 in the four others. DQfD on VDN ends at 0.00 in seeds 1 and 5 (0.39 to 0.49 in the others). On DQN replay is at 0.59 to 0.64 in the ten seeds. A check outside the study, on seeds 0 and 1: with the gradient norm clipped at 10, replay on QMIX learns in both seeds (0.64 and 0.63) and replay on VDN still does not (0.03 and 0.00); with DQN's settings, replay on VDN learns in both (0.59 and 0.58); with VDN's settings and DQN's learning rate alone, it learns too (0.60 and 0.47), and with DQN's batch size, target rate or memory alone it does not (0.05 and 0.02; 0.00 and 0.00; 0.00 and 0.00). So the failure on VDN comes with VDN's learning rate (7.04e-5, against 1.93e-4 for DQN); why is not known. Raising VDN's learning rate to DQN's for every method does not help the others (also outside the study, VDN, seeds 0 and 1, validation joint success, new rate against the chosen one): plain 0.00 and 0.01 against 0.37 and 0.56, crossings potential on joint exit only 0.24 and 0.19 against 0.67 and 0.64, jump-start 0.18 and 0.03 against 0.59 and 0.57, reverse curriculum 0.13 and 0.59 against 0.69 and 0.65, T* shaping 0.40 and 0.39 against 0.52 and 0.43; crossings potential 0.60 and 0.04 against 0.50 and 0.60, DQfD 0.41 and 0.00 against 0.44 and 0.00. So the replay failure on VDN is kept as a result, not fixed by changing the setting.
- A second setting per learner, outside the study, two seeds (0 and 1): with the best setting of the tuning that was not kept, T* shaping, the crossings potential, jump-start, the reverse curriculum and demonstration replay are above plain on the three learners in both seeds, except T* shaping on VDN in seed 1. In that order, against plain, seed 0: DQN 0.58, 0.60, 0.66, 0.69, 0.62 against 0.57; VDN 0.62, 0.60, 0.58, 0.62, 0.60 against 0.53; QMIX 0.56, 0.55, 0.58, 0.59, 0.55 against 0.30. Seed 1: DQN 0.56, 0.59, 0.61, 0.65, 0.63 against 0.40; VDN 0.48, 0.60, 0.55, 0.63, 0.64 against 0.50; QMIX 0.57, 0.49, 0.61, 0.60, 0.62 against 0.31.
- Imitation only solves all its training layouts (1.00) and generalizes least among the methods that learn.
- The plain learner on joint exit only learns almost nothing: at most 0.04 in 17 of its 30 runs, 0.10 to 0.42 in the 13 others.
- Seeds of the same method can be far apart: the plain learner on VDN is at 0.37, 0.56, 0.53, 0.46, 0.58, 0.45, 0.22, 0.59, 0.10 and 0.52.

![Joint success on the validation layouts along training, ten seeds](../../results/rq1/curves.png)

![Fit against generalization, ten seeds](../../results/rq1/fit-vs-generalization.png)

## Against one baseline, and the gap

Made on 29 December 2026, after the tests, so described and not tested ([`baseline.py`](../../results/rq1/baseline.py), [`baseline.csv`](../../results/rq1/baseline.csv)).

- **One baseline.** The tests take plain on the same reward, and plain on joint exit only barely learns (0.11). Against plain on the environment reward (0.43), nine of the twelve "better" methods stay above: the five reward terms on the environment reward, jump-start, the reverse curriculum, and the crossings potential (+0.20) and the step penalty (+0.14) on joint exit only. On joint exit only T* shaping (+0.05, -0.02 to +0.12) and the cooperation bonus (+0.06, -0.01 to +0.14) are not clearly above, and PBRS is below (-0.14).
- **The gap.** Joint success on the training layouts minus the test layouts: plain 0.29, jump-start 0.24 (it fits less, 0.80), reverse curriculum 0.28, crossings potential on joint exit only 0.30, T* shaping and PBRS 0.38, imitation only 0.80.
- **One value per seed.** The three learners of a seed share their layouts. With the mean of the learners as one value per seed, 15 of the 16 verdicts are the same; dead-end termination becomes better (corrected p 0.03), its gain being all on QMIX. The article keeps the verdict of the test fixed before the results.

- **Still rising.** Between the last five evaluations and the five before (250,000 steps), plain on the environment reward still gains 0.02 on DQN, 0.05 on VDN and 0.08 on QMIX on the validation layouts; the crossings potential on joint exit only 0.01 or less, the reverse curriculum 0.02 or less ([`still-rising.csv`](../../results/rq1/still-rising.csv)). So the tested claim is "more unseen layouts solved after 2,000,000 steps", not "generalizes better".
- **With the solver against without** ([`solver.csv`](../../results/rq1/solver.csv), comparisons chosen after the results). The best method without a solver is the cooperation bonus on the environment reward (0.56).

| With the solver | Without | Difference (95% interval) | Pairs above |
| --- | --- | --- | --- |
| crossings potential | cooperation bonus | +0.01 (-0.01 to +0.04) | 20 of 30 |
| crossings potential, joint exit only | cooperation bonus, joint exit only | +0.14 (+0.11 to +0.18) | 30 of 30 |
| crossings potential, joint exit only | cooperation bonus | +0.07 (+0.05 to +0.09) | 28 of 30 |
| reverse curriculum | cooperation bonus | +0.07 (+0.05 to +0.09) | 26 of 30 |

![Along training: training layouts against validation layouts](../../results/rq1/fit-path.png)

Above the line of plain, a method generalizes better for the same number of training layouts solved: the reverse curriculum and jump-start, on the three learners.

## Better or only faster

On the validation layouts, since only the last five networks of a run are kept. Described, not tested ([`measures.py`](../../results/rq1/measures.py), [`measures.csv`](../../results/rq1/measures.csv)). Every run has the same number of steps, so a method can be ahead because it learns faster. At **equal fit**, a run is read at the first evaluation where it solves as many of its training layouts as plain does at the end (same learner, reward and seed).

![At the end of training and at equal fit](../../results/rq1/equal-fit.png)

Difference with plain on the same reward, the learners together. "Steps to 0.5": median number of steps before half of the validation layouts are solved (plain: 1,900,000 on the environment reward, never on joint exit only). The levels 0.3 and 0.5 were chosen after the runs.

| Method | At the end | At equal fit (95% interval) | Runs that reach that fit | Steps to 0.5 |
| --- | --- | --- | --- | --- |
| reverse curriculum | +0.20 | +0.08 (+0.06 to +0.11) | 30 of 30 | 800,000 |
| crossings potential | +0.15 | +0.01 (-0.00 to +0.03) | 30 of 30 | 1,100,000 |
| cooperation bonus | +0.13 | +0.00 (-0.01 to +0.02) | 30 of 30 | 1,150,000 |
| jump-start | +0.12 | +0.08 (+0.06 to +0.11) | 22 of 30 | 850,000 |
| T* shaping | +0.12 | -0.04 (-0.07 to -0.02) | 30 of 30 | 1,100,000 |
| PBRS | +0.10 | -0.01 (-0.04 to +0.02) | 30 of 30 | 1,025,000 |
| step penalty | +0.09 | +0.01 (-0.01 to +0.03) | 29 of 30 | 1,425,000 |
| plain, dead-end termination | +0.08 | -0.05 (-0.07 to -0.03) | 26 of 30 | 1,300,000 |
| demonstration replay | -0.00 | -0.04 (-0.08 to -0.01) | 22 of 30 | 725,000 |
| DQfD | -0.01 | -0.19 (-0.26 to -0.11) | 18 of 20 | never |
| imitation only | -0.23 | -0.27 (-0.32 to -0.22) | 30 of 30 | never |
| crossings potential, joint exit only | +0.54 | +0.11 (+0.07 to +0.16) | 30 of 30 | 600,000 |
| step penalty, joint exit only | +0.47 | +0.02 (+0.01 to +0.04) | 30 of 30 | 1,250,000 |
| cooperation bonus, joint exit only | +0.40 | +0.08 (+0.05 to +0.11) | 29 of 30 | 1,125,000 |
| T* shaping, joint exit only | +0.38 | +0.04 (+0.02 to +0.05) | 30 of 30 | 1,400,000 |
| PBRS, joint exit only | +0.19 | +0.04 (+0.02 to +0.06) | 25 of 30 | never |

- On the environment reward only the reverse curriculum and jump-start keep a clear gain. The crossings potential, the cooperation bonus, the step penalty and PBRS are within 0.02 of plain: mostly faster, not better.
- Jump-start reaches the fit of plain in 22 of 30 runs only, and its value is the mean of those runs.
- On joint exit only the fit compared is low (0.27 on average), so these differences say less.
- With each curve averaged over five evaluations, no difference changes by more than 0.02.

**How the evaluation episodes end** (last evaluation, [`outcomes.csv`](../../results/rq1/outcomes.csv)). Plain on the environment reward leaves an agent behind in 0.37 of the validation layouts; every intervention lowers this. On joint exit only plain mostly runs out of time with nobody out (0.49). Imitation only dies most (0.37).

![How the evaluation episodes end](../../results/rq1/outcomes.png)

Tables, script and figures: [`results/rq1/`](../../results/rq1). Draw again with `uv run results/rq1/plot.py` and `uv run results/rq1/measures.py`. The runs are made on the workstation of the earlier repository: `results/rq1/import_table.py` copies its tables here.

## Code

Experiment `rq1` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq1`.

## See also

- [RQ1: effect](../questions/rq1-effect.md)
- [Statistics](../setup/statistics.md)
- [The layouts](../problem/layouts.md)
