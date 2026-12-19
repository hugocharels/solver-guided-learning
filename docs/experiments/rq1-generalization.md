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

Running since 18 December 2026 on the workstation, one seed after the other. Seeds 0 and 1 are finished (106 runs, none failed); seed 2 is running (19 December). IPPO and MAPPO are left out for now: their plain learner learns almost nothing with any setting tried ([tuning](../setup/tuning.md)).

The score is on the validation layouts for now. The final policy of each run is evaluated on the test layouts once the ten seeds are finished (`final --on test` in [`sgl/results.py`](../../sgl/results.py)).

## Results

**Two seeds of ten, so indications only.** No test is made before the ten seeds are finished ([`tests.csv`](../../results/rq1/tests.csv) says "pending" for the 22 comparisons).

![Joint success at the end of training, two seeds](../../results/rq1/final.png)

Joint success on the 500 validation layouts, mean of the last five evaluations and of seeds 0 and 1, with the same on the 500 layouts a run trains on in brackets ([`summary.csv`](../../results/rq1/summary.csv)). Sorted by the mean of the learners.

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| reverse curriculum | 0.67 (0.93) | 0.67 (0.92) | 0.62 (0.86) | 0.65 |
| crossings potential, joint exit only | 0.60 (0.91) | 0.65 (0.95) | 0.69 (0.93) | 0.65 |
| jump-start | 0.60 (0.87) | 0.58 (0.80) | 0.61 (0.81) | 0.60 |
| crossings potential | 0.57 (0.88) | 0.55 (0.89) | 0.64 (0.90) | 0.59 |
| step penalty, joint exit only | 0.56 (0.86) | 0.60 (0.94) | 0.59 (0.92) | 0.58 |
| T* shaping | 0.58 (0.93) | 0.48 (0.92) | 0.62 (0.94) | 0.56 |
| cooperation bonus | 0.54 (0.88) | 0.52 (0.90) | 0.61 (0.89) | 0.56 |
| PBRS | 0.51 (0.89) | 0.55 (0.92) | 0.59 (0.90) | 0.55 |
| plain, dead-end termination | 0.53 (0.88) | 0.44 (0.86) | 0.58 (0.88) | 0.52 |
| cooperation bonus, joint exit only | 0.43 (0.87) | 0.47 (0.90) | 0.62 (0.92) | 0.51 |
| step penalty | 0.53 (0.85) | 0.54 (0.88) | 0.42 (0.65) | 0.50 |
| T* shaping, joint exit only | 0.40 (0.89) | 0.43 (0.92) | 0.59 (0.93) | 0.47 |
| plain | 0.52 (0.82) | 0.46 (0.81) | 0.31 (0.48) | 0.43 |
| demonstration replay | 0.62 (0.91) | 0.03 (0.08) | 0.31 (0.46) | 0.32 |
| DQfD | not run | 0.22 (0.50) | 0.36 (1.00) | 0.29 |
| PBRS, joint exit only | 0.13 (0.27) | 0.35 (0.84) | 0.33 (0.61) | 0.27 |
| imitation only | 0.21 (1.00) | 0.20 (1.00) | 0.24 (1.00) | 0.21 |
| plain, joint exit only | 0.01 (0.04) | 0.15 (0.35) | 0.00 (0.01) | 0.05 |

What these two seeds show, to check on the next ones:

- Every method learns its training layouts better than the validation layouts: most are near 0.9 on the first and 0.5 to 0.7 on the second.
- On the environment reward the reverse curriculum, jump-start, T* shaping, the crossings potential, the cooperation bonus and the step penalty are above the plain learner on the three learners. PBRS on DQN and "plain, dead-end termination" on VDN are within 0.02 below it.
- The data interventions fail in some runs. Demonstration replay ends near 0 in three of its six runs, on the validation layouts and on its own training layouts: VDN in both seeds (0.06 and 0.00) and QMIX in seed 1 (0.00, against 0.62 in seed 0). DQfD on VDN ends at 0.00 in seed 1 (0.44 in seed 0). On DQN replay is at 0.62 in both seeds. Not explained yet.
- Imitation only solves all its training layouts (1.00) and generalizes least among the methods that learn.
- The plain learner on joint exit only learns almost nothing: at most 0.02 in five of its six runs, 0.30 on VDN in seed 0.
- Two seeds of the same method can be far apart: the plain learner on VDN is at 0.37 and 0.56.

![Joint success on the validation layouts along training, two seeds](../../results/rq1/curves.png)

![Fit against generalization, two seeds](../../results/rq1/fit-vs-generalization.png)

Tables, script and figures: [`results/rq1/`](../../results/rq1). Draw again with `uv run results/rq1/plot.py`. The runs are made on the workstation of the earlier repository: `results/rq1/import_table.py` copies its table here.

## Code

Experiment `rq1` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq1`.

## See also

- [RQ1: effect](../questions/rq1-effect.md)
- [Statistics](../setup/statistics.md)
- [The layouts](../problem/layouts.md)
