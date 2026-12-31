# Related work

[Home](../../README.md) / [Problem](problem.md)

What exists already: a privileged teacher for decentralized agents, demonstrations, start-state curricula, shaping, and generalization to unseen layouts.

This study does not claim any of its interventions as new. What follows is what was read, by theme; the full entries are in the [references](../references.md).

## A privileged teacher for decentralized agents

The closest work is [Lee and Lee (2019)](../references.md): an exact solution of the centralized version of a task generates demonstrations, which are mixed into the update of a decentralized learner; the solution is not used at execution. They evaluate it on small fixed benchmarks, without unseen layouts or other interventions. Other work learns the teacher instead of solving the task exactly ([Lin et al. (2022)](../references.md); [Zhao et al. (2022)](../references.md); [Chen et al. (2024)](../references.md); [Li, Xie and Lu (2026)](../references.md)). [Cai et al. (2024)](../references.md) show that distilling an expert with privileged information can fail under partial observation; a solver that sees the whole layout is such an expert.

## Planners and demonstrations

In multi-agent path finding, demonstrations from a centralized planner train decentralized policies ([Sartoretti et al. (2019)](../references.md); [Andreychuk et al. (2025)](../references.md)), and a planner can be part of the policy at execution ([Skrynnik et al. (2024)](../references.md)). Path finding has no step that one agent must take for another at no gain. Demonstrations in cooperative learning have been given per agent ([Yu et al. (2024)](../references.md)), as sub-optimal team demonstrations ([Peng, Xing and Cao (2020)](../references.md)) or as single-agent demonstrations ([Wang et al. (2025)](../references.md)). In single-agent learning, DQfD adds demonstrations to the replay with a margin loss and pre-training ([Hester et al. (2018)](../references.md)), and [Nair et al. (2018)](../references.md) use demonstrations to overcome exploration with a sparse reward. See [the data interventions](../interventions/demonstration-replay.md).

## Start states and curricula

Starting episodes near the goal and moving the start back is reverse curriculum generation ([Florensa et al. (2017)](../references.md)) and Backplay ([Resnick et al. (2018)](../references.md)); starting from states of one demonstration is used by [Salimans and Chen (2018)](../references.md); a guide policy that plays the first steps of an episode is [Uchendu et al. (2023)](../references.md); [Tao et al. (2024)](../references.md) combine reverse and forward curricula. In multi-agent path finding a reverse curriculum has been placed on the goal ([Phan et al. (2024)](../references.md)). See [jump-start](../interventions/jump-start.md) and [reverse curriculum](../interventions/reverse-curriculum.md).

## Shaping and exploration without a solver

Exploration bonuses ([Burda et al. (2019)](../references.md); [Pathak et al. (2017)](../references.md)), committed exploration ([Mahajan et al. (2019)](../references.md)), a hierarchy of policies ([Xu et al. (2023)](../references.md)) and subgoals ([Jeon et al. (2022)](../references.md)) address the same lack of successful episodes without a solver. States from which the task can no longer be solved have been studied for exploration ([Fatemi et al. (2019)](../references.md)); here the solver gives them. None of them is run in this study ([limitations](../limitations.md)). Potential-based shaping leaves the optimal policy unchanged under its conditions ([Ng, Harada and Russell (1999)](../references.md)); it has been combined with difference rewards ([Devlin et al. (2014)](../references.md)), and potentials have been computed from symbolic plans ([Devlin and Kudenko (2016)](../references.md)). In single-agent classical planning, [Gehring et al. (2022)](../references.md) turn planning heuristics into dense rewards. [$T^*$ shaping](../interventions/tstar-shaping.md) is of this family, with a potential from an exact solver; it is not policy-invariant here, because of the step into a dead end and the time limit.

## Generalization to unseen layouts

Training on a pool of generated levels and evaluating on unseen ones is the protocol of [Cobbe et al. (2019)](../references.md) and [Cobbe et al. (2020)](../references.md); [Kirk et al. (2023)](../references.md) survey this setting. In cooperative learning, two studies on Overcooked evaluate on layouts not seen in training: [Jha et al. (2025)](../references.md) train on many generated layouts, and [Ruhdorfer et al. (2025)](../references.md) find that methods that generate the training layouts as a curriculum generalize poorly. Both change the training layouts; here the layouts are fixed and the help given on them changes.

## What was not found

No work was found that compares several solver-derived interventions on a benchmark where cooperation is required and unrewarded, evaluated without the solver on unseen generated layouts. No work on LLE was found that uses a solver, a curriculum or demonstrations; the follow-up read is a diagnosis of zero-incentive transitions ([Molinghen and Lenaerts (2025)](../references.md)). These are statements about the papers read, not claims that no such work exists.

## See also

- [Required cooperation](required-cooperation.md)
- [Demonstration replay](../interventions/demonstration-replay.md)
- [Limitations](../limitations.md)
