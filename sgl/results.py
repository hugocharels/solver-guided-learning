"""From the folders of the runs (runs/) to the tables of results/.

    uv run python -m sgl.results collect rq1                 # results/rq1/curves.csv: every evaluation of every finished run
    uv run python -m sgl.results final rq1 --on validation   # results/rq1/final-validation.csv and per-layout-validation.csv
    uv run python -m sgl.results final rq1 --on test --open-test
    uv run python -m sgl.results tests rq1                   # results/rq1/tests.csv: the paired tests of RQ1

`collect` works for every experiment. `final` and `tests` are for the runs trained on pools of generated layouts,
`rq1` and `tuning`: `final` plays the five saved networks of each finished run on the layouts of a split, one greedy
episode per layout, and gives their mean. The test layouts are read only with `--open-test`: they are for the final
numbers.
"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import evaluation, experiments, layouts, learners, pool, solver, statistics
from .experiments import JOINT_ONLY

RESULTS = Path(__file__).resolve().parents[1] / "results"
LAST = evaluation.SAVED  # the score of a run is the mean of its last five evaluations
ON_POOLS = ("rq1", "tuning")  # the experiments trained on pools of generated layouts

def _who(name: str, seed: int) -> dict:
    """The columns that identify a run, from its name: [layout,] learner, method, reward, seed."""
    *where, learner, label = name.split("/")
    only = label.endswith(JOINT_ONLY)
    who = dict(learner=learner.upper(), method=label.removesuffix(JOINT_ONLY), reward="joint exit only" if only else "environment reward", seed=seed)
    return ({"layout": where[0].replace("-", " ")} if where else {}) | who


def _finished(experiment: str):
    """(name, seed, run, folder) of every finished run of an experiment."""
    for seed in experiments.SEEDS[experiment]:
        for name, r in experiments.runs(experiment, seed).items():
            path = experiments.folder(experiment, name, seed)
            if experiments.is_finished(path):
                yield name, seed, r, path


def _write(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows in {path.relative_to(RESULTS.parent)}")


def collect(experiment: str) -> list[dict]:
    """One row per finished run and evaluation: who, step, joint, exit_rate, death, and fit_joint (the same policy on
    its training layouts)."""
    rows = []
    for name, seed, _, path in _finished(experiment):
        with open(path / "eval.csv", newline="") as f:
            rows += [_who(name, seed) | dict(step=int(e["time_step"]), joint=e["joint"], exit_rate=e["exit_rate"], death=e["death"], fit_joint=e["fit_joint"]) for e in csv.DictReader(f)]
    if rows:
        _write(RESULTS / experiment / "curves.csv", rows)
    else:  # no finished run: no table, rather than an old one
        (RESULTS / experiment / "curves.csv").unlink(missing_ok=True)
    return rows


def final(experiment: str, on: str = "validation", open_test: bool = False) -> tuple[list[dict], list[dict]]:
    """The saved networks of every finished run on the layouts of the split `on`: one row per run (final-<on>.csv) and
    one per run and layout (per-layout-<on>.csv), each the mean over the five saved networks."""
    if experiment not in ON_POOLS:
        raise ValueError(f"final is for the runs trained on pools of generated layouts: {', '.join(ON_POOLS)}")
    texts = layouts.split(on, open_test=open_test)
    first = layouts.SPLITS[on][0]
    t_star = [solver.t_star_of(text) for text in texts]
    starts = [int(table[solver.start(text)]) for text, table in zip(texts, t_star)]
    runs, per_layout = [], []
    for name, seed, r, path in _finished(experiment):
        agent = learners.make(r.learner, pool.make(r.train[:1], r.time_limit), r.params, r.steps).make_agent()
        played = []
        for file in sorted((path / "checkpoints").glob("step-*.pt"), key=lambda p: int(p.stem.split("-")[1]))[-LAST:]:
            evaluation.load(agent, file)
            played.append(evaluation.evaluate(agent, texts, r.time_limit)["episodes"])
        mean = lambda i, key: float(np.mean([episodes[i][key] for episodes in played]))  # noqa: E731
        who = {"set": on} | _who(name, seed)
        per_layout += [who | dict(layout=first + i, joint=mean(i, "joint"), exit_rate=mean(i, "exit_rate"), t_star=starts[i]) for i in range(len(texts))]
        runs.append(who | dict(joint=float(np.mean([e["joint"] for episodes in played for e in episodes])), exit_rate=float(np.mean([e["exit_rate"] for episodes in played for e in episodes])), networks=len(played), layouts=len(texts)))
    if runs:
        _write(RESULTS / experiment / f"final-{on}.csv", runs)
        _write(RESULTS / experiment / f"per-layout-{on}.csv", per_layout)
    return runs, per_layout


def rq1_tests(experiment: str = "rq1") -> list[dict]:
    """The tests of RQ1, the learners together, paired by learner and seed. Family "interventions": each method against
    the plain learner on its reward. Family "rewards": the plain learner and each reward term on joint exit only against
    the same on the environment reward. The score of a run is joint success of its last five networks: on the test
    layouts when final-test.csv exists (`final --on test`), else on the validation layouts, from curves.csv."""
    if experiment != "rq1":
        raise ValueError("the paired tests are those of RQ1")
    folder = RESULTS / experiment
    read = lambda name: list(csv.DictReader(open(folder / name, newline="", encoding="utf-8"))) if (folder / name).exists() else []  # noqa: E731
    score = defaultdict(dict)  # (method, reward) -> (learner, seed) -> score
    on_test = read("final-test.csv")
    for r in on_test:
        score[r["method"], r["reward"]][r["learner"], int(r["seed"])] = float(r["joint"])
    evaluations = defaultdict(list)
    for r in [] if on_test else read("curves.csv"):
        evaluations[r["method"], r["reward"], r["learner"], int(r["seed"])].append((int(r["step"]), float(r["joint"])))
    for (method, reward, learner, seed), points in evaluations.items():
        score[method, reward][learner, seed] = float(np.mean([j for _, j in sorted(points)[-LAST:]]))
    seeds = len(experiments.SEEDS[experiment])
    ran = defaultdict(list)  # (method, reward) -> the learners that run it
    for name in experiments.runs(experiment, experiments.SEEDS[experiment][0]):
        who = _who(name, 0)
        ran[who["method"], who["reward"]].append(who["learner"])
    env, only = "environment reward", "joint exit only"
    families = {
        "interventions": {k: ("plain", k[1]) for k in ran if k[0] != "plain"},
        "rewards": {(method, only): (method, env) for method, reward in ran if reward == only},
    }
    out = []
    for family, cases in families.items():
        rows = statistics.paired_family({k: (score[k], score[base]) for k, base in cases.items()}, {k: len(ran[k]) * seeds for k in cases})
        for k, r in rows.items():
            out.append(dict(family=family, method=k[0], reward=k[1], baseline=f"{cases[k][0]}, {cases[k][1]}", learners=" ".join(ran[k]), score="test" if on_test else "validation") | {c: (f"{v:.6g}" if isinstance(v, float) else v) for c, v in r.items()})
    columns = list(dict.fromkeys(c for r in out for c in r))
    _write(folder / "tests.csv", [{c: r.get(c, "") for c in columns} for r in out])
    return out


def main(argv=None):
    import argparse

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("command", choices=["collect", "final", "tests"])
    p.add_argument("experiment", choices=list(experiments.SEEDS))
    p.add_argument("--on", choices=list(layouts.SPLITS), default="validation")
    p.add_argument("--open-test", action="store_true")
    a = p.parse_args(argv)
    if a.command == "collect":
        collect(a.experiment)
    elif a.command == "final":
        final(a.experiment, a.on, a.open_test)
    else:
        rq1_tests(a.experiment)


if __name__ == "__main__":
    main()
