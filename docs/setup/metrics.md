# Metrics

[Home](../../README.md) / [Experimental setup](setup.md)

The score of a policy is joint success: the share of evaluation episodes in which every agent exits, with the greedy policy and without the solver or any intervention.

## Evaluation is never changed

Every measure is taken in evaluation, which no intervention changes: greedy policy, true start state, the time limit of the layout, no solver, no intervention. So every method is judged on the same task.

## Many layouts (RQ1)

Every run is evaluated at regular intervals on its training layouts and on 500 validation layouts. The score of a run is the mean of its last five evaluations.

- **Fit** is that score on the training layouts.
- **Generalization** is that score on layouts never trained on.
- **Generalization at equal fit** is read at the first evaluation where the fit of the run reaches the final fit of the plain learner (same learner, reward and seed). It tells a better learner from a faster one.
- **Learning speed** is the number of steps before joint success on the validation layouts reaches 0.3, and 0.5. The two levels were chosen after the runs.
- **How the episodes end**: all agents exit, some exit while others are still in, an agent dies, or time runs out.

The final numbers of the article are on the test layouts, which are used for no choice ([the layouts](../problem/layouts.md)).

## One layout (short runs)

Every 1,000 steps the greedy policy plays the layout once. Policy and environment are deterministic, so the layout is solved or not at that evaluation.

- The **learning curve** of a method on a layout is the share of the seeds that solve it at each evaluation.
- The figures of the short runs also give the **share of the seeds whose last evaluation solves the layout**, which says where the runs end, not how fast they got there.
- One number summarizes a run: the **share of the run during which the layout is solved**, the share of its evaluations at which the layout is solved. It is 1 when solved from the first evaluation on and 0 when never solved, so the mean over seeds is always defined (a "number of steps to solve" is not, when some runs never solve).

## Level 6

An evaluation is one episode of the greedy policy on the level. Reported: the evaluations passed of the 100 made during training (all four agents out), which is the share of the run during which the level is solved, not a success rate at the end. It measures fit only.

## Two words

"Evaluation" is the greedy policy playing a layout. "Test" is kept for the test layouts and for the [statistical test](statistics.md).

## Code

`evaluate` in [`sgl/evaluation.py`](../../sgl/evaluation.py).

## See also

- [The two rewards](../problem/rewards.md)
- [Statistics](statistics.md)
