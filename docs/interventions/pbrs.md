# PBRS

[Home](../../README.md) / [Interventions](interventions.md)

LLE's own potential-based reward shaping: pays the first time an agent steps into a beam. A control of the reward group: it does not use the solver.

- **Group:** reward
- **Uses the solver:** no
- **Learners:** all

## What it does

The shaping that the LLE library already provides: $+c$ the first time each agent stands on a tile of each beam in an episode, the beam of its own colour included. So it pays the helper when it steps into its beam to block it, and the helped agent when it crosses. Nothing is taken back.

Two differences with the library's version: the observation is not changed here (the library can add to it which beams each agent has entered), and an agent that dies in a beam is not paid.

**Strength used:** $c = 1$

## What it uses from the solver

Nothing.

## Why it was made

It is the shaping that existed before this work, and the reference to compare with. Comparing it with the [cooperation bonus](cooperation-bonus.md) and the [crossings potential](crossings-potential.md) shows whether the solver adds anything to a reward for entering beams. It pays the helper for entering its beam whatever happens next.

## Why it should help

Beams are where cooperation happens: paying agents for entering them draws exploration to the bottleneck, at no cost and on any layout.

## Why it may not

1. It pays entering a beam, not helping: an agent that walks through the beam of its own colour is paid like one that was helped.
2. It draws agents to beams that kill them.
3. The pay is kept whatever happens next.

## What the runs show

No tested result yet.

## Code

`PBRS` in [`sgl/rewards.py`](../../sgl/rewards.py). A worked example on one layout, step by step: [`figures/reward_example.py`](../../figures/reward_example.py).

## See also

- [The environment (LLE)](../problem/environment.md)
- [Cooperation bonus](cooperation-bonus.md)
