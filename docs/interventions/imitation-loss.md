# Imitation loss

[Home](../../README.md) / [Interventions](interventions.md)

A cross-entropy term on the solver's action is added to the PPO loss.

- **Group:** data
- **Uses the solver:** yes
- **Learners:** IPPO, MAPPO

## What it does

IPPO and MAPPO have no replay memory, so the solver's stream (the solver playing the training layouts from their true start states, one after another) is used as a target: the actor gets a cross-entropy loss on the solver's actions, added to the PPO loss with a constant weight.

**Strength used:** weight 1

## What it uses from the solver

The plan.

## Why it was made

It is the counterpart of [demonstration replay](demonstration-replay.md) for the policy-gradient learners: the solver's complete successful episodes are in front of the learner from the first step.

## Why it should help

Every layout where the learner fails to find joint success by exploring.

## Why it may not

1. The loss is imitation: on one training layout it amounts to learning the plan by heart, which says nothing about new layouts.
2. The solver shows one optimal plan per layout.
3. Whether it adds anything to [imitation only](imitation-only.md) is to be shown.

## What the runs show

No tested result yet.

## The four data interventions

They are set side by side in a table in [demonstration replay](demonstration-replay.md).

## Code

`add_imitation_loss` in [`sgl/demonstrations.py`](../../sgl/demonstrations.py), where the solver's stream is also defined.

## See also

- [Demonstration replay](demonstration-replay.md)
- [Imitation only](imitation-only.md)
- [IPPO](../learners/ippo.md)
