# RQ4: scope

[Home](../../README.md) / [Questions](questions.md)

Do the interventions still help on larger layouts, with more agents and more lasers?

## How it is answered

The plain learner and the four best interventions of [RQ1](rq1-effect.md) (chosen on the validation layouts) on generated 7x7 layouts with three agents and two lasers, apart for each kind of required cooperation:

- **chain**: an agent that is helped helps another one in turn;
- **two helpers**: one agent must be helped by the two others;
- **one helper**: one agent must help the two others;
- **mutual**: two agents must help each other.

A layout requires exactly one of the four. Each kind has 2,500 training layouts (500 per seed) and 500 for evaluation. DQN, VDN and QMIX, five seeds, 300 runs. Running since 29 December 2026 with the code of the earlier repository; a run takes 4.4 to 5.1 hours with six on a GPU, so about four days on four GPUs (an estimate).

[Level 6](../experiments/level-6.md) of LLE, 13x12 with four agents and three lasers, is a case study: one layout, so it measures how well that layout is learned, not generalization.

**The test**, fixed on 29 December 2026 before any run had finished: on each kind, each of the four interventions against plain on the environment reward (the only plain run here), the learners together, paired by learner and seed (15 pairs), on joint success on the 500 evaluation layouts. One family of 16 comparisons, the rule of [RQ1](../setup/statistics.md): corrected p below 0.05 and a mean difference of at least 0.03. Per learner, the mean difference as a number. The kinds are not tested against one another. The scripts are in [`results/rq4/`](../../results/rq4) and were written before any score was read: `import_table.py` takes whole seeds from the table of the earlier repository, `tests.py` makes the test, `plot.py` the figures. Until the five seeds are in, every comparison is "pending"; `summary.csv` already gives the means of the seeds that are in.

## Answer

No tested result yet. Level 6 has five seeds on three learners, reported as an indication in its note.

## See also

- [Level 6](../experiments/level-6.md)
