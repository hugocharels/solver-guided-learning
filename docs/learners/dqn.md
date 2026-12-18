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


## See also

- [VDN](vdn.md)
- [QMIX](qmix.md)
