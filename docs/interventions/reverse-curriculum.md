# Reverse curriculum

[Home](../../README.md) / [Interventions](interventions.md)

Training episodes start near the end of the solver's solution, and the start moves back towards the beginning as training goes on.

- **Group:** start state
- **Uses the solver:** yes
- **Learners:** all

## What it does

As in [jump-start](jump-start.md), the solver plays the first $h$ steps of its plan and the learner acts from the state reached, with the full time limit and an unchanged reward.

Here $h$ follows a schedule, with $t$ the training steps so far, $L$ the length of the curriculum and $s_0$ the true start state:

$$h(t) = \operatorname{round}\Bigl(\bigl(T^*(s_0) - 1\bigr)\bigl(1 - \tfrac{t}{L}\bigr)\Bigr) \ \text{ for } t < L, \qquad h(t) = 0 \ \text{ for } t \ge L$$

Training first starts one step before joint success and moves back to the true start.

**Strength used:** the curriculum lasts half of the run

## What it uses from the solver

$T^*$ and the plan.

## Why it was made

To learn the task backwards, one step at a time: at each stage the learner already knows how to succeed from the next state. Unlike jump-start, it ends on the true start state, so the last part of training is on the same starts as evaluation. The idea is that of [Florensa et al. (2017)](../references.md).

## Why it should help

The same layouts as jump-start, with no mismatch between training and evaluation at the end.

## Why it may not

1. The schedule follows the clock, not the learner: if a stage is not learned when the start moves back, the learner is put in front of states from which it never succeeds.
2. One schedule serves all layouts, though their plans differ in length.
3. What was learned on late starts can be forgotten once all episodes start from the true start.
4. Until the end of the curriculum the learner sees little of the true start.

## What the runs show

No tested result yet.

## Code

`SolverStart` with `mode="reverse"` in [`sgl/episodes.py`](../../sgl/episodes.py).

## References

- **Florensa et al. (2017).** Carlos Florensa, David Held, Markus Wulfmeier, Michael Zhang, Pieter Abbeel. *Reverse Curriculum Generation for Reinforcement Learning*. Proceedings of the 1st Conference on Robot Learning (CoRL).

## See also

- [Jump-start](jump-start.md)
- [The solver](../problem/solver.md)
