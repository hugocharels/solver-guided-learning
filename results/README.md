# Results

[Home](../README.md)

One folder per experiment. Each holds the tables of its runs, the scripts that compute its numbers or draw its figures from them, and the figures.

| Folder | Experiment | Tables | Scripts | Figures |
| --- | --- | --- | --- | --- |
| [`dead-end-study/`](dead-end-study) | [Dead-end termination study](../docs/experiments/dead-end-study.md) | `curves.csv`; `tests.csv`; `training-steps.csv` and `first-version.csv` (training steps played after a dead end, and the first version in its one seed) | `plot.py`, `tests.py` | `learning.png`, `curves.png` |
| [`tuning/`](tuning) | [Tuning](../docs/setup/tuning.md) | `curves.csv`, `ranking.csv` | `rank.py` | |
| [`short-run-settings/`](short-run-settings) | [Short-run settings check](../docs/setup/tuning.md#why-the-short-runs-have-their-own-settings) | `curves.csv`, `summary.csv` | `summary.py` | |
| [`short-run-tuning/`](short-run-tuning) | [Tuning of the short runs](../docs/setup/tuning.md#tuning-of-the-short-runs) | `curves.csv.gz`, `ranking.csv` | `rank.py` | |
| [`rq2-properties/`](rq2-properties) | [RQ2 on the layouts of RQ1](../docs/questions/rq2-where.md) | `per-layout.csv.gz` (each run of RQ1 on each validation layout, method names of the earlier repository), `per-layout-test.csv.gz` (RQ1 and RQ3, test layouts), `layout-properties-test.csv`, `models.csv`, `models-test.csv` | `scripts/rq2_analysis.py` of the earlier repository (models), `gain.py`, `effects.py` (figures) | `effects.png` (test layouts), `gain.png` |
| [`rq3/`](rq3) | [RQ3: composition](../docs/questions/rq3-composition.md) | `curves.csv`, `final-test.csv`, `summary.csv`, `tests.csv`, `start-values.csv` | `tests.py`, `plot.py`, `import_layout.py` | `final.png`, `per-layout.png` |
| [`rq4/`](rq4) | [RQ4: scope](../docs/questions/rq4-scope.md) | none yet: `curves.csv`, `summary.csv` and `tests.csv` when the first whole seed is in | `import_table.py`, `tests.py`, `plot.py` | `final.png`, `scale.png`, then |
| [`level-6/`](level-6) | [Level 6](../docs/experiments/level-6.md) | `curves.csv` | `plot.py` | `mean-joint.png`, `mean-exit.png` |
| [`rq1/`](rq1) | [RQ1: generalization](../docs/experiments/rq1-generalization.md) | `curves.csv`, `final-test.csv`, `outcomes.csv`, `summary.csv`, `measures.csv`, `baseline.csv`, `tests.csv` | `plot.py`, `measures.py`, `baseline.py`, `import_table.py`, `import_test.py` | `final.png`, `curves.png`, `fit-vs-generalization.png`, `equal-fit.png`, `fit-path.png`, `outcomes.png` |
| [`rq1-longer/`](rq1-longer) | [RQ1, three times longer](../docs/questions/rq1-effect.md) | none yet: `curves.csv`, `summary.csv` and `tests.csv` when the runs are in | `import_table.py`, `tests.py` | |
| [`rq2-short-runs/`](rq2-short-runs) | [RQ2: short runs on one layout](../docs/experiments/rq2-short-runs.md) | `curves.csv.gz`, `tests.csv` | `tests.py`, `plot.py` | `gain.png`, `solved-mean.png`, `solved.png`, `curves-mean.png`, `curves-<learner>.png` |
| [`rq2-generated-layouts/`](rq2-generated-layouts) | [RQ2: the 60 generated layouts](../docs/experiments/rq2-short-runs.md#the-60-generated-layouts) | `speed.csv` (share of the run solved per learner, method, reward and layout, method names of the earlier repository), `layouts.csv` (the properties), `properties.csv` (the models), `length.csv` | `scripts/figures.py rq2gen` and `scripts/rq2_speed.py` of the earlier repository (tables), `plot.py` (figures) | `properties.png`, `speed.png` |

## Compute and draw again

From the root of the repository, with [uv](https://docs.astral.sh/uv/) (each script names the packages it needs):

```
uv run results/dead-end-study/plot.py
uv run results/level-6/plot.py
uv run results/rq1/plot.py
uv run results/rq1/baseline.py
uv run python results/rq1-longer/tests.py
uv run python results/rq2-short-runs/tests.py
uv run results/rq2-short-runs/plot.py
uv run python results/dead-end-study/tests.py
uv run python results/tuning/rank.py
uv run python results/short-run-settings/summary.py
uv run python results/short-run-tuning/rank.py
uv run python results/rq3/tests.py
uv run results/rq3/plot.py
uv run python results/rq4/tests.py
uv run results/rq4/plot.py
```

The top of each `plot.py` says what the columns of its table are and what each figure shows. `common.py` holds what the plot scripts share: the colour of each method and learner, and how steps are written.

## The tables

A table has one row per run and evaluation: the learner, the method, the seed, the training step, and `joint`, which is 1 when the greedy policy solves the layout at that evaluation. They are copies of the tables written by the training code of the earlier repository, with readable names, the evaluation columns `joint`, `exit_rate` and `death`, and without what no script needs. The table of the short runs is compressed because it has 240,000 rows.

The table of level 6 also has runs made with one seed in its first round (IPPO and MAPPO, the data interventions, "plain, dead-end termination", the crossings potential on joint exit only). `plot.py` draws only the methods with five seeds, and these runs cannot be made with this repository.

`dead-end-study/training-steps.csv` and `first-version.csv` come from the training logs of the earlier repository, which are not here.

`dead-end-study/tests.csv` is the result of the statistical test of that study ([statistics](../docs/setup/statistics.md)). It is written by `dead-end-study/tests.py` from `curves.csv`: `uv run python results/dead-end-study/tests.py`.

New runs made with this repository are turned into such tables by [`sgl/results.py`](../sgl/results.py) (in `results/<experiment>/`: `curves.csv`, `final-<split>.csv`, `per-layout-<split>.csv`, `tests.csv`).
