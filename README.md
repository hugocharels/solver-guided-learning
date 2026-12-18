# Solver-guided learning

Notes and paper of the article _Solver-Guided Learning for Required Cooperation_, which is in progress: [the current draft](pdf/main.pdf). The code is added piece by piece in [`sgl/`](sgl/README.md).

Two agents in the [Laser Learning Environment](https://github.com/yamoling/lle) (LLE) must both reach an exit, and one has to block a laser so the other can cross. A [solver](docs/problem/solver.md) knows, for every state, how many steps are left to joint success. This project uses that knowledge **during training only** to help multi-agent reinforcement learning: the trained agents are then evaluated on their own, without the solver or any intervention.

This repository is also an [Obsidian](https://obsidian.md) vault: open the folder in Obsidian and start from `README.md`, the home note. Every note is an ordinary markdown file with relative links, so it reads the same on GitHub.

## Problem

| Note | In one line |
| --- | --- |
| [The environment (LLE)](docs/problem/environment.md) | The Laser Learning Environment: a grid world where agents of a colour block the laser of their colour, and die in a laser of another colour. |
| [Required cooperation](docs/problem/required-cooperation.md) | A layout requires cooperation when joint success is impossible unless one agent blocks a beam for the other. |
| [The two rewards](docs/problem/rewards.md) | Every method is trained on one of two rewards. |
| [The solver](docs/problem/solver.md) | Gives, for a state of a layout, $T^*$: the fewest steps left to joint success, or that joint success can no longer be reached. |
| [Related work](docs/problem/related-work.md) | What exists already: a privileged teacher for decentralized agents, demonstrations, start-state curricula, shaping, and generalization to unseen layouts. |
| [The layouts](docs/problem/layouts.md) | 5x5 grids with two agents and one laser, generated and certified to require cooperation, split into training, validation and test layouts. |

Words used everywhere are in the [glossary](docs/glossary.md), and the works cited in the [references](docs/references.md). What the study does not show is in the [limitations](docs/limitations.md).

## Questions

| Note | In one line |
| --- | --- |
| [RQ1: effect](docs/questions/rq1-effect.md) | Which interventions improve generalization to unseen layouts, and on which reward? |
| [RQ2: where](docs/questions/rq2-where.md) | On which layouts does each intervention help or hurt, and on which reward? |
| [RQ3: composition](docs/questions/rq3-composition.md) | Do interventions put together beat the best one alone? |
| [RQ4: scope](docs/questions/rq4-scope.md) | Do the interventions still help on larger layouts, with more agents and more lasers? |

## Interventions

| Group | Notes |
| --- | --- |
| Reward | [$T^*$ shaping](docs/interventions/tstar-shaping.md), [Crossings potential](docs/interventions/crossings-potential.md), [Cooperation bonus](docs/interventions/cooperation-bonus.md), [Step penalty](docs/interventions/step-penalty.md), [PBRS](docs/interventions/pbrs.md) |
| Start state | [Jump-start](docs/interventions/jump-start.md), [Reverse curriculum](docs/interventions/reverse-curriculum.md) |
| Data | [Demonstration replay](docs/interventions/demonstration-replay.md), [Imitation loss](docs/interventions/imitation-loss.md), [DQfD](docs/interventions/dqfd.md), [Imitation only](docs/interventions/imitation-only.md) |
| Episode | [Dead-end termination](docs/interventions/dead-end-termination.md) |

All of them, one line each: [interventions](docs/interventions/interventions.md).

## Learners

| Family | Notes |
| --- | --- |
| Value-based | [DQN](docs/learners/dqn.md), [VDN](docs/learners/vdn.md), [QMIX](docs/learners/qmix.md) |
| Policy gradient | [IPPO](docs/learners/ippo.md), [MAPPO](docs/learners/mappo.md) |

## Experimental setup

| Note | In one line |
| --- | --- |
| [Metrics](docs/setup/metrics.md) | The score of a policy is joint success: the share of evaluation episodes in which every agent exits, with the greedy policy and without the solver or any intervention. |
| [Statistics](docs/setup/statistics.md) | Each method is compared with the plain learner on the same reward, paired by learner and seed, with a correction over the family of comparisons. |
| [Tuning of the learners](docs/setup/tuning.md) | The settings of the plain learner are searched first, scored on the validation layouts; every method of a learner then runs with the setting kept. |

## Experiments

| Note | In one line |
| --- | --- |
| [The tuning runs](docs/experiments/tuning.md) | The runs that search the settings of each learner. |
| [RQ1: generalization](docs/experiments/rq1-generalization.md) | Each method trained on a pool of layouts and evaluated on layouts it has never seen. |
| [RQ2: short runs on one layout](docs/experiments/rq2-short-runs.md) | Each method trained on one layout in a short run, to see how fast that layout is learned. |
| [Dead-end termination study](docs/experiments/dead-end-study.md) | The plain learner with and without dead-end termination, on layouts where a dead end is easy to reach. |
| [Level 6](docs/experiments/level-6.md) | The methods on level 6 of LLE: a larger layout with four agents and several lasers. |

## Status

Work in progress.

- **Tested:** [dead-end termination](docs/experiments/dead-end-study.md) on layouts made for it.
- **Finished, not a result:** [the tuning runs](docs/experiments/tuning.md), which set the learner settings.
- **Running:** [RQ1](docs/experiments/rq1-generalization.md), since 18 December 2026.
- **Partly run, nothing reported:** [the short runs of RQ2](docs/experiments/rq2-short-runs.md), about 10,000 of 16,000 runs.
- **Indications, not tested:** [level 6](docs/experiments/level-6.md).
- **Not started:** [RQ3](docs/questions/rq3-composition.md), and the larger generated layouts of [RQ4](docs/questions/rq4-scope.md).

No result is reported before its runs are finished, and a comparison is called "better" only by [the rule of the test](docs/setup/statistics.md).

## Layout

| Path | What it is |
| --- | --- |
| `README.md` | This file, the home note. |
| `docs/` | The notes, one per thing, in one folder per group. Each folder has a note of its own name that lists its notes (`docs/problem/problem.md`, ...). Their pictures are the article's own files. |
| `paper/` | The article in [Typst](https://typst.app): `main.typ`, `style.typ`, `refs.bib`. It reads its pictures from `figures/` and `results/`. |
| `figures/` | The pictures that are not drawn from results: the layouts, the diagrams, the worked examples. Used by the article and by the notes. |
| `pdf/` | `main.pdf`, the compiled article. |
| [`results/`](results/README.md) | One folder per experiment: the table of its runs, the script that draws its figures, and the figures. |
| [`sgl/`](sgl/README.md) | The code, a Python package, added piece by piece: for now the solvers, the layouts, every intervention, the five learners, the training loop, the experiments of the article, and the code that turns runs into tables and tests. `tests/` has its tests. |
| `pyproject.toml`, `uv.lock` | The libraries the code needs, and their exact versions ([install](#install)). |
| [`layouts/`](layouts/README.md) | The layouts as text files: the 6,000 generated ones, the hand-written ones, level 6. |
| `.obsidian/` | The settings of the vault, shared so that everyone sees the same thing. The files that describe one person's open tabs are not in git. |

## Install

One command makes the environment, in the folder `.venv` of the repository:

```
uv sync
```

It needs [uv](https://docs.astral.sh/uv/) and git, and downloads Python if needed. It installs what [`pyproject.toml`](pyproject.toml) lists: the Laser Learning Environment 2.13.0, `multi-agent-rlenv` 4.4.0, PyTorch, and `marl`, the library of the learners, taken from [its repository](https://github.com/yamoling/marl) at the commit the experiments were run with. `uv.lock` records the exact version of every library, so everyone gets the same ones. The environment takes about 1.7 GB.

Then run anything with `uv run`, for example the tests: `uv run pytest`.

## Compile the article

From the root of the repository, with Typst 0.14:

```
typst compile --root . paper/main.typ pdf/main.pdf
```

The draft has a box "State of this draft" on its first page. The figures of its last appendix are drawn from invented values, to show the planned figures; each is marked in red.

## Author

Hugo Charels, Machine Learning Group, Université libre de Bruxelles.
