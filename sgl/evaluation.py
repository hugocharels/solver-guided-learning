"""The plain evaluation of a policy, and the saved networks of a run.

An evaluation plays one episode per layout with the greedy policy, in the plain environment: LLE's reward, the true
start state, the time limit, no solver and no intervention. Greedy is the most likely action of each agent: the
largest Q-value for the value-based learners, the most probable action of the policy for PPO.
"""

from pathlib import Path

import numpy as np
import torch
from marl.agents import DQNAgent, SimpleAgent

from . import pool
from .episodes import clock
from .layouts import TIME_LIMIT

SAVED = 5  # the networks of the last evaluations of a run are kept: the score of a run is their mean


def greedy_action(agent, obs) -> np.ndarray:
    if isinstance(agent, SimpleAgent):  # PPO
        with torch.no_grad():
            data, extras, available = obs.as_tensors(agent.device, batch_dim=True, actions=True)
            return agent.actor.policy(data, extras, available_actions=available).probs.argmax(-1).squeeze(0).numpy(force=True)
    if isinstance(agent, DQNAgent):
        assert agent.is_testing, "set the agent to testing first"
        return np.asarray(agent.choose_action(obs).action)
    raise TypeError(f"no greedy action for {type(agent).__name__}")


def evaluate(agent, layouts: list[str], time_limit: int = TIME_LIMIT) -> dict:
    """Joint success, exit rate, deaths, score and length over one greedy episode per layout.
    Returns their means, `exit_<i>` (the share of the layouts where agent i is out at the end) and, under "episodes",
    one dict per layout with `layout`, its position in `layouts`."""
    steps_before = clock.steps
    env = pool.make(layouts, time_limit)
    was_training = agent.is_training
    agent.set_testing()
    episodes = []
    try:
        for i in range(len(layouts)):
            agent.new_episode()
            obs, _ = env.reset()
            score, length, done = 0.0, 0, False
            while not done:
                step = env.step(greedy_action(agent, obs))
                agent.prepare_next_observation(step.obs)
                score, length = score + float(np.sum(step.reward)), length + 1
                obs, info, done = step.obs, step.info, step.done or step.truncated
            alive = [v for k, v in info.items() if k.startswith("is-alive-")]
            out = {f"exit_{k.rsplit('-', 1)[1]}": float(v) for k, v in sorted(info.items()) if k.startswith("has-arrived-")}
            # the pool plays the layouts in turn from the second one on
            episodes.append(dict(layout=(i + 1) % len(layouts), joint=float(info["joint_exit"]), exit_rate=float(info["exit_rate"]), death=float(not all(alive)), score=score, length=length) | out)
    finally:
        if was_training:
            agent.set_training()
    assert clock.steps == steps_before, "an evaluation does not advance the training clock"
    means = {k: float(np.mean([e[k] for e in episodes])) for k in episodes[0] if k != "layout"}
    return means | {"n_episodes": len(episodes), "episodes": sorted(episodes, key=lambda e: e["layout"])}


# ---- the saved networks

def schedule(steps: int, every: int) -> list[int]:
    """The steps at which a run of `steps` steps is evaluated: every `every` steps, and the last step."""
    out = list(range(every, steps + 1, every))
    return out if out and out[-1] == steps else [*out, steps]


def _networks(agent) -> dict[str, torch.nn.Module]:
    return {k: v for k, v in vars(agent).items() if isinstance(v, torch.nn.Module)}


def save(agent, folder: Path, step: int) -> Path:
    """The networks of `agent` in `<folder>/checkpoints/step-<step>.pt`. Never overwrites a file."""
    path = Path(folder) / "checkpoints" / f"step-{step}.pt"
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists(), path
    state = {k: {n: t.detach().cpu() for n, t in net.state_dict().items()} for k, net in _networks(agent).items()}
    tmp = path.with_suffix(".tmp")
    torch.save(dict(step=step, networks=state), tmp)
    tmp.replace(path)  # a file is on disk whole or not at all
    return path


def load(agent, path: Path):
    """Load the networks of a saved file into `agent` (same learner and sizes)."""
    data = torch.load(path, map_location="cpu", weights_only=True)
    networks = _networks(agent)
    assert set(data["networks"]) == set(networks), (sorted(data["networks"]), sorted(networks))
    for k, net in networks.items():
        net.load_state_dict(data["networks"][k], strict=True)
