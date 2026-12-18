# Dead-end termination study

[Home](../../README.md) / [Experiments](experiments.md)

The plain learner with and without dead-end termination, on layouts where a dead end is easy to reach.

- **Answers:** no research question: it supports a design choice

## Question

What does ending an episode at a dead end change, on layouts where a dead end is easy to reach?

## Design

Six hand-written 5x5 layouts with one laser, where random play enters a dead end in most episodes ([the six layouts](../problem/layouts.md)).

Each run trains one learner on one layout for 100,000 steps with the hand-set settings, plain or plain with [termination](../interventions/dead-end-termination.md): 60 combinations of layout, learner and method, 10 seeds each.

## State

600 runs, complete and tested.

## Results

**What termination removes.** On these layouts the plain learner spends most of its training after a dead end: in 26 of the 30 pairs of layout and learner, 76% to 96% of its training steps are played in an episode that can no longer succeed (mean of the ten seeds, `share_after` in [`training-steps.csv`](../../results/dead-end-study/training-steps.csv); in the 4 others, DQN, VDN and QMIX on hold the beam and VDN on three exits, 22% to 69%).

**A first version, dropped** (one seed, an indication). The first runs ended the episode at the dead end and left the reward of that step as it was. Over the 30 pairs it was above the plain learner in that seed (0.21 against 0.11, [`first-version.csv`](../../results/dead-end-study/first-version.csv)), but DQN solved none of the layouts, where plain DQN solved two: the helper steps on the exit, is paid for it, and the episode ends, so the learner settles on episodes of one step.

**The version used** (the cut step pays nothing). The share of the run during which the layout is solved, averaged over the 30 pairs and the ten seeds, is **0.32 with termination against 0.08 for the plain learner**.

- The mean is higher with termination in 24 of the 30 pairs and lower in none; in the six others (IPPO and MAPPO on beside exit, exit on path and door) neither version ever solves the layout.
- By the rule of [the test](../setup/statistics.md), termination is **better** than plain in 13 of the 30 pairs and worse in none: the five learners on hold the beam and on three exits, DQN and VDN on between exits, and VDN on exit on path.
- By learner, over the six layouts: VDN 0.56 against 0.18, DQN 0.45 against 0.11, QMIX 0.30 against 0.08, MAPPO 0.15 against 0.00, IPPO 0.13 against 0.00.
- Of the 17 other pairs, 6 are never solved by either version; the 11 others are not separated.

![Dead-end termination: share of the run solved, plain against termination](../../results/dead-end-study/learning.png)

*10 seeds per bar. The plain learner (filled bars) and the plain learner with termination (hatched bars). Dots are seeds; the number above a pair of bars is the change of the mean, with a star when termination is better by the rule of the test.*

## What it does not show

These layouts were made so that dead ends are frequent. On ordinary layouts the learner enters a dead end less often, and termination may save little.

## Code

Experiment `dead-end-study` in [`sgl/experiments.py`](../../sgl/experiments.py). List its runs with `uv run python -m sgl.experiments list dead-end-study`.

## Tables and figures

The table of the runs, the script that draws the figures and the figures are in [`results/dead-end-study/`](../../results/dead-end-study).

## See also

- [Dead-end termination](../interventions/dead-end-termination.md)
