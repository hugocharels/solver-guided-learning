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

Running since 18 December 2026 on the workstation, one seed after the other. Seed 0 is finished (53 runs, none failed); seed 1 is running (19 December). IPPO and MAPPO are left out for now: their plain learner learns almost nothing with any setting tried ([tuning](../setup/tuning.md)).

The score is on the validation layouts for now. The final policy of each run is evaluated on the test layouts once the ten seeds are finished (`final --on test` in [`sgl/results.py`](../../sgl/results.py)).

## Results

**One seed, so indications only.** No test is made before the ten seeds are finished ([`tests.csv`](../../results/rq1/tests.csv) says "pending" for the 22 comparisons).

![Joint success at the end of training, seed 0](../../results/rq1/final.png)

Joint success of seed 0 on the 500 validation layouts, mean of the last five evaluations, with the same on the 500 layouts it trains on in brackets. Sorted by the mean of the learners.

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| reverse curriculum | 0.66 (0.93) | 0.69 (0.93) | 0.62 (0.88) | 0.65 |
| crossings potential, joint exit only | 0.60 (0.92) | 0.67 (0.95) | 0.69 (0.93) | 0.65 |
| jump-start | 0.62 (0.87) | 0.59 (0.80) | 0.60 (0.82) | 0.60 |
| T* shaping | 0.60 (0.93) | 0.52 (0.93) | 0.63 (0.94) | 0.58 |
| step penalty, joint exit only | 0.53 (0.84) | 0.58 (0.93) | 0.61 (0.94) | 0.57 |
| PBRS | 0.53 (0.89) | 0.58 (0.93) | 0.60 (0.91) | 0.57 |
| crossings potential | 0.56 (0.87) | 0.50 (0.87) | 0.63 (0.90) | 0.56 |
| cooperation bonus | 0.53 (0.88) | 0.50 (0.88) | 0.58 (0.88) | 0.54 |
| plain, dead-end termination | 0.51 (0.87) | 0.48 (0.89) | 0.57 (0.89) | 0.52 |
| cooperation bonus, joint exit only | 0.43 (0.89) | 0.48 (0.91) | 0.59 (0.92) | 0.50 |
| T* shaping, joint exit only | 0.40 (0.90) | 0.45 (0.94) | 0.60 (0.93) | 0.48 |
| step penalty | 0.54 (0.86) | 0.56 (0.87) | 0.27 (0.47) | 0.46 |
| demonstration replay | 0.62 (0.92) | 0.06 (0.15) | 0.62 (0.92) | 0.43 |
| DQfD | not run | 0.44 (1.00) | 0.35 (1.00) | 0.39 |
| plain | 0.48 (0.81) | 0.37 (0.73) | 0.26 (0.40) | 0.37 |
| PBRS, joint exit only | 0.23 (0.51) | 0.34 (0.85) | 0.32 (0.53) | 0.30 |
| imitation only | 0.18 (1.00) | 0.21 (1.00) | 0.25 (1.00) | 0.21 |
| plain, joint exit only | 0.00 (0.00) | 0.30 (0.71) | 0.00 (0.00) | 0.10 |

What this seed shows, to check on the next ones:

- Every method learns its training layouts better than the validation layouts: most are near 0.9 on the first and 0.5 to 0.7 on the second.
- On the environment reward every intervention is above the plain learner on the three learners, except imitation only, and demonstration replay on VDN.
- Demonstration replay on VDN stays at 0.06, and at 0.15 on its own training layouts, while it reaches 0.62 on DQN and QMIX. One run: a seed or a problem, not known.
- Imitation only and DQfD solve all their training layouts (1.00) and generalize least.
- The plain learner on joint exit only learns nothing on DQN and QMIX.

![Joint success on the validation layouts along training, seed 0](../../results/rq1/curves.png)

![Fit against generalization, seed 0](../../results/rq1/fit-vs-generalization.png)

Tables, script and figures: [`results/rq1/`](../../results/rq1). Draw again with `uv run results/rq1/plot.py`.

## Code

Experiment `rq1` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list rq1`.

## See also

- [RQ1: effect](../questions/rq1-effect.md)
- [Statistics](../setup/statistics.md)
- [The layouts](../problem/layouts.md)
