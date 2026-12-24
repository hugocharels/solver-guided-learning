# RQ1: effect

[Home](../../README.md) / [Questions](questions.md)

Which interventions improve generalization to unseen layouts, and on which reward?

## How it is answered

Every method is trained on a pool of 500 generated layouts for a fixed number of steps, and its final policy is evaluated on layouts it has never seen ([the experiment](../experiments/rq1-generalization.md)).

- Each reward intervention and the plain learner are run on [both rewards](../problem/rewards.md).
- Each method is compared with the plain learner on the same reward, paired by learner and seed ([statistics](../setup/statistics.md)).
- The learners first get [tuned settings](../setup/tuning.md).

## Answer

On the validation layouts, with ten seeds and DQN, VDN and QMIX together (the test layouts are not opened yet):

- **Better than plain on the same reward:** the five reward terms on both rewards, jump-start and the reverse curriculum. The highest means are the crossings potential on joint exit only (0.66) and the reverse curriculum (0.64), against 0.44 for plain.
- **Not separated from plain:** demonstration replay, DQfD, dead-end termination. **Worse:** imitation only.
- **Which reward:** the crossings potential and the step penalty do better on joint exit only; plain, T* shaping, the cooperation bonus and PBRS do better on the environment reward.
- The gains are mostly on VDN and QMIX, and small on DQN.

## See also

- [RQ1: generalization](../experiments/rq1-generalization.md)
- [Statistics](../setup/statistics.md)
