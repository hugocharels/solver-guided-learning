# RQ2: where

[Home](../../README.md) / [Questions](questions.md)

On which layouts does each intervention help or hurt, and on which reward?

## How it is answered

In two ways.

- **On the layouts of RQ1.** The final policy of every run of [RQ1](../experiments/rq1-generalization.md) is evaluated layout by layout (coded: `final` in [`sgl/results.py`](../../sgl/results.py) writes one row per run and layout), and the gain of an intervention on a layout is set against properties of that layout that the solver computes (the length of the solution, how often random play enters a dead end, ...). The analysis by properties is written in the earlier repository, not here (`scripts/rq2_analysis.py`). It also checks whether choosing the intervention from the properties of a layout beats the best single one.
- **In short runs on one layout.** Each method is trained on a single layout, to see how fast that layout is learned ([the short runs](../experiments/rq2-short-runs.md)). The eight hand-written layouts each show one difficulty ([the layouts](../problem/layouts.md)).

## Answer

On the eight hand-written layouts, one trained on at a time (ten seeds, tested): demonstration replay, jump-start, $T^*$ shaping and the reverse curriculum are better than plain on 5 to 7 of the 8 layouts on each reward; the crossings potential, the step penalty and the cooperation bonus on 7, 4 and 3 layouts on joint exit only and on none on the environment reward; PBRS on none, and worse on hazard ([the short runs](../experiments/rq2-short-runs.md)).

On the layouts of RQ1 (ten seeds, test layouts, described and not tested):

- 67 of 376 products of a method and a property have an interval that leaves 0 on the test layouts, 43 on the validation layouts; about 19 would by chance. Of the 43, 33 leave 0 on the same side on the test layouts, none on the other.
- On both sets and on the three learners, PBRS on the environment reward gains more where the way to the beam is long and where the delay is long.
- On joint exit only, the crossings potential, the cooperation bonus, the step penalty and PBRS gain less where the solution is long, on the three learners (plain solves few layouts on this reward on DQN and QMIX, so the models say little there).
- Choosing the intervention from the properties of the layout does no better than the best single one: -0.004 on DQN, +0.008 on VDN, -0.002 on QMIX (validation layouts).

![Gain against each property](../../results/rq2-properties/effects.png)

![Gain of three interventions on each test layout](../../results/rq2-properties/gain.png)

Tables: [`results/rq2-properties/`](../../results/rq2-properties).

On 60 generated layouts, one trained on at a time (two seeds, described and not tested), the length of the solution counts most. $T^*$ shaping, jump-start, the reverse curriculum and demonstration replay still work on layouts with a long solution, and their gain over plain is larger there; the crossings potential, the cooperation bonus, the step penalty, PBRS and dead-end termination fall with plain. Choosing the method from the properties does no better than the best single one ([the short runs](../experiments/rq2-short-runs.md#the-60-generated-layouts)).

## See also

- [RQ2: short runs on one layout](../experiments/rq2-short-runs.md)
- [The layouts](../problem/layouts.md)
