# The tuning runs

[Home](../../README.md) / [Experiments](experiments.md)

The runs that search the settings of each learner.

- **Answers:** no research question: it sets the learner settings

## Design

Per learner, 20 settings of the plain learner on the environment reward, on the task of [RQ1](rq1-generalization.md): 2,000,000 steps, 500 training layouts, evaluation on the 500 validation layouts. One setting is the earlier hand-set one; the 19 others are drawn at random with a fixed seed, over the learning rate, the target update, the batch size, the memory size, the length of the fall of random actions and the discount for DQN, VDN and QMIX (and the size of the mixer for QMIX); IPPO and MAPPO have their own list.

One seed for the 20 settings, then two more seeds for the three best of each learner.

## State

Finished for the five learners.

## Results

The settings kept and their scores are in [tuning of the learners](../setup/tuning.md). They are a choice of settings, not a result of the study.

## Code

Experiment `tuning` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list tuning`.

## See also

- [Tuning of the learners](../setup/tuning.md)
