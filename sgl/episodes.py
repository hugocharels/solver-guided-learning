"""The interventions on the start and on the end of a training episode, and the training environment of a layout.

    SolverStart          the solver plays the first h steps of the episode, then the learner takes over
                         jump-start: h drawn at random for each episode
                         reverse curriculum: h large at first (start near the exits), then falling to 0
    DeadEndTermination   the episode ends as soon as joint success is no longer possible, and the environment pays
                         nothing for that step (a reward term keeps its own amount)

`training` puts a layout together with one of the two rewards and the interventions. Nothing here is used at
evaluation, which is `environment.plain`.
"""

import math
import random

from . import environment, rewards, solver
from .environment import Wrapper


class Clock:
    """The steps the learner has taken in training, all layouts together, counted by `SolverStart` (the only reader:
    the reverse curriculum). Without a start from the solver it stays at 0.
    One clock per process: the learners library rebuilds the environments from their settings, so a clock held by
    one environment would split. Reset it before each run."""

    def __init__(self):
        self.steps = 0


clock = Clock()


class SolverStart(Wrapper):
    """The solver plays the first h steps of its plan from the true start state, and the learner acts from the state
    reached. The solver's steps are not seen by the learner, not stored and not paid, and the time limit (put around
    this wrapper) has not started: the learner has the whole episode.

    jump     h is drawn uniformly in 0 .. T*(start) - 1 for each episode: at least one step is left to the learner.
    reverse  h = round((T*(start) - 1) (1 - t / length)), 0 for t >= length, with t the steps of the clock."""

    def __init__(self, env, mode: str, length: int | None = None):
        assert mode in ("jump", "reverse") and (mode == "jump" or length), "a reverse curriculum has a length in training steps"
        super().__init__(env)
        self.mode, self.length = mode, length
        self._table = solver.t_star_of(self.world.world_string)

    def reset(self, *, seed: int | None = None):
        obs, state = super().reset(seed=seed)
        t = self._table[solver.key(self.world.get_state())]
        assert t < math.inf, "the layout cannot be solved: no start from the solver"
        longest = int(t) - 1
        h = random.randint(0, longest) if self.mode == "jump" else round(longest * max(0.0, 1 - clock.steps / self.length))
        for _ in range(h):  # through the wrappers inside this one: a reward term sees these steps, the learner does not
            step = super().step(solver.solver_action(self.world, self._table))
            obs, state = step.obs, step.state
        return obs, state

    def step(self, action):
        step = super().step(action)
        clock.steps += 1
        return step


class _NothingForTheDeadEnd(Wrapper):
    """The environment's reward of the step that enters a dead end is 0: the exit that makes the level impossible is not
    paid. It sits right around the plain environment, so a reward term put on top keeps its own amount on that step
    (T* shaping still charges the dead end)."""

    def __init__(self, env):
        super().__init__(env)
        self._table = solver.t_star_of(self.world.world_string)

    def step(self, action):
        step = super().step(action)
        now = solver.key(self.world.get_state())
        if self._table[now] == math.inf and all(now[2]):  # every agent alive: a dead end, not a death
            step.reward = step.reward * 0
        return step


class DeadEndTermination(Wrapper):
    """The episode ends on the step after which joint success is no longer possible (a dead end or a death)."""

    def __init__(self, env):
        super().__init__(env)
        self._table = solver.t_star_of(self.world.world_string)

    def step(self, action):
        step = super().step(action)
        if self._table[solver.key(self.world.get_state())] == math.inf:
            step.done = True
        return step


def training(layout: str, *, term: str | None = None, strength: float | None = None, joint_exit_only: bool = False, discount: float = 1.0,
             start: str | None = None, curriculum: int | None = None, dead_end_termination: bool = False):
    """The training environment of one layout: the reward (`rewards.training_reward`), then a start from the solver
    (`start`: "jump" or "reverse", with `curriculum` the length of the reverse curriculum in training steps), then
    dead-end termination. With the defaults it is the plain environment."""
    env = environment.plain(layout)
    if dead_end_termination:
        env = _NothingForTheDeadEnd(env)
    env = rewards.training_reward(env, term, strength, joint_exit_only, discount)
    if start is not None:
        env = SolverStart(env, start, curriculum)
    if dead_end_termination:
        env = DeadEndTermination(env)
    return env
