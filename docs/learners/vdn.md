# VDN

[Home](../../README.md) / [Learners](learners.md)

Value decomposition networks: the team value is the sum of the agents' values.

- **Family:** value-based

## What it is

Value decomposition networks ([Sunehag et al. (2018)](../references.md)): the agents' values are summed into a team value, which is trained on the team reward.

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

## Code

Built in [`sgl/learners.py`](../../sgl/learners.py), which also lists its default settings; trained by [`sgl/training.py`](../../sgl/training.py).

## References

- **Sunehag et al. (2018).** Peter Sunehag, Guy Lever, Audrunas Gruslys, Wojciech Marian Czarnecki, Vinicius Zambaldi, Max Jaderberg, Marc Lanctot, Nicolas Sonnerat, Joel Z. Leibo, Karl Tuyls, Thore Graepel. *Value-Decomposition Networks For Cooperative Multi-Agent Learning Based On Team Reward*. Proceedings of the 17th International Conference on Autonomous Agents and Multiagent Systems (AAMAS).

## See also

- [DQN](dqn.md)
- [QMIX](qmix.md)
