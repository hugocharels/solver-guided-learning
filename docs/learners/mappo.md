# MAPPO

[Home](../../README.md) / [Learners](learners.md)

PPO with a critic shared by the team.

- **Family:** policy gradient

## What it is

PPO ([Schulman et al. (2017)](../references.md)) with a critic for the team ([Yu et al. (2022)](../references.md)). On the 5x5 layouts it is PPO with a VDN mixer, as in the certification article; on [level 6](../experiments/level-6.md) it has a critic on the global state (MAPPO is not in the seeds reported there).

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

MAPPO has no replay memory, so its data intervention is the [imitation loss](../interventions/imitation-loss.md).

## Code

Built in [`sgl/learners.py`](../../sgl/learners.py), which also lists its default settings; trained by [`sgl/training.py`](../../sgl/training.py).

## References

- **Schulman et al. (2017).** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov. *Proximal Policy Optimization Algorithms*. arXiv preprint. <https://arxiv.org/abs/1707.06347>
- **Yu et al. (2022).** Chao Yu, Akash Velu, Eugene Vinitsky, Jiaxuan Gao, Yu Wang, Alexandre Bayen, Yi Wu. *The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games*. Advances in Neural Information Processing Systems, Datasets and Benchmarks Track.

## See also

- [IPPO](ippo.md)
