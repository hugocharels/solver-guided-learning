# RQ3: composition

[Home](../../README.md) / [Questions](questions.md)

Do interventions put together beat the best one alone?

## How it is answered

In two ways: on the same layout (combinations) and one per layout.

**On the same layout.** Interventions are combined on every training layout: interventions of different groups, for example a reward term with a start-state intervention, or reward terms with one another.

First a count from the runs of [RQ1](rq1-effect.md): the validation layouts solved by at least one intervention, against those solved by the best single one, and against those solved by at least one of as many seeds of the best single one (several runs solve more layouts than one, whatever their intervention). It decides nothing. A pilot does: three combinations on DQN, VDN and QMIX with three seeds (27 runs). A combination gets the ten seeds only if it is above the best single intervention in the pilot, on the validation layouts.

The three combinations of the pilot, chosen on 22 December 2026 from seven seeds of RQ1:

- reverse curriculum + crossings potential on joint exit only;
- reverse curriculum + demonstration replay, on the environment reward;
- crossings potential on joint exit only + demonstration replay.

Demonstration replay alone ends at 0.11 or below in 8 of its 30 runs (VDN 6, QMIX 2), so the last two may fail there too.

**One per layout.** One network, but each training layout has one intervention only, the reverse curriculum or the crossings potential on joint exit only: the one its properties predict to do best, from the runs of RQ1 on the validation layouts (mean of the three learners, the same rule for all). 1,702 of the 5,000 training layouts get the reverse curriculum, mostly those with a short solution, and 3,298 the crossings potential. DQN, VDN and QMIX, ten seeds, 30 runs, compared with the best single intervention and with the combination (2 tests).

This part was removed on 22 December 2026 and put back on 28 December, after the test layouts were opened. A choice of this kind showed no gain between networks trained apart ([RQ2](rq2-where.md)), so none is expected; it had never been tried inside one network. Rule and script: `scripts/rq3_rule.py` of the earlier repository.

## Answer

Not in these runs: the best combination is **not separated** from the best single intervention (test layouts, 28 December 2026; the same verdict as on the validation layouts). One intervention per layout is **worse** than the best single intervention and than the combination (validation layouts, 29 December 2026).

**The pilot** (27 runs, seeds 0 to 2, mean of DQN, VDN and QMIX, joint success on the validation layouts):

| Method | Score | Passes |
| --- | --- | --- |
| Reverse curriculum + crossings potential, joint exit only | 0.667 | yes |
| Reverse curriculum + demonstration replay | 0.490 | no |
| Crossings potential, joint exit only + demonstration replay | 0.457 | no |
| Best single: crossings potential, joint exit only | 0.653 | |

The two combinations with replay fail in some runs of VDN and QMIX, as replay alone does.

**Ten seeds** of the first one (21 more runs), on the test layouts:

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| Both together | 0.630 | 0.638 | 0.702 | 0.657 |
| Crossings potential, joint exit only | 0.601 | 0.625 | 0.675 | 0.634 |
| Reverse curriculum | 0.633 | 0.630 | 0.623 | 0.628 |

Against the crossings potential: +0.023 (interval +0.011 to +0.035, p = 0.001, 30 pairs; +0.015 on the validation layouts). The difference is probably real but under the margin of 0.03 ([statistics](../setup/statistics.md)).

**The count.** In one seed, at least one of 14 interventions solves 0.92 of the validation layouts on each learner, the best single one 0.68 to 0.74. But ten seeds of the best single one solve 0.94 to 0.95 together, and the ten best interventions on ten seeds 0.92 to 0.93: no sign that they complement one another.

![RQ3, ten seeds](../../results/rq3/final.png)

**One intervention per layout** (30 runs, ten seeds, joint success on the validation layouts; the test layouts were already opened and are not opened again without a decision):

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| One per layout | 0.324 | 0.365 | 0.636 | 0.442 |
| One per layout, same total | 0.316 | 0.515 | 0.648 | 0.493 |
| Crossings potential, joint exit only | 0.624 | 0.657 | 0.692 | 0.658 |
| Reverse curriculum | 0.638 | 0.647 | 0.635 | 0.640 |
| Both together | 0.650 | 0.658 | 0.711 | 0.673 |
| Plain | 0.558 | 0.438 | 0.337 | 0.445 |

Against the crossings potential: -0.216 (interval -0.277 to -0.160); against both together: -0.231 (-0.293 to -0.176). Both verdicts are "worse" (p < 0.001, 30 pairs).

- **No error found in the mixing.** On the training layouts of two seeds, 12,000 episodes give the same starts, rewards and ends as the run of the single intervention.
- **What VDN expects.** The solution pays 3 on the layouts of the reverse curriculum and 1.5 on the others. The networks expect 2.79 and 1.41 at the start of their training layouts, and 1.67 on new ones: they know the reward of a training layout and not that of a new one ([`start-values.csv`](../../results/rq3/start-values.csv)).
- **Same total.** 30 more runs with the reward of the reverse curriculum's layouts halved, so that the solution pays 1.5 everywhere. Added after the result above, so described and not tested: +0.15 on VDN (every seed), nothing on DQN, +0.05 on the mean (-0.02 to +0.12), still 0.16 below the crossings potential. The total is part of the cause on VDN; the rest is not explained.

It says nothing about changing the reward *during* a run: each layout kept its reward from the first step to the last.

![RQ3, one intervention per layout](../../results/rq3/per-layout.png)

Tables and scripts: [`results/rq3/`](../../results/rq3).

## See also

- [RQ1: effect](rq1-effect.md)
