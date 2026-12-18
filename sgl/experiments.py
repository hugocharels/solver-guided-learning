"""The experiments of the article: which runs each one is made of, and the command that runs them.

    uv run python -m sgl.experiments list rq1                 # the runs of one seed of an experiment
    uv run python -m sgl.experiments run rq1 --seed 0 --jobs 20 --gpus 4,5,6,7
    uv run python -m sgl.experiments run rq2-short-runs --seed 0 --only "reference/vdn/*" --jobs 4

A run is written in runs/<experiment>/<name>/seed-<seed>/ and is skipped when it is already finished there.

    tuning           20 settings of the plain learner per learner on the first seed, the three best on two more seeds
    rq1              every method on pools of 500 generated layouts, evaluated on 500 others (DQN, VDN, QMIX, tuned settings)
    rq2-short-runs   every method on one hand-written layout, in a short run (five learners, hand-set settings)
    dead-end-study   the plain learner without and with dead-end termination, on layouts made for it
    level-6          the methods on level 6 of LLE (DQN, VDN, QMIX, the settings of Yannick Molinghen's thesis)
"""

import fnmatch
import math
import random
from pathlib import Path

from . import layouts, learners
from .learners import POLICY_GRADIENT, VALUE_BASED
from .training import Run, run
SEEDS = {"tuning": range(100, 103), "rq1": range(10), "rq2-short-runs": range(20), "dead-end-study": range(10), "level-6": range(5)}
RUNS = Path(__file__).resolve().parents[1] / "runs"

# ---- the methods

REWARD_TERMS = ("T* shaping", "crossings potential", "cooperation bonus", "step penalty", "PBRS")
JOINT_ONLY = ", joint exit only"


