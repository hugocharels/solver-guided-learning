# Code

[Home](../README.md)

The package `sgl` (`from sgl import solver, layouts`). It is added piece by piece; what is listed here is what is in the repository.

| File | What it does | Note |
| --- | --- | --- |
| [`solver.py`](solver.py) | The exact solver of a small layout: $T^*$ of every state, the dead ends, the plan, the crossings left. | [The solver](../docs/problem/solver.md) |
| [`dense_solver.py`](dense_solver.py) | The solver of a layout too large for `solver.py`, used for level 6: $T^*$ of every placement of the agents, in one array kept in a file. | [Level 6](../docs/experiments/level-6.md) |
| [`environment.py`](environment.py) | The plain environment of a layout: LLE with its own reward, the one of every evaluation. | [The environment](../docs/problem/environment.md) |
| [`rewards.py`](rewards.py) | The two rewards and the five reward interventions, as wrappers around the environment. | [The two rewards](../docs/problem/rewards.md), [interventions](../docs/interventions/interventions.md) |
| [`episodes.py`](episodes.py) | Jump-start, the reverse curriculum and dead-end termination, and `training`, the training environment of a layout with its reward and interventions. | [Jump-start](../docs/interventions/jump-start.md), [reverse curriculum](../docs/interventions/reverse-curriculum.md), [dead-end termination](../docs/interventions/dead-end-termination.md) |
| [`pool.py`](pool.py) | The environment a learner sees: several layouts, one per episode, with the time limit. | |
| [`learners.py`](learners.py) | The five learners, built from `marl` with the settings of a run. | [Learners](../docs/learners/learners.md) |
| [`evaluation.py`](evaluation.py) | The plain evaluation of a policy (greedy, no solver, no intervention), and the saved networks of a run. | [Metrics](../docs/setup/metrics.md) |
| [`training.py`](training.py) | One training run: one learner, one method, one seed, with its logs and evaluations. | |
| [`demonstrations.py`](demonstrations.py) | The solver's stream of episodes and the four data interventions: demonstration replay, the imitation loss, DQfD, imitation only. | [Demonstration replay](../docs/interventions/demonstration-replay.md) |
| [`experiments.py`](experiments.py) | The experiments of the article: the runs each one is made of, the settings of the learners, and the command that runs them. | [Experiments](../docs/experiments/experiments.md), [tuning](../docs/setup/tuning.md) |
| [`results.py`](results.py) | From the folders of the runs to the tables of `results/`: every evaluation of every run, the saved networks played on the validation or test layouts, and the tests of RQ1. | [Metrics](../docs/setup/metrics.md) |
| [`statistics.py`](statistics.py) | The three statistical tests over seeds, the Holm correction, and the rule for "better". | [Statistics](../docs/setup/statistics.md) |
| [`properties.py`](properties.py) | Properties of a layout without training: from the solver (length of the solution, temptation, delay, ...) and from random play. | [The layouts](../docs/problem/layouts.md), [RQ2](../docs/questions/rq2-where.md) |
| [`layouts.py`](layouts.py) | Reads the layout files, cuts the generated ones in training, validation and test, and can draw them again. | [The layouts](../docs/problem/layouts.md) |

Not here, on purpose: what no experiment of the article uses, such as MAPPO with a critic on the state (only in early runs on level 6), imitation then RL, DAgger and the literature methods. A stopped run started again begins from zero.

## Run it

From the root of the repository, after `uv sync` ([install](../README.md#install)).

```
uv run pytest                      # the tests of tests/
uv run python -m sgl.layouts       # draws the 6,000 generated layouts again and compares them with the files
uv run python -m sgl.dense_solver layouts/level-6.txt   # builds the array of level 6 in cache/ (363 MB, about 17 minutes)
uv run figures/draw_layouts.py     # the pictures of the hand-written layouts and of level 6
uv run figures/reward_example.py   # the worked example of the reward terms: its table and pictures
```

## Run an experiment

```
uv run python -m sgl.experiments list rq1                                   # the runs of one seed, and which are finished
uv run python -m sgl.experiments run rq1 --seed 0 --jobs 20 --gpus 4,5,6,7  # runs what is left, 20 at a time
uv run python -m sgl.experiments run rq2-short-runs --only "reference/vdn/*" --jobs 4
```

The experiments are `tuning`, `rq1`, `rq2-short-runs`, `dead-end-study` and `level-6`. A run is written in `runs/<experiment>/<name>/seed-<seed>/` (not in git) and skipped when it is finished there.

## From the runs to the tables

```
uv run python -m sgl.results collect rq1                  # results/rq1/curves.csv: every evaluation of every finished run
uv run python -m sgl.results final rq1 --on validation    # the saved networks of each run on the validation layouts: final-validation.csv, per-layout-validation.csv
uv run python -m sgl.results final rq1 --on test --open-test   # the final numbers: only once
uv run python -m sgl.results tests rq1                    # results/rq1/tests.csv: the paired tests
uv run python results/dead-end-study/tests.py             # the tests of the dead-end study, from its table
```

## A training run

```python
from sgl import layouts, training

run = training.Run(
    learner="vdn",
    train=layouts.split("train", size=500),            # the training layouts
    evaluation=layouts.split("validation"),            # layouts never trained on
    steps=2_000_000,
    method=dict(term="T* shaping", joint_exit_only=True),   # empty: the plain learner
)
training.run(run, "runs/vdn-tstar-seed0")              # writes train.csv, eval.csv and the last five networks there
```

The keys of `method` are the arguments of `episodes.training`: `term`, `strength`, `joint_exit_only`, `discount`, `start`, `curriculum`, `dead_end_termination`. A data intervention is given apart, for example `data=dict(kind="demonstration replay", every=4)`; the four kinds are listed in `training._with_data`.

## The solver, an example

```python
from lle import World
from sgl import layouts, solver

world = World(layouts.hand_written("temptation"))
table = solver.t_star(world)                  # state -> T*
world.reset()
print(table[solver.key(world.get_state())])   # 4: the shortest solution has four steps
print(solver.plan(world, table))              # its joint actions
print(len(solver.dead_ends(table)))           # the states from which joint success is no longer possible
```
