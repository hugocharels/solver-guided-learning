# Imitation only

[Home](../../README.md) / [Interventions](interventions.md)

The policy learns only to copy the solver's actions: no reward and no step in the environment. The control of the data group.

- **Group:** data
- **Uses the solver:** yes
- **Learners:** all

## What it does

The learner is trained to take the solver's action in the states of the solver's solutions and on nothing else, with no reward and no environment step, for as many updates as the plain learner makes.

## What it uses from the solver

The plan.

## Why it was made

It is the control of the data group: it says what copying alone gives, so that the three other data interventions can be read against it.

## Why it should help

It is not expected to help more than the others; it sets the level that imitation reaches without any reinforcement learning.

## Why it may not

1. The learner only sees the states of the solver's one path: off that path it has learned nothing.
2. Copying a plan per layout is not a rule for new layouts.

## What the runs show

No tested result yet.

## The four data interventions

They are set side by side in a table in [demonstration replay](demonstration-replay.md).

## Code

`Imitation` in [`sgl/demonstrations.py`](../../sgl/demonstrations.py), where the solver's stream is also defined.

## See also

- [Imitation loss](imitation-loss.md)
- [Demonstration replay](demonstration-replay.md)
