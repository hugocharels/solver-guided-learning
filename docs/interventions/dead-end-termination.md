# Dead-end termination

[Home](../../README.md) / [Interventions](interventions.md)

A training episode stops as soon as joint success can no longer be reached, and that last step pays nothing.

- **Group:** episode
- **Uses the solver:** yes
- **Learners:** all

## What it does

A training episode ends as soon as it enters a dead end (both agents alive, $T^*$ infinite). The step that enters the dead end is the last of its episode, and **the environment pays nothing for it**: the learner does not receive the +1 of the exit that makes the level impossible. A reward term added on top keeps its own amount on that step ($T^*$ shaping still charges the dead end). A step on which an agent dies is not changed. No run of the article combines termination with a reward term.

## What it uses from the solver

The dead ends ([the solver](../problem/solver.md)).

## Why it was made

After a dead end, the rest of the episode can teach nothing about joint success, and those steps fill the replay memory. Termination changes two things at once: it stops spending training steps on an episode that can no longer succeed, and it takes back the pay of the step that makes success impossible, so it also changes the reward.

## Why the cut step pays nothing

The first version left the reward of the cut step as it was. The most common dead end is the helper that leaves through its exit too early, and the environment pays +1 for an exit. An episode could then be one step long, pay +1 and end; in the first runs (one seed, an indication) DQN settled on it ([the study](../experiments/dead-end-study.md)). With zero, that step is worth nothing.

## What it adds to LLE

LLE ends an episode in three cases: the time limit, joint success, or the death of an agent. Termination adds a fourth: the level can no longer be finished, whatever the time left. An agent that exits alone ends the episode only when that exit makes the level impossible, which is when the agent was still needed to block a beam.

## Its place in the study

The plain learner is run without and with it, so there are two baselines: "plain" and "plain, dead-end termination". It is compared with the plain learner like the others, but it is never added to another intervention.

## Why it may not help

1. Where the learner rarely enters a dead end, few steps are saved.
2. Removing the +1 of an exit removes a reward: on some layouts that exit is close to the solution.
3. Evaluation does not cut the episode.

## What the runs show

Tested, on layouts made so that dead ends are frequent: the share of the run during which the layout is solved is 0.32 with termination against 0.08 for the plain learner, better in 13 of 30 pairs of layout and learner and worse in none. Details in [the dead-end termination study](../experiments/dead-end-study.md).

## Code

`DeadEndTermination` in [`sgl/episodes.py`](../../sgl/episodes.py).

## See also

- [The solver](../problem/solver.md)
- [Glossary](../glossary.md)
- [Dead-end termination study](../experiments/dead-end-study.md)
