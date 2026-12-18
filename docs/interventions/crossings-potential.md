# Crossings potential

[Home](../../README.md) / [Interventions](interventions.md)

Adds $c(n - n')$ to the reward of each step, where $n$ and $n'$ are the crossings left on the solver's solution before and after the step.

- **Group:** reward
- **Uses the solver:** yes
- **Learners:** all

## What it does

A potential on the crossings left: the term added at a step is

$$F(s, s') = c \bigl(n(s) - n(s')\bigr)$$

with $n(s)$ the required crossings left in state $s$ ([the solver](../problem/solver.md)).

- The crossing ($n$ from 1 to 0) is paid $+c$.
- If the helped agent steps back to the side it came from, the crossing is to make again and the pay is taken back; made again, it is paid again. So over an episode the crossing is paid once, however many times it is made.
- It does not pay the helper for stepping into its beam.
- It does not charge a dead end entered before the crossing.
- A dead end entered after the crossing takes the pay back.

The discount inside the term is 1 in the same runs as for [$T^*$ shaping](tstar-shaping.md).

**Strength used:** $c = 0.5$

## What it uses from the solver

$n$ for every state.

## Why it was made

The crossing of a blocked beam is the cooperative step of the task, and the environment pays nothing for it. This term pays exactly that step. It is the [cooperation bonus](cooperation-bonus.md) in the form of a potential: the pay is taken back when the team crosses and then undoes it, so it should not teach "cross and stop".

## Why it should help

It marks the bottleneck and leaves the rest of the path to the learner, so there is less to fit per layout than with $T^*$ shaping. It should help where the difficulty is the crossing itself.

## Why it may not

1. It is as sparse as the problem it addresses: a crossing must first happen by chance, and it needs two agents in the right places at the same time.
2. It gives no guidance before the crossing or after it.
3. It does not charge the main mistake, the helper that exits alone before the crossing.

## What the runs show

No tested result yet.

## Code

`CrossingsPotential` in [`sgl/rewards.py`](../../sgl/rewards.py). A worked example on one layout, step by step: [`figures/reward_example.py`](../../figures/reward_example.py).

## See also

- [The solver](../problem/solver.md)
- [$T^*$ shaping](tstar-shaping.md)
- [Cooperation bonus](cooperation-bonus.md)
