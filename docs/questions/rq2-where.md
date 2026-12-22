# RQ2: where

[Home](../../README.md) / [Questions](questions.md)

On which layouts does each intervention help or hurt, and on which reward?

## How it is answered

In two ways.

- **On the layouts of RQ1.** The final policy of every run of [RQ1](../experiments/rq1-generalization.md) is evaluated layout by layout (coded: `final` in [`sgl/results.py`](../../sgl/results.py) writes one row per run and layout), and the gain of an intervention on a layout is set against properties of that layout that the solver computes (the length of the solution, how often random play enters a dead end, ...). The analysis by properties is written in the earlier repository, not here yet. It also checks whether choosing the intervention from the properties of a layout beats the best single one.
- **In short runs on one layout.** Each method is trained on a single layout, to see how fast that layout is learned ([the short runs](../experiments/rq2-short-runs.md)). The eight hand-written layouts each show one difficulty ([the layouts](../problem/layouts.md)).

## Answer

No tested result yet.

## See also

- [RQ2: short runs on one layout](../experiments/rq2-short-runs.md)
- [The layouts](../problem/layouts.md)
