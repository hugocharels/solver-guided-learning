# QMIX

[Home](../../README.md) / [Learners](learners.md)

The team value is a monotonic mix of the agents' values, computed from the state.

- **Family:** value-based

## What it is

The agents' values are combined into a team value by a mixing network that is monotonic in each of them and depends on the state ([Rashid et al. (2018)](../references.md)).

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

## Code

Built in [`sgl/learners.py`](../../sgl/learners.py), which also lists its default settings; trained by [`sgl/training.py`](../../sgl/training.py).

## References

- **Rashid et al. (2018).** Tabish Rashid, Mikayel Samvelyan, Christian Schroeder de Witt, Gregory Farquhar, Jakob Foerster, Shimon Whiteson. *QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning*. Proceedings of the 35th International Conference on Machine Learning (ICML).

## See also

- [VDN](vdn.md)
- [DQN](dqn.md)
