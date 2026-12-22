# RQ3: composition

[Home](../../README.md) / [Questions](questions.md)

Do interventions put together beat the best one alone?

## How it is answered

In two ways.

- **On the same layout**: combinations of interventions of different groups, for example a reward term with a start-state intervention.
- **One per layout**: each training layout is trained with the intervention that suits it.

First a count from the runs of [RQ1](rq1-effect.md): the validation layouts solved by at least one intervention, against those solved by the best single one. It is a first indication and decides nothing. A pilot does: three combinations and the one-per-layout method, on DQN, VDN and QMIX with three seeds (36 runs). A way of combining gets the ten seeds only if it is above the best single intervention in the pilot, on the validation layouts.

To define before any run of the second way: the rule that gives a generated layout its type, and the rule that chooses the intervention of a type.

## Answer

Nothing run yet.

## See also

- [RQ1: effect](rq1-effect.md)
