# Limitations

[Home](../README.md)

What the study does not show.

- **One environment.** Every layout is a layout of LLE: a grid, lasers, and one way of requiring cooperation. Whether the interventions carry over to another task that requires cooperation is not tested.
- **The solver lists states.** On a 5x5 layout with two agents it lists a few hundred states; for [level 6](experiments/level-6.md) it stores 363 million values. A larger task needs another kind of solver, and the interventions need what this one gives: $T^*$ for every state met in training.
- **Three learners.** The four questions are answered on DQN, VDN and QMIX. The plain IPPO and MAPPO learn almost nothing on the layouts of RQ1 with the settings tried ([tuning](setup/tuning.md)), so the imitation loss, made for them, is not evaluated.
- **One plan per layout.** The solver gives one shortest solution. Layouts with several shortest solutions, and what a learner gains from seeing more than one, are not explored.
- **Generalization inside one generator.** The test layouts come from the same generator as the training layouts, with the same size, number of agents and number of lasers. No run trains on one size and is evaluated on another.
- **A fixed number of steps.** Every method gets the same number of environment steps. A method that is ahead at that number may only be faster; at equal fit this is the case of most reward terms ([RQ1](experiments/rq1-generalization.md#better-or-only-faster)).
- **Settings chosen on the plain learner.** The settings of a learner are chosen on its plain version, on the environment reward ([tuning](setup/tuning.md)). An intervention is compared on these settings and not on the best settings for it.
- **Strengths set by hand.** The strength of each intervention is one value set by hand, the same for every learner, and no other value is tried (decided on 23 December 2026).
- **No method without a solver.** Exploration methods that use no solver are not run ([related work](problem/related-work.md)). The two reward terms that use no solver, the [cooperation bonus](interventions/cooperation-bonus.md) and [PBRS](interventions/pbrs.md), are the only controls of this kind.
- **One greedy episode per layout.** A policy is evaluated by its greedy actions, once per layout. A learner whose policy is random by design, such as IPPO and MAPPO, may do better when its actions are sampled.
- **One layout per difficulty.** Each of the eight hand-written layouts stands alone for its difficulty ([the layouts](problem/layouts.md)), so a result on it is about that layout.
