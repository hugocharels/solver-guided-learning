# IPPO

[Home](../../README.md) / [Learners](README.md)

Independent PPO: each agent has its own policy and critic.

- **Family:** policy gradient

## What it is

Independent PPO ([Schroeder de Witt et al. (2020)](../references.md)): each agent has its own policy and its own critic.

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

IPPO has no replay memory, so its data intervention is the [imitation loss](../interventions/imitation-loss.md).

## References

- **Schroeder de Witt et al. (2020).** Christian Schroeder de Witt, Tarun Gupta, Denys Makoviichuk, Viktor Makoviychuk, Philip H. S. Torr, Mingfei Sun, Shimon Whiteson. *Is Independent Learning All You Need in the StarCraft Multi-Agent Challenge?*. arXiv preprint. <https://doi.org/10.48550/arXiv.2011.09533>

## See also

- [MAPPO](mappo.md)
