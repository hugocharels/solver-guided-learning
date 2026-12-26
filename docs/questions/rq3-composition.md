# RQ3: composition

[Home](../../README.md) / [Questions](questions.md)

Do interventions put together beat the best one alone?

## How it is answered

Interventions are combined on every training layout: interventions of different groups, for example a reward term with a start-state intervention, or reward terms with one another.

First a count from the runs of [RQ1](rq1-effect.md): the validation layouts solved by at least one intervention, against those solved by the best single one, and against those solved by at least one of as many seeds of the best single one (several runs solve more layouts than one, whatever their intervention). It decides nothing. A pilot does: three combinations on DQN, VDN and QMIX with three seeds (27 runs). A combination gets the ten seeds only if it is above the best single intervention in the pilot, on the validation layouts.

The three combinations of the pilot, chosen on 22 December 2026 from seven seeds of RQ1:

- reverse curriculum + crossings potential on joint exit only;
- reverse curriculum + demonstration replay, on the environment reward;
- crossings potential on joint exit only + demonstration replay.

Demonstration replay alone ends at 0.11 or below in 8 of its 30 runs (VDN 6, QMIX 2), so the last two may fail there too.

## Removed: one intervention per layout

Until 22 December 2026 RQ3 also asked whether giving each training layout its own intervention, chosen from its properties, does better. A first look at seven seeds of RQ1 on the validation layouts, layout by layout, showed no gain from such a choice, so it is not run. The ten seeds say the same ([RQ2](rq2-where.md)).

## Answer

Not in these runs: the best combination is **not separated** from the best single intervention (validation layouts, 26 December 2026; to make again on the test layouts).

**The pilot** (27 runs, seeds 0 to 2, mean of DQN, VDN and QMIX, joint success on the validation layouts):

| Method | Score | Passes |
| --- | --- | --- |
| Reverse curriculum + crossings potential, joint exit only | 0.667 | yes |
| Reverse curriculum + demonstration replay | 0.490 | no |
| Crossings potential, joint exit only + demonstration replay | 0.457 | no |
| Best single: crossings potential, joint exit only | 0.653 | |

The two combinations with replay fail in some runs of VDN and QMIX, as replay alone does.

**Ten seeds** of the first one (21 more runs):

| Method | DQN | VDN | QMIX | Mean |
| --- | --- | --- | --- | --- |
| Both together | 0.650 | 0.658 | 0.711 | 0.673 |
| Crossings potential, joint exit only | 0.624 | 0.657 | 0.692 | 0.658 |
| Reverse curriculum | 0.638 | 0.647 | 0.635 | 0.640 |

Against the crossings potential: +0.015 (interval +0.004 to +0.026, p = 0.014, 30 pairs). The difference is probably real but under the margin of 0.03 ([statistics](../setup/statistics.md)).

**The count.** In one seed, at least one of 14 interventions solves 0.92 of the validation layouts on each learner, the best single one 0.68 to 0.74. But ten seeds of the best single one solve 0.94 to 0.95 together, and the ten best interventions on ten seeds 0.92 to 0.93: no sign that they complement one another.

![RQ3, ten seeds](../../results/rq3/final.png)

Tables and scripts: [`results/rq3/`](../../results/rq3).

## See also

- [RQ1: effect](rq1-effect.md)
