"""One training run: one learner, one method, one seed, with plain evaluations along the way.

    run(Run(learner="vdn", train=[...], evaluation=[...], steps=50_000, method=dict(term="T* shaping")), folder)

The loop is the one of `marl` (its `simple_run`), written out so that the agent stays in hand for the evaluations:
the same order of creation and seeding, one update per step and one per episode, the last step of the run marked
as cut. The evaluations are greedy for every learner.

Files written in the folder of the run:
    train.csv            one row per training episode: step, episode, score, length, joint, exit_rate, death, exit_<i>
    eval.csv             one row per evaluation, every `eval_every` steps and at the end: the means on the evaluation
                         layouts, then `fit_*`, the same on the training layouts
    eval-final.csv       the last evaluation, one row per layout
    checkpoints/         the networks at the last five evaluations
"""

import csv
import time
from dataclasses import dataclass, field
from pathlib import Path

import marl
import numpy as np
import torch
from marlenv import Episode, Transition

from . import evaluation, learners, pool
from .episodes import clock
from .layouts import TIME_LIMIT

MEANS = ("joint", "exit_rate", "death", "score", "length", "n_episodes")


@dataclass
class Run:
    learner: str
    train: list[str]  # the training layouts
    evaluation: list[str]  # the layouts of the evaluations, never trained on
    steps: int
    seed: int = 0
    params: dict = field(default_factory=dict)  # settings of the learner, over its defaults (learners.py)
    method: dict = field(default_factory=dict)  # the keyword arguments of `episodes.training`; empty: the plain learner
    eval_every: int = 50_000
    time_limit: int = TIME_LIMIT
    device: str = "cpu"
    threads: int = 1


class _Log:
    def __init__(self, path: Path, columns):
        self.file = open(path, "w", newline="")
        self.writer = csv.DictWriter(self.file, columns, extrasaction="ignore")
        self.writer.writeheader()

    def write(self, row: dict):
        self.writer.writerow(row)
        self.file.flush()


def run(r: Run, out: Path, *, quiet: bool = True) -> dict:
    """Train, evaluate, save. Returns the last evaluation."""
    started = time.monotonic()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(r.threads)
    clock.steps = 0
    marl.seed(r.seed)
    env = pool.make(r.train, r.time_limit, **r.method)
    device = torch.device(r.device)
    trainer = learners.make(r.learner, env, r.params, r.steps).to(device)
    agent = trainer.make_agent().to(device)
    marl.seed(r.seed, env)
    trainer.randomize()

    agents = tuple(f"exit_{i}" for i in range(env.n_agents))
    evals = _Log(out / "eval.csv", ("time_step", *MEANS, *(f"fit_{k}" for k in MEANS), "wall_s", *agents, *(f"fit_{k}" for k in agents)))
    train_log = _Log(out / "train.csv", ("time_step", "episode", "score", "length", "joint", "exit_rate", "death", *agents))
    kept = set(evaluation.schedule(r.steps, r.eval_every)[-evaluation.SAVED :])

    def evaluate(time_step: int) -> dict:
        result = evaluation.evaluate(agent, r.evaluation, r.time_limit)
        fit = evaluation.evaluate(agent, r.train, r.time_limit)
        if time_step in kept:
            evaluation.save(agent, out, time_step)
        evals.write({"time_step": time_step} | result | {f"fit_{k}": v for k, v in fit.items()} | {"wall_s": round(time.monotonic() - started, 3)})
        if not quiet:
            print(f"step {time_step:>9}: joint success {result['joint']:.3f} on {result['n_episodes']} layouts, {fit['joint']:.3f} on the {fit['n_episodes']} training layouts", flush=True)
        return result

    try:
        time_step, episode_num = 0, 0
        while time_step < r.steps:
            obs, state = env.reset()
            agent.new_episode()
            episode = Episode.new(obs, state, metrics={"episode_num": episode_num})
            score, info = 0.0, {}
            while not episode.is_finished:
                if time_step % r.eval_every == 0 and time_step > 0:
                    evaluate(time_step)
                action = agent.choose_action(obs)
                step = env.step(action.action)
                agent.prepare_next_observation(step.obs)
                if time_step + 1 >= r.steps:
                    step.truncated = True
                transition = Transition.from_step(obs, state, action.action, step, **action.details)
                trainer.update_step(transition, time_step)
                episode.add(transition)
                score += float(np.sum(step.reward))
                obs, state, info = step.obs, step.state, step.info
                time_step += 1
            alive = [v for k, v in info.items() if k.startswith("is-alive-")]
            out_agents = {f"exit_{k.rsplit('-', 1)[1]}": int(v) for k, v in info.items() if k.startswith("has-arrived-")}
            train_log.write(dict(time_step=time_step, episode=episode_num, score=score, length=len(episode), joint=info.get("joint_exit"), exit_rate=info.get("exit_rate"), death=int(not all(alive))) | out_agents)
            trainer.update_episode(episode, episode_num, time_step)
            episode_num += 1
        final = evaluate(time_step)
    finally:
        evals.file.close()
        train_log.file.close()
    with open(out / "eval-final.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(final["episodes"][0]))
        w.writeheader()
        w.writerows(final["episodes"])
    return final
