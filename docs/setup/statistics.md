# Statistics

[Home](../../README.md) / [Experimental setup](setup.md)

Each method is compared with the plain learner on the same reward, paired by learner and seed, with a correction over the family of comparisons.

## The paired test of RQ1

Two methods of the same learner and seed train on the same 500 layouts, so they are compared run by run.

- Each method is compared with the plain learner on the same [reward](../problem/rewards.md).
- The pairs are (learner, seed): the learners are taken together, so a method on three learners with ten seeds has 30 pairs.
- The test flips the signs of the paired differences (a sign-flip test), and the p-values of a family are corrected with Holm.
- Per learner, the mean difference is reported with its bootstrap interval, and is not tested.

Two families: **interventions** (each method against plain on its reward) and **rewards** (the plain learner and each reward term on joint exit only against the same on the environment reward).

The score of a run is on the test layouts, opened once on 28 December 2026. The choices were made on the validation layouts.

## When a method is "better" in RQ1

Only if both hold:

- the corrected p-value is below 0.05;
- the mean difference is at least a margin (0.03 on joint success).

Otherwise the result is "not separated", which does not mean "equal".

[RQ3](../questions/rq3-composition.md) uses the same test and the same rule, for one comparison: the combination that passed the pilot against the best single intervention. One intervention per layout has a family of its own, two comparisons: against the best single intervention and against the combination. Its version with the same total reward on every layout was added after that result and is not tested.

[RQ4](../questions/rq4-scope.md) uses it too: four interventions on four kinds of cooperation, 16 comparisons of 15 pairs, all against plain on the environment reward.

The [longer runs of RQ1](../questions/rq1-effect.md) use it on seeds 3 to 9: three interventions against plain on the environment reward after 6,000,000 steps, on the validation layouts, 3 comparisons of 21 pairs. It was fixed on 31 December 2026, after seed 0 had been read and before any run of seeds 3 to 9; seeds 0 to 2 are described.

## When a test is made

Only when all seeds of both methods are finished, so that reading figures seed by seed does not make any test easier. Until then a comparison is "pending".

## What is tested so far

[The dead-end termination study](../experiments/dead-end-study.md) (10 seeds, 30 tests), the [short runs of RQ2](../experiments/rq2-short-runs.md) on the hand-written layouts (10 seeds, 144 tests), and [RQ1](../experiments/rq1-generalization.md) (10 seeds, 16 and 6 tests) and [RQ3](../questions/rq3-composition.md) (10 seeds, 1 test), both on the test layouts; one intervention per layout (10 seeds, 2 tests) on the validation layouts. Everything else is an indication.

## The test of the experiments on one layout

The runs of two methods on one layout are not paired, so the dead-end study uses another test: an exact permutation test over the seeds on the share of the run during which the layout is solved, with Holm over the family. A method is "better" only if the corrected p-value is below 0.05 and its interquartile mean is higher by at least 0.1. The test of the [short runs of RQ2](../experiments/rq2-short-runs.md) is of this kind, with DQN, VDN and QMIX together: the 30 runs a side are pooled, 100,000 random permutations exchange labels within a learner only, and the family is 144 tests (nine methods, eight layouts, two rewards).

## Code

[`sgl/statistics.py`](../../sgl/statistics.py). The tests of the dead-end study: [`results/dead-end-study/tests.py`](../../results/dead-end-study/tests.py); of the short runs: [`results/rq2-short-runs/tests.py`](../../results/rq2-short-runs/tests.py). The tests of RQ1: `rq1_tests` in [`sgl/results.py`](../../sgl/results.py).

## See also

- [Metrics](metrics.md)
- [RQ1: effect](../questions/rq1-effect.md)
