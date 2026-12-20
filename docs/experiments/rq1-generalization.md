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

Running since 18 December 2026 on the workstation, one seed after the other. Seeds 0 to 2 are finished (159 runs, none failed); seed 3 is running (20 December). IPPO and MAPPO are left out for now: their plain learner learns almost nothing with any setting tried ([tuning](../setup/tuning.md)).

The score is on the validation layouts for now. The final policy of each run is evaluated on the test layouts once the ten seeds are finished (`final --on test` in [`sgl/results.py`](../../sgl/results.py)).

## Results

**Three seeds of ten, so indications only.** No test is made before the ten seeds are finished ([`tests.csv`](../../results/rq1/tests.csv) says "pending" for the 22 comparisons).

![Joint success at the end of training, three seeds](../../results/rq1/final.png)

Joint success on the 500 validation layouts, mean of the last five evaluations and of seeds 0 to 2, with the same on the 500 layouts a run trains on in brackets ([`summary.csv`](../../results/rq1/summary.csv)). Sorted by the mean of the learners.

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| crossings potential, joint exit only | 0.61 (0.92) | 0.66 (0.95) | 0.69 (0.93) | 0.65 |
| reverse curriculum | 0.66 (0.92) | 0.66 (0.92) | 0.63 (0.88) | 0.65 |
| crossings potential | 0.59 (0.89) | 0.59 (0.91) | 0.65 (0.91) | 0.61 |
| jump-start | 0.59 (0.86) | 0.58 (0.81) | 0.59 (0.81) | 0.59 |
| step penalty, joint exit only | 0.59 (0.88) | 0.59 (0.94) | 0.57 (0.91) | 0.58 |
| T* shaping | 0.56 (0.92) | 0.54 (0.93) | 0.62 (0.94) | 0.57 |
| cooperation bonus | 0.55 (0.89) | 0.57 (0.91) | 0.59 (0.89) | 0.57 |
| PBRS | 0.50 (0.89) | 0.58 (0.93) | 0.60 (0.90) | 0.56 |
| step penalty | 0.54 (0.86) | 0.57 (0.89) | 0.47 (0.71) | 0.53 |
| plain, dead-end termination | 0.55 (0.89) | 0.43 (0.86) | 0.59 (0.88) | 0.52 |
| T* shaping, joint exit only | 0.41 (0.89) | 0.44 (0.93) | 0.59 (0.93) | 0.48 |
| cooperation bonus, joint exit only | 0.45 (0.88) | 0.49 (0.91) | 0.42 (0.63) | 0.46 |
| plain | 0.53 (0.84) | 0.49 (0.81) | 0.34 (0.55) | 0.45 |
| demonstration replay | 0.61 (0.91) | 0.15 (0.34) | 0.42 (0.62) | 0.39 |
| DQfD | not run | 0.30 (0.67) | 0.37 (1.00) | 0.34 |
| PBRS, joint exit only | 0.16 (0.35) | 0.39 (0.86) | 0.22 (0.41) | 0.26 |
| imitation only | 0.21 (1.00) | 0.18 (1.00) | 0.24 (1.00) | 0.21 |
| plain, joint exit only | 0.01 (0.03) | 0.13 (0.34) | 0.09 (0.18) | 0.07 |

What these three seeds show, to check on the next ones:

- Every method learns its training layouts better than the validation layouts: most are near 0.9 on the first and 0.5 to 0.7 on the second.
- On the environment reward the reverse curriculum, jump-start, T* shaping, the crossings potential, the cooperation bonus and the step penalty are above the plain learner on the three learners. PBRS on DQN (0.50 against 0.53) and "plain, dead-end termination" on VDN (0.43 against 0.49) are below it.
- The data interventions fail in some runs. Demonstration replay ends near 0 in three of its nine runs, on the validation layouts and on its own training layouts: VDN in seeds 0 and 1 (0.06 and 0.00, against 0.38 in seed 2) and QMIX in seed 1 (0.00, against 0.62 and 0.64). DQfD on VDN ends at 0.00 in seed 1 (0.44 and 0.46 in the others). On DQN replay is at 0.59 to 0.62 in the three seeds. A check outside the study, on seeds 0 and 1: with the gradient norm clipped at 10, replay on QMIX learns in both seeds (0.64 and 0.63) and replay on VDN still does not (0.03 and 0.00); with DQN's settings, replay on VDN learns in both (0.59 and 0.58). So the failure on VDN comes with VDN's chosen settings; which of them is not known.
- Imitation only solves all its training layouts (1.00) and generalizes least among the methods that learn.
- The plain learner on joint exit only learns almost nothing: at most 0.02 in five of its nine runs, 0.10 to 0.30 in the four others.
- Seeds of the same method can be far apart: the plain learner on VDN is at 0.37, 0.56 and 0.53.

![Joint success on the validation layouts along training, three seeds](../../results/rq1/curves.png)

![Fit against generalization, three seeds](../../results/rq1/fit-vs-generalization.png)

Tables, script and figures: [`results/rq1/`](../../results/rq1). Draw again with `uv run results/rq1/plot.py`. The runs are made on the workstation of the earlier repository: `results/rq1/import_table.py` copies its table here.

## Code

Experiment `rq1` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq1`.

## See also

- [RQ1: effect](../questions/rq1-effect.md)
- [Statistics](../setup/statistics.md)
- [The layouts](../problem/layouts.md)
