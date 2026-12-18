# DQfD

[Home](../../README.md) / [Interventions](interventions.md)

Deep Q-learning from Demonstrations: the solver's transitions stay in the replay memory for the whole run, with a margin loss and a pre-training phase.

- **Group:** data
- **Uses the solver:** yes
- **Learners:** VDN, QMIX

## What it does

After the published method ([Hester et al. (2018)](../references.md)), without its n-step loss and its L2 term, and with a fixed share of the batch in place of its prioritized replay: the solver's transitions are kept apart for the whole run as a quarter of every batch, with a margin loss that makes the solver's action worth more than the others, and a pre-training on the demonstrations alone before the first step. The pre-training is outside the steps of the run. It is coded for VDN and QMIX; it is not run on DQN.

**Strength used:** a quarter of each batch, margin 0.8, weight 1, pre-training of a quarter of the updates (at most 100,000)

## What it uses from the solver

The plan.

## Why it was made

It is the established way to use demonstrations in Q-learning, so it is the reference for [demonstration replay](demonstration-replay.md), which has neither the margin loss nor the pre-training.

## Why it should help

The margin loss asks the learner to prefer the solver's action, which demonstration replay does not.

## Why it may not

1. The same risk of copying one plan per layout.
2. It has more settings than demonstration replay (margin, weight, share of the batch, length of the pre-training).

## What the runs show

No tested result yet.

## The four data interventions

They are set side by side in a table in [demonstration replay](demonstration-replay.md).

## Code

`add_dqfd` in [`sgl/demonstrations.py`](../../sgl/demonstrations.py), where the solver's stream is also defined.

## References

- **Hester et al. (2018).** Todd Hester, Matej Vecerik, Olivier Pietquin, Marc Lanctot, Tom Schaul, Bilal Piot, Dan Horgan, John Quan, Andrew Sendonaris, Gabriel Dulac-Arnold, Ian Osband, John Agapiou, Joel Z. Leibo, Audrunas Gruslys. *Deep Q-learning from Demonstrations*. Proceedings of the AAAI Conference on Artificial Intelligence. <https://doi.org/10.1609/aaai.v32i1.11757>

## See also

- [Demonstration replay](demonstration-replay.md)
- [QMIX](../learners/qmix.md)
