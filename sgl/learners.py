"""The five learners, built from the library `marl` with the settings of a run.

Value-based (one Q-network per agent):
    dqn    nothing links the agents
    vdn    the agents' Q-values are summed into a team value
    qmix   a monotonic mixing network on the state
Policy gradient (marl's PPO):
    ippo   one actor and one critic per agent
    mappo  the same, with the critics' values summed (a VDN mixer), as in the certification article

`resolve` gives the full settings of a learner, the defaults included. `make` builds the trainer.
Not here yet: MAPPO with a critic on the global state, which the thesis's settings of level 6 use.
"""

from typing import Any

import marl
from marl.algos import DQN, PPO, VDN, QMix, SoftUpdate
from marl.models import TransitionMemory
from marl.nn import mixers, model_bank
from marl.utils import Schedule

VALUE_BASED = ("dqn", "vdn", "qmix")
POLICY_GRADIENT = ("ippo", "mappo")
LEARNERS = VALUE_BASED + POLICY_GRADIENT

VALUE_DEFAULTS = dict(
    mlp_sizes=[64, 64, 64], independent=True, duelling=True, noisy=False, double_q=True, optimiser="adam",
    lr=5e-4, gamma=0.99, batch_size=64, memory_size=50_000, train_every=5, target_tau=0.01, grad_norm_clipping=None,
    epsilon_start=1.0, epsilon_end=0.05, epsilon_fraction=0.5, epsilon_steps=None,
)  # fmt: skip
QMIX_DEFAULTS = dict(mixer_embed=64, hypernet_embed=64)
PPO_DEFAULTS = dict(
    mlp_sizes=[256, 128], independent=True, gamma=0.99, rollout=64, epochs=20, minibatch_size=32, lr_actor=5e-4, lr_critic=1e-3,
    clip=0.2, value_coef=0.5, entropy_coef=0.01, gae_lambda=0.95, grad_norm_clipping=None, value_loss="huber", normalize_advantages=True,
)  # fmt: skip


def resolve(learner: str, params: dict[str, Any]) -> dict[str, Any]:
    """The full settings of `learner`: `params` over the defaults. An unknown key is an error.
    Random actions (value-based): their probability falls from `epsilon_start` to `epsilon_end` over `epsilon_fraction`
    of the run, or over `epsilon_steps` steps when that is given."""
    if learner not in LEARNERS:
        raise ValueError(f"unknown learner {learner!r}: one of {', '.join(LEARNERS)}")
    defaults = PPO_DEFAULTS if learner in POLICY_GRADIENT else VALUE_DEFAULTS | (QMIX_DEFAULTS if learner == "qmix" else {})
    if unknown := set(params) - set(defaults):
        raise ValueError(f"unknown settings for {learner}: {', '.join(sorted(unknown))}")
    return defaults | params


def gradient_steps(learner: str, params: dict[str, Any], steps: int) -> int:
    """The gradient steps the plain learner makes in a run of `steps` steps: one every `train_every` steps for the
    value-based learners; for IPPO and MAPPO, per rollout, `epochs` passes over its minibatches."""
    p = resolve(learner, params)
    if learner in VALUE_BASED:
        return steps // p["train_every"]
    return steps // p["rollout"] * p["epochs"] * -(-p["rollout"] // p["minibatch_size"])


def make(learner: str, env, params: dict[str, Any], steps: int):
    """The marl trainer of `learner` for the environment `env`, for a run of `steps` steps."""
    p = resolve(learner, params)
    return _ppo(learner, env, p) if learner in POLICY_GRADIENT else _value_based(learner, env, p, steps)


def _value_based(learner: str, env, p: dict, steps: int):
    qnetwork = model_bank.qnetworks.from_env(env, recurrent=False, independent=p["independent"], duelling=p["duelling"], noisy=p["noisy"], mlp_sizes=tuple(p["mlp_sizes"]))
    explore_steps = p["epsilon_steps"] if p["epsilon_steps"] is not None else max(1, round(p["epsilon_fraction"] * steps))
    settings = dict(
        memory=TransitionMemory(p["memory_size"]),
        gamma=p["gamma"],
        lr=p["lr"],
        batch_size=p["batch_size"],
        train_interval=(p["train_every"], "step"),
        target_updater=SoftUpdate(p["target_tau"]),
        optimiser_type=p["optimiser"],
        double_qlearning=p["double_q"],
        grad_norm_clipping=p["grad_norm_clipping"],
        train_policy=marl.policy.EpsilonGreedy.linear(p["epsilon_start"], p["epsilon_end"], explore_steps),
        test_policy=marl.policy.ArgMax(),
    )
    if learner == "dqn":
        return DQN(qnetwork, **settings)
    if learner == "vdn":
        return VDN(qnetwork, **settings)
    return QMix(qnetwork, mixer=mixers.QMix.from_env(env, embed_size=p["mixer_embed"], hypernet_embed_size=p["hypernet_embed"]), **settings)


def _ppo(learner: str, env, p: dict):
    sizes = tuple(p["mlp_sizes"])
    actor, critic = model_bank.actor_critics.from_env(env, False, independent=p["independent"], actor_kwargs=dict(mlp_sizes=sizes), critic_kwargs=dict(mlp_sizes=sizes))
    mixer = mixers.VDN.from_env(env) if learner == "mappo" else None
    return PPO(
        actor, critic, mixer,
        gamma=p["gamma"],
        train_interval=(p["rollout"], "step"),
        lr_actor=p["lr_actor"],
        lr_critic=p["lr_critic"],
        n_epochs=p["epochs"],
        eps_clip=p["clip"],
        c1=Schedule.constant(p["value_coef"]),
        c2=Schedule.constant(p["entropy_coef"]),
        normalize_advantages=p["normalize_advantages"],
        gae_lambda=p["gae_lambda"],
        minibatch_size=p["minibatch_size"],
        grad_norm_clipping=p["grad_norm_clipping"],
        value_loss=p["value_loss"],
    )  # fmt: skip
