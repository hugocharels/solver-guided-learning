# Results

[Home](../README.md)

One folder per experiment. Each holds the table of its runs, the script that draws its figures from that table, and the figures.

| Folder | Experiment | Tables | Figures |
| --- | --- | --- | --- |
| [`dead-end-study/`](dead-end-study) | [Dead-end termination study](../docs/experiments/dead-end-study.md) | `curves.csv`, `tests.csv` | `learning.png`, `curves.png` |
| [`level-6/`](level-6) | [Level 6](../docs/experiments/level-6.md) | `curves.csv` | `mean-joint.png`, `mean-exit.png` |
| [`rq2-short-runs/`](rq2-short-runs) | [RQ2: short runs on one layout](../docs/experiments/rq2-short-runs.md) | `curves.csv.gz` | `solved-mean.png`, `solved.png`, `curves-mean.png`, `curves-<learner>.png` |

## Draw the figures again

From the root of the repository, with [uv](https://docs.astral.sh/uv/) (each script names the packages it needs):

```
uv run results/dead-end-study/plot.py
uv run results/level-6/plot.py
uv run results/rq2-short-runs/plot.py
```

The top of each `plot.py` says what the columns of its table are and what each figure shows. `common.py` holds what the three scripts share: the colour of each method and learner, and how steps are written.

## The tables

A table has one row per run and evaluation: the learner, the method, the seed, the training step, and `joint`, which is 1 when the greedy policy solves the layout at that evaluation. They are copies of the tables written by the training code, with readable names and only the columns the figures use. The table of the short runs is compressed because it has 498,600 rows.

`dead-end-study/tests.csv` is the result of the statistical test of that study ([statistics](../docs/setup/statistics.md)). It is written by `dead-end-study/tests.py` from `curves.csv`: `uv run python results/dead-end-study/tests.py`.

New runs made with this repository are turned into such tables by [`sgl/results.py`](../sgl/results.py).
