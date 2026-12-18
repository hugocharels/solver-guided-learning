# $T^*$ shaping

[Home](../../README.md) / [Interventions](interventions.md)

Adds $c(T - T')$ to the reward of each step, where $T$ and $T'$ are the solver's steps left to joint success before and after the step.

- **Group:** reward
- **Uses the solver:** yes
- **Learners:** all

## What it does

A potential on [$T^*$](../problem/solver.md): the term added at a step is

$$F(s, s') = c \bigl(T - T'\bigr), \qquad T = \min\bigl(T^*(s), H\bigr), \quad T' = \min\bigl(T^*(s'), H\bigr)$$

with $s$ and $s'$ the states before and after the step, $c$ the strength and $H$ the time limit.

The form is that of potential-based reward shaping ([Ng, Harada and Russell (1999)](../references.md)).

- A step closer to joint success is paid $+c$, the steps where an agent only waits for the other included.
- A step that changes nothing is paid 0.
- A step away is charged $-c$.
- A step into a dead end is charged $c(H - T)$, many times the pay of a good step: this is the helper that exits alone.

The discount inside the term is 1, not the learner's, in [RQ1](../experiments/rq1-generalization.md) and on [level 6](../experiments/level-6.md). With the learner's discount a step that changes nothing is still paid a little, and on a long layout doing nothing for an episode paid more than the solution. The [short runs of RQ2](../experiments/rq2-short-runs.md) were made before this choice, with the learner's discount (0.99).

**Strength used:** $c = 0.2$

## What it uses from the solver

$T^*$ for every state of the layout.

## Why it was made

It is the most direct use of the solver: the solver knows, for every state, how far the team is from joint success, so every step can be told whether it was a good one. It is the only term that says something at every step.

## Why it should help

1. The sparsity: the learner does not have to reach joint success by chance to learn something.
2. The mistake is charged when it is made: without it, an agent that exits alone gets +1 and the team only loses the joint reward later.
3. The potential is exact, so it never points the wrong way, unlike a hand-written distance.

It should help most where the solution is long or the help comes late.

## Why it may not

1. The potential is a table per layout: the learner can fit the values of the training layouts without learning a rule that holds on new layouts, where there is no shaping. This is the main risk for generalization.
2. The cost of exiting alone is large, so the learner may learn not to exit when unsure.
3. Its effect depends on design choices: the strength and the value given to dead ends.

## What the runs show

No tested result yet.

## Code

`TStarShaping` in [`sgl/rewards.py`](../../sgl/rewards.py). A worked example on one layout, step by step: [`figures/reward_example.py`](../../figures/reward_example.py).

## References

- **Ng, Harada and Russell (1999).** Andrew Y. Ng, Daishi Harada, Stuart Russell. *Policy Invariance under Reward Transformations: Theory and Application to Reward Shaping*. Proceedings of the Sixteenth International Conference on Machine Learning (ICML).

## See also

- [The solver](../problem/solver.md)
- [Crossings potential](crossings-potential.md)
- [The two rewards](../problem/rewards.md)
