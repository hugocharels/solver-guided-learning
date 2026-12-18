"""The four data interventions: what a learner gets from the solver's own episodes on the training layouts.

The solver plays the training layouts from their true start states, one after another, with the training reward.
This stream is endless and does not count as training steps.

    add_replay           demonstration replay (DQN, VDN, QMIX): one transition of the stream enters the replay memory
                         every `every` steps; the loss is the learner's own
    add_imitation_loss   imitation loss (IPPO, MAPPO): the PPO loss plus `weight` times a cross-entropy of the actor on
                         the solver's action, on states of the stream
    add_dqfd             DQfD (value-based): the solver's transitions kept apart as a fixed share of every batch, with a
                         margin loss, and a pre-training on them alone
    Imitation            imitation only (every learner): gradient steps on the solver's action and nothing else
"""

from collections import deque
from collections.abc import Iterator

import numpy as np
import torch
from marl.models.batch import TransitionBatch
from marlenv import Transition
from marlenv.catalog import EnvPool

from . import pool, solver
from .layouts import TIME_LIMIT

IMITATION_BATCH = 64  # states per batch of the imitation loss on IPPO and MAPPO
IMITATION_MEMORY = 50_000  # the latest states of the stream kept for the imitation loss
MARGIN = 0.8  # DQfD: the published margin


# ---- the stream

def _environment(layouts: list[str], time_limit: int, method: dict):
    """The training environment of the stream, with the true start states, and the pool of layouts inside it."""
    env = pool.make(layouts, time_limit, **{k: v for k, v in method.items() if k not in ("start", "curriculum")})
    layouts_pool = env
    while not isinstance(layouts_pool, EnvPool):
        layouts_pool = layouts_pool.wrapped
    return env, layouts_pool


def _episode(env, layouts_pool) -> Iterator[Transition]:
    """One episode of the solver on the next layout."""
    obs, state = env.reset()
    world = layouts_pool.current.world
    table = solver.t_star_of(world.world_string)
    while (action := solver.solver_action(world, table)) is not None:
        step = env.step(action)
        yield Transition.from_step(obs, state, step)
        obs, state = step.obs, step.state
        if step.done or step.truncated:
            break


def stream(layouts: list[str], time_limit: int = TIME_LIMIT, **method) -> Iterator[Transition]:
    """The endless stream: the transitions of the solver playing the layouts in turn, with the training reward of `method`."""
    env, layouts_pool = _environment(layouts, time_limit, method)
    while True:
        yield from _episode(env, layouts_pool)


def one_pass(layouts: list[str], time_limit: int = TIME_LIMIT, **method) -> list[Transition]:
    """One episode of the solver per layout, in order: every transition the stream ever plays."""
    env, layouts_pool = _environment(layouts, time_limit, method)
    layouts_pool._current_index = len(layouts_pool.envs) - 1  # a reset moves to the next layout: start at the first
    return [t for _ in layouts for t in _episode(env, layouts_pool)]


def _state(transition: Transition) -> tuple:
    """What the imitation of a transition needs: observation, extras, available actions, the solver's action."""
    return transition.obs.data, transition.obs.extras, transition.obs.available_actions, np.asarray(transition.action, dtype=np.int64)


# ---- demonstration replay

def add_replay(trainer, make_stream, every: int):
    """`trainer` (value-based) with one transition of the stream put in its replay memory every `every` steps."""

    class WithReplay(type(trainer)):
        def update_step(self, transition, time_step):
            if time_step % every == 0:
                if not hasattr(self, "_stream"):
                    self._stream = make_stream()
                self.memory.add_transition(next(self._stream))
            return super().update_step(transition, time_step)

    trainer.__class__ = WithReplay
    return trainer


# ---- the imitation loss

def actor_loss(actor, obs, extras, available, actions) -> torch.Tensor:
    """- sum over agents of log pi_i(the solver's action_i | o_i), mean over the batch."""
    return -actor.policy(obs, extras, available_actions=available).log_prob(actions).sum(-1).mean()


class _WithImitation:
    """The PPO optimiser, with the weighted imitation loss on a new batch added to the gradient after each zero_grad.
    marl's PPO does, for each minibatch: zero_grad, backward of the PPO loss, the gradient clipping, step. So the step
    uses the gradient of (PPO loss + weight x imitation loss), clipped together."""

    def __init__(self, optimiser, trainer):
        self.optimiser, self.trainer = optimiser, trainer

    def zero_grad(self, *args, **kwargs):
        self.optimiser.zero_grad(*args, **kwargs)
        self.trainer._imitation_backward()

    def __getattr__(self, name):
        return getattr(self.optimiser, name)


def add_imitation_loss(trainer, make_stream, every: int, weight: float = 1.0):
    """`trainer` (IPPO or MAPPO) with `weight` times the imitation loss added to the loss of every PPO minibatch, on
    IMITATION_BATCH states drawn with replacement from the last IMITATION_MEMORY states of the stream. One state of the
    stream is added every `every` steps. Only the actor gets this gradient."""

    class WithImitationLoss(type(trainer)):
        def update_step(self, transition, time_step):
            if time_step % every == 0:
                if not hasattr(self, "_stream"):
                    self._stream = make_stream()
                    self._states = deque(maxlen=IMITATION_MEMORY)
                self._states.append(_state(next(self._stream)))
            return super().update_step(transition, time_step)

        def _imitation_backward(self):
            if not getattr(self, "_states", None):
                return
            states = [self._states[i] for i in np.random.randint(len(self._states), size=IMITATION_BATCH)]
            device = next(self.actor.parameters()).device
            (weight * actor_loss(self.actor, *(torch.from_numpy(np.stack(x)).to(device) for x in zip(*states)))).backward()

        def train(self, step_num):
            optimiser, self._optimizer = self._optimizer, _WithImitation(self._optimizer, self)
            try:
                return super().train(step_num)
            finally:
                self._optimizer = optimiser

    trainer.__class__ = WithImitationLoss
    return trainer


