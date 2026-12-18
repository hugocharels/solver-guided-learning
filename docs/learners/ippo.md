# IPPO

[Home](../../README.md) / [Learners](learners.md)

Independent PPO: each agent has its own policy and critic.

- **Family:** policy gradient

## What it is

Independent PPO ([Schroeder de Witt et al. (2020)](../references.md); PPO is the method of [Schulman et al. (2017)](../references.md)): each agent has its own policy and its own critic.

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

IPPO has no replay memory, so its data intervention is the [imitation loss](../interventions/imitation-loss.md).

## Code

Built in [`sgl/learners.py`](../../sgl/learners.py), which also lists its default settings; trained by [`sgl/training.py`](../../sgl/training.py).


## See also

- [MAPPO](mappo.md)
