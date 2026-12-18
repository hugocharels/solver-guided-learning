# Solver-guided learning

Notes and paper of the article _Solver-Guided Learning for Required Cooperation_, which is in progress: [the current draft](pdf/main.pdf). The code is added piece by piece in [`sgl/`](sgl/README.md).

Two agents in the [Laser Learning Environment](https://github.com/yamoling/lle) (LLE) must both reach an exit, and one has to block a laser so the other can cross. A [solver](docs/problem/solver.md) knows, for every state, how many steps are left to joint success. This project uses that knowledge **during training only** to help multi-agent reinforcement learning: the trained agents are then evaluated on their own, without the solver or any intervention.

This repository is also an [Obsidian](https://obsidian.md) vault: open the folder in Obsidian and start from `README.md`, the home note. Every note is an ordinary markdown file with relative links, so it reads the same on GitHub.

## The notes

| Group | What is in it |
| --- | --- |
| [Problem](docs/problem/problem.md) | The environment, required cooperation, the two rewards, the solver, the layouts, related work. |
| [Questions](docs/questions/questions.md) | RQ1 effect, RQ2 where, RQ3 composition, RQ4 scope. |
| [Interventions](docs/interventions/interventions.md) | Five on the reward, two on the start state, four on the data, one on the episode. |
| [Learners](docs/learners/learners.md) | DQN, VDN, QMIX, IPPO, MAPPO. |
| [Experimental setup](docs/setup/setup.md) | Metrics, statistics, the tuning of the learners. |
| [Experiments](docs/experiments/experiments.md) | What is done, running and planned. |

Words used everywhere are in the [glossary](docs/glossary.md), and the works cited in the [references](docs/references.md). What the study does not show is in the [limitations](docs/limitations.md).

## Status

Work in progress: the state of each experiment is in [experiments](docs/experiments/experiments.md). No result is reported before its runs are finished, and a comparison is called "better" only by [the rule of the test](docs/setup/statistics.md).

## Layout

| Path | What it is |
| --- | --- |
| `README.md` | This file, the home note. |
| `docs/` | The notes, one per thing, in one folder per group. Each folder has a note of its own name that lists its notes (`docs/problem/problem.md`, ...). Their pictures are the article's own files. |
| `paper/` | The article in [Typst](https://typst.app): `main.typ`, `style.typ`, `refs.bib`. It reads its pictures from `figures/` and `results/`. |
| [`figures/`](figures/README.md) | The pictures that are not drawn from results: the layouts, the diagrams, the worked examples. Used by the article and by the notes; where each comes from is in its README. |
| `pdf/` | `main.pdf`, the compiled article. |
| [`results/`](results/README.md) | One folder per experiment: the tables of its runs, the scripts that compute its numbers and draw its figures, and the figures. |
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

The draft is the one of 14 December 2026: its box "State of this draft" and its setup are older than the tuning and RQ1, and [experiments](docs/experiments/experiments.md) has the current state. The figures of its last appendix are drawn from invented values, to show the planned figures; each is marked in red.

## Author

Hugo Charels, Machine Learning Group, Université libre de Bruxelles.
