# Cooperation bonus

[Home](../../README.md) / [Interventions](interventions.md)

Pays a bonus when an agent crosses a beam that another agent blocks. A control of the reward group: it does not use the solver.

- **Group:** reward
- **Uses the solver:** no
- **Learners:** all

## What it does

A bonus $b$ paid once per laser and per episode, on the first step in which an agent stands in a beam of another colour that a teammate blocks. Nothing is ever taken back, and it never charges anything. It is not a potential.

**Strength used:** $b = 0.5$

## What it uses from the solver

Nothing in training: that a teammate blocks the beam is read from the state. The certificate of the layout is what makes every such crossing a required one.

## Why it was made

It is the simplest reward one can write for cooperation: one event, one number, no table. It is one of the two controls of the reward group that do not use the solver, with [PBRS](pbrs.md).

## Why it should help

The event looks the same on every layout (an agent in a blocked beam), so what is learned from it may carry over to new layouts better than a value per state.

## Why it may not

1. Sparse, like the [crossings potential](crossings-potential.md).
2. Not a potential: a team can collect the bonus and stop there, since crossing without reaching the exits becomes worth something.
3. It pays the team without saying which agent helped.
4. With several lasers it pays once per laser, however many crossings the solution needs.

## What the runs show

No tested result yet.

## Code

`CooperationBonus` in [`sgl/rewards.py`](../../sgl/rewards.py). A worked example on one layout, step by step: [`figures/reward_example.py`](../../figures/reward_example.py).

## See also

- [Crossings potential](crossings-potential.md)
- [PBRS](pbrs.md)