# ---- imitation only

class Imitation:
    """Gradient steps of a trainer on the solver's action in the states of `transitions`, and on nothing else: no
    reward, no step in the environment. Value-based learners: a softmax cross-entropy over each agent's Q-values (all
    the actions, the unavailable ones included, as in the earlier code), batches of the learner's `batch_size`. IPPO and MAPPO: the actor's cross-entropy, batches of IMITATION_BATCH.
    Each gradient step is the learner's own: its optimiser, its gradient clipping."""

    def __init__(self, trainer, transitions: list[Transition]):
        self.trainer = trainer
        self.value_based = hasattr(trainer, "qnetwork")
        network = trainer.qnetwork if self.value_based else trainer.actor
        device = next(network.parameters()).device
        self.obs, self.extras, self.available, self.actions = (torch.from_numpy(np.stack(x)).to(device) for x in zip(*map(_state, transitions)))
        self.batch = trainer.batch_size if self.value_based else IMITATION_BATCH
        self.steps = 0  # gradient steps made

    def step(self):
        i = torch.from_numpy(np.random.randint(len(self.actions), size=self.batch)).to(self.actions.device)
        t = self.trainer
        if self.value_based:
            log_softmax = torch.log_softmax(t.qnetwork.batch_qvalues(self.obs[i], self.extras[i]), dim=-1)
            loss = -log_softmax.gather(-1, self.actions[i].unsqueeze(-1)).squeeze(-1).sum(-1).mean()
            optimiser, parameters = t.optimiser, t.target_updater.parameters
        else:
            loss = actor_loss(t.actor, self.obs[i], self.extras[i], self.available[i], self.actions[i])
            optimiser, parameters = t._optimizer, t._parameters
        optimiser.zero_grad()
        loss.backward()
        if t.grad_norm_clipping is not None:
            torch.nn.utils.clip_grad_norm_(parameters, t.grad_norm_clipping)
        optimiser.step()
        self.steps += 1

    def run(self, until: int):
        """Gradient steps until `until` have been made in all."""
        while self.steps < until:
            self.step()


# ---- DQfD

def margin_loss(qvalues: torch.Tensor, actions: torch.Tensor, available: torch.Tensor, margin: float = MARGIN) -> torch.Tensor:
    """Sum over agents of max_a (Q_i(a) + margin if a is not the solver's action) - Q_i(the solver's action), mean over
    the batch. The max is over the available actions."""
    actions = actions.long()
    expert = qvalues.gather(-1, actions.unsqueeze(-1)).squeeze(-1)
    with_margin = qvalues + torch.full_like(qvalues, margin).scatter(-1, actions.unsqueeze(-1), 0.0)
    return (with_margin.masked_fill(~available.bool(), -torch.inf).max(dim=-1).values - expert).sum(-1).mean()


def add_dqfd(trainer, transitions: list[Transition], share: float = 0.25, weight: float = 1.0, margin: float = MARGIN):
    """`trainer` (value-based) as DQfD, after Hester et al. (2018): `transitions` kept for the whole run in a buffer of
    their own; `share` of every batch drawn from it (with replacement), the rest from the learner's replay memory; the
    learner's loss on the whole batch plus `weight` times the margin loss on the solver's rows; and `pretrain(n)`, n
    gradient steps on the solver's transitions alone. Not used from the paper: the n-step loss, the L2 term and the
    prioritized replay."""
    assert hasattr(trainer, "qnetwork") and transitions and 0 < share < 1 and weight > 0

    class WithDQfD(type(trainer)):
        def _update(self, time_step: int) -> dict[str, float]:
            n_solver = min(self.batch_size - 1, max(1, round(share * self.batch_size)))
            n_own = self.batch_size - n_solver
            if not self.memory.can_sample(n_own):
                return {}
            own = [self.memory[i] for i in np.random.choice(len(self.memory), n_own, replace=False)]
            logs = self._dqfd_step(time_step, self._solver_rows(n_solver) + own, n_solver)
            logs |= self.policy.update(time_step)
            return logs | self.target_updater.update(time_step)

        def pretrain(self, steps: int):
            for _ in range(steps):
                self._dqfd_step(0, self._solver_rows(self.batch_size), self.batch_size)
                self.target_updater.update(0)

        def _solver_rows(self, n: int) -> list:
            return [self.dqfd_buffer[i] for i in np.random.randint(len(self.dqfd_buffer), size=n)]

        def _dqfd_step(self, time_step: int, rows: list, n_solver: int) -> dict[str, float]:
            """One gradient step: the learner's loss on all rows (the solver's first) + weight x the margin loss on the solver's."""
            batch, logs = self._prepare_batch(TransitionBatch(rows).to(self.device))
            all_qvalues, qvalues = self._compute_qvalues(batch)
            with torch.no_grad():
                qtargets = self._compute_qtargets(batch)
            td_loss, td_error = self._compute_td_loss(qvalues, qtargets, batch)
            loss = td_loss + weight * margin_loss(all_qvalues[:n_solver], batch.actions[:n_solver], batch.available_actions[:n_solver], margin)
            self.optimiser.zero_grad()
            loss.backward()
            if self.grad_norm_clipping is not None:
                torch.nn.utils.clip_grad_norm_(self.target_updater.parameters, self.grad_norm_clipping)
            self.optimiser.step()
            return logs | self.memory.update(time_step, td_error=td_error[n_solver:])

    trainer.__class__ = WithDQfD
    trainer.dqfd_buffer = tuple(transitions)
    return trainer
