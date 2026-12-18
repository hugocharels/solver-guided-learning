# The two rewards

[Home](../../README.md) / [Problem](problem.md)

Every method is trained on one of two rewards. **Environment reward**: +1 for each agent that exits, +1 more when all have exited, -1 for a death. **Joint exit only**: +1 when all agents have exited, nothing else.

## The two rewards

- **The environment reward** (LLE's): +1 when an agent exits, +1 more when all agents have exited, -1 when an agent dies. Joint success is worth 3, an exit alone 1.
- **Joint exit only**: the team is paid +1 on the step of joint success and nothing else. Nothing for an exit alone, nothing for a death.

An intervention on the reward adds its term to one or the other.

## Why two

The environment's +1 for an exit alone pays the failure we want to avoid, so a reward term may do better when that pay is removed. The version on the environment reward is the one a user of LLE would write first.

The reward under an intervention is not a question of its own: it is a factor of every question, so each reward intervention and the plain learner are run on both.

## At evaluation

What is reported is joint success, which is the same event under both rewards ([metrics](../setup/metrics.md)).

## A known weakness

The [step penalty](../interventions/step-penalty.md) on joint exit only: a death ends the episode and stops the cost, and costs nothing else, so dying early is cheaper than waiting.

## Code

[`sgl/environment.py`](../../sgl/environment.py) for the environment reward, `JointExitOnly` in [`sgl/rewards.py`](../../sgl/rewards.py) for joint exit only.

## See also

- [The environment (LLE)](environment.md)
- [Metrics](../setup/metrics.md)
