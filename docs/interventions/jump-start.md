# Jump-start

[Home](../../README.md) / [Interventions](interventions.md)

The solver plays the first steps of a training episode, then the learner takes over.

- **Group:** start state
- **Uses the solver:** yes
- **Learners:** all

## What it does

The solver plays the first $h$ steps of its plan from the true start state, and the learner acts from the state reached. The solver's steps are not seen by the learner, not stored and not paid. The learner then has the full time limit. The reward is not changed.

$h$ is drawn uniformly in $\lbrace 0, \dots, T^*(s_0) - 1 \rbrace$ for each training episode, with $s_0$ the true start state: at least one step is left to the learner, and the true start remains possible. The distribution does not change during training.

## What it uses from the solver

$T^*$ and the plan.

## Why it was made

The hard part of exploration is the beginning: getting the helper in place and the crossing made. If the solver does that part, the learner often starts close to joint success and meets the full reward from the first episodes. The idea is that of [Uchendu et al. (2023)](../references.md), with the solver in the place of their guide policy.

## Why it should help

Layouts where joint success is far from the start or needs a long coordinated sequence. The states it starts from are on an optimal path, so the experience collected is around the behaviour to learn. Since the reward is not changed, there is nothing to fit that is absent at evaluation.

## Why it may not

1. Evaluation always starts from the true start state, which is only one of the possible starts in training: the learner gets less practice of the beginning, where the cooperation has to be set up.
2. The solver hands over states that only make sense with what came before (a helper standing in a beam): the learner must go on with a plan it did not start.
3. The starts cover the solver's one path, not the other ways to succeed.

## What the runs show

No tested result yet.

## Code

`SolverStart` with `mode="jump"` in [`sgl/episodes.py`](../../sgl/episodes.py).

## References

- **Uchendu et al. (2023).** Ikechukwu Uchendu, Ted Xiao, Yao Lu, Banghua Zhu, Mengyuan Yan, Joséphine Simon, Matthew Bennice, Chuyuan Fu, Cong Ma, Jiantao Jiao, Sergey Levine, Karol Hausman. *Jump-Start Reinforcement Learning*. Proceedings of the 40th International Conference on Machine Learning.

## See also

- [Reverse curriculum](reverse-curriculum.md)
- [The solver](../problem/solver.md)