def method(name: str, learner: str, steps: int, discount: float = 1.0, strengths: dict | None = None) -> tuple[dict, dict]:
    """(method, data) of a run: the arguments of `episodes.training` and the data intervention. `name` is a method of
    the article, with ", joint exit only" after it for that reward. `discount`: of the two potentials of the solver.
    `strengths`: term -> strength, where it is not the usual one."""
    if name.endswith(JOINT_ONLY):
        m, data = method(name.removesuffix(JOINT_ONLY), learner, steps, discount, strengths)
        return m | {"joint_exit_only": True}, data
    if name in REWARD_TERMS:
        m = {"term": name} | ({"discount": discount} if name in ("T* shaping", "crossings potential") and discount != 1 else {})
        return m | ({"strength": strengths[name]} if strengths and name in strengths else {}), {}
    if name == "data":  # the data intervention of the learner
        name = "demonstration replay" if learner in VALUE_BASED else "imitation loss"
    return {
        "plain": ({}, {}),
        "plain, dead-end termination": ({"dead_end_termination": True}, {}),
        "jump-start": ({"start": "jump"}, {}),
        "reverse curriculum": ({"start": "reverse", "curriculum": steps // 2}, {}),  # the curriculum lasts half of the run
        "demonstration replay": ({}, {"kind": "demonstration replay", "every": 4}),
        "imitation loss": ({}, {"kind": "imitation loss", "every": 4, "weight": 1.0}),
        "imitation only": ({}, {"kind": "imitation only"}),
        "DQfD": ({}, {"kind": "DQfD", "share": 0.25, "weight": 1.0, "margin": 0.8}),
    }[name]


BOTH_REWARDS = lambda names: tuple(n + suffix for n in names for suffix in ("", JOINT_ONLY))  # noqa: E731

# ---- the settings of the learners

HAND_SET = {learner: ({"epsilon_fraction": 0.1} if learner in VALUE_BASED else {}) for learner in learners.LEARNERS}  # random actions at their floor after a tenth of the run
THESIS = dict(mlp_sizes=[256, 128], independent=False, gamma=0.95, grad_norm_clipping=10, epsilon_steps=200_000)  # level 6, value-based
SEARCH = {  # the random search of the tuning. A pair: log-uniform between the two; a list: one of them
    "value": dict(lr=(1e-5, 1e-3), target_tau=(1e-3, 1e-1), batch_size=[32, 64, 128], memory_size=[50_000, 200_000], epsilon_fraction=[0.025, 0.075, 0.25], gamma=[0.95, 0.99]),
    "qmix": dict(mixer_embed=[32, 64, 128]),
    "ppo": dict(lr_actor=(1e-5, 1e-3), lr_critic=(1e-5, 3e-3), entropy_coef=(1e-4, 1e-1), clip=[0.1, 0.2, 0.3], gae_lambda=[0.9, 0.95, 0.99], rollout=[128, 512, 2048], epochs=[4, 10, 20], minibatches=[1, 4, 16]),
}
SETTINGS = 20  # per learner, on the first seed of the tuning
# The three best settings of each learner on the first seed (results/tuning/ranking.csv): the only ones run on the next two seeds
BEST_THREE = {"dqn": (7, 12, 1), "vdn": (9, 16, 8), "qmix": (16, 12, 8), "ippo": (15, 3, 0), "mappo": (13, 8, 4)}
KEPT = {"dqn": 12, "vdn": 16, "qmix": 8}  # the setting kept for each learner: the best mean of its three seeds among the three best


def setting(learner: str, i: int) -> dict:
    """Setting `i` of `learner` in the tuning: the settings that differ from the defaults of `learners.py`.
    Setting 0 is the hand-set one for long runs; the others are drawn, the same on every machine."""
    if i == 0:
        return {"epsilon_fraction": 0.025} if learner in VALUE_BASED else {}
    space = SEARCH["ppo"] if learner in POLICY_GRADIENT else SEARCH["value"] | SEARCH.get(learner, {})
    rng = random.Random(f"tune-{learner}-{i}")
    p = {k: float(f"{math.exp(rng.uniform(math.log(r[0]), math.log(r[1]))):.3g}") if isinstance(r, tuple) else r[rng.randrange(len(r))] for k, r in space.items()}
    if learner in POLICY_GRADIENT:
        p["minibatch_size"] = p["rollout"] // p.pop("minibatches")
    return p


def tuned(learner: str) -> dict:
    return setting(learner, KEPT[learner])


# ---- the experiments

def runs(experiment: str, seed: int) -> dict[str, Run]:
    """Name -> run, for one seed of an experiment."""
    out = {}
    if experiment == "tuning":  # the plain learner on the environment reward, on the task of RQ1; the same layouts for every seed
        task = dict(train=layouts.split("train", size=500), evaluation=layouts.split("validation"), steps=2_000_000, eval_every=50_000, seed=seed)
        for learner in learners.LEARNERS:
            for i in range(SETTINGS) if seed == SEEDS["tuning"][0] else BEST_THREE[learner]:
                out[f"{learner}/setting {i}"] = Run(learner=learner, params=setting(learner, i), **task)
    elif experiment == "rq1":  # seed k trains on its own 500 layouts, the same for every method
        task = dict(train=layouts.split("train", first=500 * seed, size=500), evaluation=layouts.split("validation"), steps=2_000_000, eval_every=50_000, seed=seed)
        names = ("plain", "plain" + JOINT_ONLY, "plain, dead-end termination", *BOTH_REWARDS(REWARD_TERMS), "jump-start", "reverse curriculum", "demonstration replay", "imitation only")
        for learner in KEPT:
            for name in (*names, *(("DQfD",) if learner in ("vdn", "qmix") else ())):
                m, data = method(name, learner, task["steps"])
                out[f"{learner}/{name}"] = Run(learner=learner, params=tuned(learner), method=m, data=data, **task)
    elif experiment in ("rq2-short-runs", "dead-end-study"):  # one layout per run, hand-set settings
        short = experiment == "rq2-short-runs"
        names = BOTH_REWARDS(("plain", "plain, dead-end termination", *REWARD_TERMS, "jump-start", "reverse curriculum", "data")) if short else ("plain", "plain, dead-end termination")
        steps = 50_000 if short else 100_000
        for layout in layouts.HAND_WRITTEN if short else layouts.DEAD_END_STUDY:
            text = layouts.hand_written(layout) if short else layouts.dead_end_study(layout)
            for learner in learners.LEARNERS:
                for name in names:
                    # in these runs the two potentials have the learner's discount (0.99): they were made before discount 1 became the rule
                    m, data = method(name, learner, steps, discount=learners.resolve(learner, HAND_SET[learner])["gamma"])
                    label = name.replace("data", data["kind"]) if data else name
                    out[f"{layout}/{learner}/{label}"] = Run(learner=learner, params=HAND_SET[learner], method=m, data=data, train=[text], evaluation=[text], steps=steps, eval_every=1_000, seed=seed)
    elif experiment == "level-6":  # the step penalty is divided so that an episode in which nothing is done costs what it costs on a 5x5 layout
        text = layouts.level_6()
        names = ("plain", "T* shaping", "T* shaping" + JOINT_ONLY, "crossings potential", "cooperation bonus", "step penalty", "PBRS", "jump-start", "reverse curriculum")
        for learner in VALUE_BASED:
            for name in names:
                m, data = method(name, learner, 1_000_000, strengths={"step penalty": 0.0008})
                out[f"{learner}/{name}"] = Run(learner=learner, params=THESIS, method=m, data=data, train=[text], evaluation=[text], steps=1_000_000, eval_every=10_000, time_limit=layouts.LEVEL_6_TIME_LIMIT, seed=seed)
    else:
        raise ValueError(f"unknown experiment {experiment!r}: one of {', '.join(SEEDS)}")
    return out


# ---- the command

def folder(experiment: str, name: str, seed: int) -> Path:
    return RUNS / experiment / name.replace(", ", "-").replace(" ", "-").replace("*", "star") / f"seed-{seed}"


def is_finished(path: Path) -> bool:
    return (path / "eval-final.csv").exists()


def _job(args):
    r, path = args
    try:
        run(r, path)
        return path, None
    except Exception as error:  # one failed run does not stop the others
        return path, repr(error)


def main(argv=None):
    import argparse
    import dataclasses
    import multiprocessing

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("command", choices=["list", "run"])
    p.add_argument("experiment", choices=list(SEEDS))
    p.add_argument("--seed", type=int, default=None, help="default: the first seed of the experiment")
    p.add_argument("--only", default="*", help="a pattern on the names of the runs, for example 'vdn/*'")
    p.add_argument("--jobs", type=int, default=1, help="runs at the same time")
    p.add_argument("--gpus", default="", help="for example 4,5,6,7: the runs are spread over them; empty: the CPU")
    a = p.parse_args(argv)
    seed = SEEDS[a.experiment][0] if a.seed is None else a.seed
    chosen = {name: r for name, r in runs(a.experiment, seed).items() if fnmatch.fnmatch(name, a.only)}
    todo = {name: r for name, r in chosen.items() if not is_finished(folder(a.experiment, name, seed))}
    print(f"{a.experiment}, seed {seed}: {len(chosen)} runs, {len(chosen) - len(todo)} finished, {len(todo)} to do")
    if a.command == "list":
        for name in chosen:
            print(("  done  " if name not in todo else "        ") + name)
        return
    gpus = [g for g in a.gpus.split(",") if g]
    jobs = [(dataclasses.replace(r, device=f"cuda:{gpus[i % len(gpus)]}" if gpus else "cpu"), folder(a.experiment, name, seed)) for i, (name, r) in enumerate(todo.items())]
    report = lambda path, error: print(("FAILED " if error else "done   ") + str(path.relative_to(RUNS)) + (f": {error}" if error else ""), flush=True)  # noqa: E731
    if a.jobs == 1:  # in this process
        for job in jobs:
            report(*_job(job))
        return
    with multiprocessing.get_context("spawn").Pool(a.jobs) as workers:
        for path, error in workers.imap_unordered(_job, jobs):
            report(path, error)


if __name__ == "__main__":
    main()
