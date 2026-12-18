# Demonstration replay

[Home](../../README.md) / [Interventions](interventions.md)

Transitions of the solver's solutions are put in the replay memory, with no extra loss.

- **Group:** data
- **Uses the solver:** yes
- **Learners:** DQN, VDN, QMIX

## What it does

The solver plays the training layouts from their true start states, one after another, as an endless stream. One transition of this stream enters the replay memory at a fixed rate; the loss is the learner's own, with no margin loss and no pre-training.

**Strength used:** one transition every 4 environment steps

## What it uses from the solver

The plan.

## Why it was made

At the start of training the learner almost never produces a complete successful episode. The solver can: the approach, the crossing, the wait, both exits and the full reward. Demonstrations put these in front of the learner from the first step, without changing the reward, the starts or the ends. A centralized exact solution that gives demonstrations to a decentralized learner in training only is the idea of [Lee and Lee (2019)](../references.md).

## Why it should help

Every layout where the learner fails to find joint success by exploring. Demonstrations start from the true start state, so they cover the beginning of the task, which the start-state interventions skip.

## Why it may not

1. The solver shows one optimal plan per layout: the learner may copy a route without learning why it works, which matters for generalization.
2. Nothing asks the learner to imitate: a demonstration helps only if its reward is propagated back through the values, and the values of the other actions come from the learner's own play.

## What the runs show

No tested result yet.

## The four data interventions

The solver plays the training layouts from their true start states, one after another, as an endless stream that does not count as training steps. Four interventions use it; they are never reported under one name.

| | [Demonstration replay](demonstration-replay.md) | [Imitation loss](imitation-loss.md) | [DQfD](dqfd.md) | [Imitation only](imitation-only.md) |
| --- | --- | --- | --- | --- |
| Learners | DQN, VDN, QMIX | IPPO, MAPPO | VDN, QMIX | all five |
| Plays in the environment | yes | yes | yes | no |
| Uses the reward | yes | yes | yes | no |
| The solver's episodes are | mixed into the replay memory | the target of an added loss | kept apart, a fixed share of each batch, with a margin loss | the only training signal |
| Before the first step | nothing | nothing | pre-training on the demonstrations | nothing |

## Code

`add_replay` in [`sgl/demonstrations.py`](../../sgl/demonstrations.py), where the solver's stream is also defined.

## References

- **Lee and Lee (2019).** Hyun-Rok Lee, Taesik Lee. *Improved Cooperative Multi-agent Reinforcement Learning Algorithm Augmented by Mixing Demonstrations from Centralized Policy*. Proceedings of the 18th International Conference on Autonomous Agents and MultiAgent Systems (AAMAS). <https://doi.org/10.5555/3306127.3331808>

## See also

- [DQfD](dqfd.md)
- [Imitation loss](imitation-loss.md)
- [VDN](../learners/vdn.md)
