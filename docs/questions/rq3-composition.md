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

Until 22 December 2026 RQ3 also asked whether giving each training layout its own intervention, chosen from its properties, does better. A first look at seven seeds of RQ1 on the validation layouts, layout by layout, showed no gain from such a choice, so it is not run. [RQ2](rq2-where.md) checks it again on the ten seeds, without any new run.

## Answer

No result yet: the pilot is running since 24 December 2026.

## See also

- [RQ1: effect](rq1-effect.md)
