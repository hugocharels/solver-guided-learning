# RQ1: effect

[Home](../../README.md) / [Questions](questions.md)

Which interventions improve generalization to unseen layouts, and on which reward?

## How it is answered

Every method is trained on a pool of 500 generated layouts for a fixed number of steps, and its final policy is evaluated on layouts it has never seen ([the experiment](../experiments/rq1-generalization.md)).

- Each reward intervention and the plain learner are run on [both rewards](../problem/rewards.md).
- Each method is compared with the plain learner on the same reward, paired by learner and seed ([statistics](../setup/statistics.md)).
- The learners first get [tuned settings](../setup/tuning.md).

## Answer

No result yet: the runs started on 18 December 2026.

## See also

- [RQ1: generalization](../experiments/rq1-generalization.md)
- [Statistics](../setup/statistics.md)
