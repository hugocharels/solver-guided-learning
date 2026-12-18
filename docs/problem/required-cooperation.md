# Required cooperation

[Home](../../README.md) / [Problem](problem.md)

A layout requires cooperation when joint success is impossible unless one agent blocks a beam for the other.

## Definition

Joint success is impossible unless an agent crosses a beam that its teammate blocks. The agent that blocks is the *helper*, the one that crosses is the *helped agent* ([glossary](../glossary.md)).

## Why it is hard for a learner

- **The help is not paid.** The agent that blocks the beam receives nothing for that step. The step is necessary for the team and unrewarded: a zero-incentive transition ([Molinghen and Lenaerts (2025)](../references.md)).
- **The reward is sparse.** Nothing is paid before an exit, and joint success needs both agents in the right places in the right order.
- **The wrong behaviour is paid.** An agent that walks to its exit alone receives +1 at once ([the environment reward](rewards.md)). If its teammate still needed it, the team can no longer succeed, but nothing says so.

## What was known before

The certification article of the group ([Molinghen, Charels and Lenaerts (2026)](../references.md)) generates many layouts and certifies that each one requires cooperation. It trains five learners on pools of such layouts, in runs of 150,000 steps, and reports that they rarely reach joint success on layouts they were not trained on. Its typical failure is one agent that exits alone.

## The idea of this study

Use [the solver](solver.md) during training only, so that agents learn to cooperate and keep that skill where no solver is available. Evaluation is never changed ([metrics](../setup/metrics.md)), so an intervention cannot win by changing what is measured.

## References

- **Molinghen and Lenaerts (2025).** Yannick Molinghen, Tom Lenaerts. *Zero-Incentive Dynamics: a look at reward sparsity through the lens of unrewarded subgoals*. arXiv preprint. <https://doi.org/10.48550/arXiv.2507.01470>
- **Molinghen, Charels and Lenaerts (2026).** Yannick Molinghen, Hugo Charels, Tom Lenaerts. *Certifying Cooperation: A Novel Approach to Cooperative Multi-Agent Task Generation*. arXiv preprint. <https://arxiv.org/abs/2609.06586>

## See also

- [The environment (LLE)](environment.md)
- [The solver](solver.md)
- [Glossary](../glossary.md)
