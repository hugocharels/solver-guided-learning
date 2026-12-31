# RQ1: effect

[Home](../../README.md) / [Questions](questions.md)

Which interventions improve generalization to unseen layouts, and on which reward?

## How it is answered

Every method is trained on a pool of 500 generated layouts for a fixed number of steps, and its final policy is evaluated on layouts it has never seen ([the experiment](../experiments/rq1-generalization.md)).

- Each reward intervention and the plain learner are run on [both rewards](../problem/rewards.md).
- Each method is compared with the plain learner on the same reward, paired by learner and seed ([statistics](../setup/statistics.md)).
- The learners first get [tuned settings](../setup/tuning.md).

## Answer

On the 500 test layouts, opened once on 28 December 2026, with ten seeds and DQN, VDN and QMIX together:

- **Better than plain on the same reward:** the five reward terms on both rewards, jump-start and the reverse curriculum. The highest means are the crossings potential on joint exit only (0.63) and the reverse curriculum (0.63), against 0.43 for plain.
- **Against one baseline** (made after the tests, described): plain on the environment reward is the better plain learner (0.43; 0.11 on joint exit only). Nine of these twelve stay above it. On joint exit only, T* shaping and the cooperation bonus are not clearly above it, and PBRS is below.
- **Not separated from plain:** demonstration replay, DQfD, dead-end termination. **Worse:** imitation only.
- **Which reward:** the crossings potential and the step penalty do better on joint exit only; plain, T* shaping, the cooperation bonus and PBRS do better on the environment reward.
- **It depends on the learner.** Against that baseline the nine methods gain 0.16 to 0.35 on QMIX, 0.08 to 0.21 on VDN and at most 0.10 on DQN, where PBRS loses 0.06.
- **The gap stays.** Joint success on training layouts minus test layouts is 0.29 for plain, 0.28 for the reverse curriculum, 0.30 for the crossings potential on joint exit only, 0.38 for T* shaping. No intervention closes it.
- **The solver is not always needed.** On the environment reward the cooperation bonus (no solver) is at 0.56, the crossings potential at 0.58 and T* shaping at 0.54. The two highest means do use the solver: they are 0.07 above the bonus, the best method without a solver (chosen after the results, not tested).
- **Better or only faster** (on the validation layouts, described, not tested): at equal fit, on the environment reward, only the reverse curriculum and jump-start keep a clear gain (+0.08 each); the reward terms are mostly faster ([details](../experiments/rq1-generalization.md#better-or-only-faster)).

## See also

- [RQ1: generalization](../experiments/rq1-generalization.md)
- [Statistics](../setup/statistics.md)
