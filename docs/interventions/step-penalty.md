# Step penalty

[Home](../../README.md) / [Interventions](interventions.md)

Charges a small amount each step for each crossing still to make.

- **Group:** reward
- **Uses the solver:** yes
- **Learners:** all

## What it does

At every step the reward is lowered by $p \cdot n(s')$, with $n(s')$ the required crossings left after the step: a small cost at every step as long as a crossing is still to make, nothing once it is made. It never pays. In a dead end the cost goes on until the time limit. Over a whole episode of 25 steps the cost is 0.375, below the reward of one exit. It is not a potential.

**Strength used:** $p = 0.015$

## What it uses from the solver

$n$, the crossings left, for every state.

## Why it was made

The environment has no cost per step, so waiting or wandering before the crossing is free. The penalty puts a price on time spent before cooperating, and the signal is there from the first episode, before any crossing has been made by chance.

## Why it should help

Learners that stand still or wander: every step before the crossing costs something, and the cost stops once the crossing is made, so the two sides of the bottleneck differ at every later step.

## Why it may not

1. Before the first crossing the cost is the same whatever the agents do: it says that time is costly, not where to go.
2. A cost per step can make ending the episode early attractive: a death ends the episode and stops the cost. On [joint exit only](../problem/rewards.md) a death costs nothing else, so dying early is cheaper than waiting.
3. The cost is small by design, so it may be too weak to matter.

## What the runs show

No tested result yet.

## Code

`StepPenalty` in [`sgl/rewards.py`](../../sgl/rewards.py). A worked example on one layout, step by step: [`figures/reward_example.py`](../../figures/reward_example.py).

## See also

- [Crossings potential](crossings-potential.md)
- [The two rewards](../problem/rewards.md)
