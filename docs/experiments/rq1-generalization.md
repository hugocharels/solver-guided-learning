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

Running since 18 December 2026 on the workstation, one seed after the other. Seeds 0 to 6 are finished (371 runs, none failed); seed 7 is running (22 December). IPPO and MAPPO are left out for now: their plain learner learns almost nothing with any setting tried ([tuning](../setup/tuning.md)).

The score is on the validation layouts for now. The final policy of each run is evaluated on the test layouts once the ten seeds are finished (`final --on test` in [`sgl/results.py`](../../sgl/results.py)).

## Results

**Seven seeds of ten, so indications only.** No test is made before the ten seeds are finished ([`tests.csv`](../../results/rq1/tests.csv) says "pending" for the 22 comparisons).

![Joint success at the end of training, seven seeds](../../results/rq1/final.png)

Joint success on the 500 validation layouts, mean of the last five evaluations and of seeds 0 to 6, with the same on the 500 layouts a run trains on in brackets ([`summary.csv`](../../results/rq1/summary.csv)). Sorted by the mean of the learners.

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| crossings potential, joint exit only | 0.63 (0.92) | 0.66 (0.95) | 0.69 (0.92) | 0.66 |
| reverse curriculum | 0.64 (0.92) | 0.65 (0.92) | 0.63 (0.88) | 0.64 |
| crossings potential | 0.60 (0.90) | 0.59 (0.91) | 0.62 (0.89) | 0.60 |
| step penalty, joint exit only | 0.59 (0.90) | 0.57 (0.94) | 0.60 (0.92) | 0.59 |
| cooperation bonus | 0.57 (0.89) | 0.56 (0.90) | 0.60 (0.89) | 0.58 |
| jump-start | 0.60 (0.86) | 0.52 (0.73) | 0.59 (0.80) | 0.57 |
| T* shaping | 0.56 (0.92) | 0.51 (0.93) | 0.61 (0.93) | 0.56 |
| step penalty | 0.57 (0.88) | 0.57 (0.89) | 0.50 (0.75) | 0.55 |
| PBRS | 0.49 (0.89) | 0.54 (0.92) | 0.59 (0.90) | 0.54 |
| plain, dead-end termination | 0.55 (0.90) | 0.43 (0.85) | 0.59 (0.87) | 0.52 |
| cooperation bonus, joint exit only | 0.46 (0.88) | 0.51 (0.91) | 0.54 (0.80) | 0.50 |
| T* shaping, joint exit only | 0.39 (0.90) | 0.48 (0.93) | 0.61 (0.93) | 0.50 |
| plain | 0.56 (0.86) | 0.45 (0.77) | 0.34 (0.57) | 0.45 |
| demonstration replay | 0.62 (0.92) | 0.16 (0.35) | 0.44 (0.65) | 0.41 |
| DQfD | not run | 0.32 (0.71) | 0.38 (1.00) | 0.35 |
| PBRS, joint exit only | 0.18 (0.39) | 0.42 (0.87) | 0.34 (0.56) | 0.31 |
| imitation only | 0.22 (1.00) | 0.17 (1.00) | 0.24 (1.00) | 0.21 |
| plain, joint exit only | 0.05 (0.11) | 0.26 (0.58) | 0.06 (0.13) | 0.12 |

What these seven seeds show, to check on the next ones:

- Every method learns its training layouts better than the validation layouts: most are near 0.9 on the first and 0.5 to 0.7 on the second.
- On the environment reward the reverse curriculum, jump-start, T* shaping, the crossings potential, the cooperation bonus and the step penalty are above the plain learner on the three learners. On DQN the lead of T* shaping, the cooperation bonus and the step penalty is less than 0.02. PBRS on DQN (0.49 against 0.56) and "plain, dead-end termination" on VDN (0.43 against 0.45) are below it.
- Pairs of learner and seed in which a method is above the plain learner on its reward, of 21: reverse curriculum 21, crossings potential 20, jump-start 20; on joint exit only, where plain is low (0.12), crossings potential, step penalty and T* shaping 21, cooperation bonus 20, PBRS 19.
- The data interventions fail in some runs. Demonstration replay ends at 0.11 or below in seven of its 21 runs: VDN in seeds 0, 1, 3, 4 and 6 (0.06, 0.00, 0.00, 0.10 and 0.11, against 0.38 and 0.48 in seeds 2 and 5) and QMIX in seeds 1 and 5 (0.00, against 0.60 to 0.64). On its own training layouts it is at 0.00 in four of them (VDN seeds 1 and 3, QMIX seeds 1 and 5) and at 0.15 to 0.30 in the three others. DQfD on VDN ends at 0.00 in seeds 1 and 5 (0.39 to 0.49 in the others). On DQN replay is at 0.59 to 0.64 in the seven seeds. A check outside the study, on seeds 0 and 1: with the gradient norm clipped at 10, replay on QMIX learns in both seeds (0.64 and 0.63) and replay on VDN still does not (0.03 and 0.00); with DQN's settings, replay on VDN learns in both (0.59 and 0.58); with VDN's settings and DQN's learning rate alone, it learns too (0.60 and 0.47), and with DQN's batch size, target rate or memory alone it does not (0.05 and 0.02; 0.00 and 0.00; 0.00 and 0.00). So the failure on VDN comes with VDN's learning rate (7.04e-5, against 1.93e-4 for DQN); why is not known. Raising VDN's learning rate to DQN's for every method does not help the others (also outside the study, VDN, seeds 0 and 1, validation joint success, new rate against the chosen one): plain 0.00 and 0.01 against 0.37 and 0.56, crossings potential on joint exit only 0.24 and 0.19 against 0.67 and 0.64, jump-start 0.18 and 0.03 against 0.59 and 0.57, reverse curriculum 0.13 and 0.59 against 0.69 and 0.65, T* shaping 0.40 and 0.39 against 0.52 and 0.43; crossings potential 0.60 and 0.04 against 0.50 and 0.60, DQfD 0.41 and 0.00 against 0.44 and 0.00. So the replay failure on VDN is kept as a result, not fixed by changing the setting.
- A second setting per learner, outside the study, one seed (seed 0): with the best setting of the tuning that was not kept, T* shaping, the crossings potential, jump-start, the reverse curriculum and demonstration replay are all above plain on the three learners. In that order, against plain: DQN 0.58, 0.60, 0.66, 0.69, 0.62 against 0.57; VDN 0.62, 0.60, 0.58, 0.62, 0.60 against 0.53; QMIX 0.56, 0.55, 0.58, 0.59, 0.55 against 0.30.
- Imitation only solves all its training layouts (1.00) and generalizes least among the methods that learn.
- The plain learner on joint exit only learns almost nothing: at most 0.04 in twelve of its 21 runs, 0.10 to 0.42 in the nine others.
- Seeds of the same method can be far apart: the plain learner on VDN is at 0.37, 0.56, 0.53, 0.46, 0.58, 0.45 and 0.22.

![Joint success on the validation layouts along training, seven seeds](../../results/rq1/curves.png)

![Fit against generalization, seven seeds](../../results/rq1/fit-vs-generalization.png)

Tables, script and figures: [`results/rq1/`](../../results/rq1). Draw again with `uv run results/rq1/plot.py`. The runs are made on the workstation of the earlier repository: `results/rq1/import_table.py` copies its table here.

## Code

Experiment `rq1` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq1`.

## See also

- [RQ1: effect](../questions/rq1-effect.md)
- [Statistics](../setup/statistics.md)
- [The layouts](../problem/layouts.md)
