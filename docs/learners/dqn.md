# DQN

[Home](../../README.md) / [Learners](learners.md)

Independent deep Q-learning: each agent learns its own action values.

- **Family:** value-based

## What it is

One value function per agent, trained by deep Q-learning ([Mnih et al. (2015)](../references.md)); nothing links the agents.

## In this study

Each agent receives the "perspective" observation of LLE. No setting of a learner depends on the method added to it: the plain learner and every intervention run with the same learner settings ([tuning](../setup/tuning.md)).

## Code

Built in [`sgl/learners.py`](../../sgl/learners.py), which also lists its default settings; trained by [`sgl/training.py`](../../sgl/training.py).

## References

- **Mnih et al. (2015).** Volodymyr Mnih, Koray Kavukcuoglu, David Silver, Andrei A. Rusu, Joel Veness, Marc G. Bellemare, Alex Graves, Martin Riedmiller, Andreas K. Fidjeland, Georg Ostrovski, Stig Petersen, Charles Beattie, Amir Sadik, Ioannis Antonoglou, Helen King, Dharshan Kumaran, Daan Wierstra, Shane Legg, Demis Hassabis. *Human-level control through deep reinforcement learning*. Nature. <https://doi.org/10.1038/nature14236>

## See also

- [VDN](vdn.md)
- [QMIX](qmix.md)
