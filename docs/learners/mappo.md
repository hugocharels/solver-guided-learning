# MAPPO

[Home](../../README.md) / [Learners](learners.md)

PPO with a critic shared by the team.

- **Family:** policy gradient

## What it is

PPO ([Schulman et al. (2017)](../references.md)) with a critic for the team ([Yu et al. (2022)](../references.md)). On the 5x5 layouts it is PPO with a VDN mixer, as in the certification article; a version with a critic on the global state was used in early runs on [level 6](../experiments/level-6.md); it is not in this repository, and MAPPO is not in the level 6 runs reported.

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

MAPPO has no replay memory, so its data intervention is the [imitation loss](../interventions/imitation-loss.md).

## Code

Built in [`sgl/learners.py`](../../sgl/learners.py), which also lists its default settings; trained by [`sgl/training.py`](../../sgl/training.py).


## See also

- [IPPO](ippo.md)
