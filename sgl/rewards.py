"""The reward a layout is trained with: one of the two rewards, plus the term of at most one reward intervention.

The two rewards:
    environment reward  LLE's own (`environment.plain`)
    joint exit only     +1 on the step of joint success and nothing else (`JointExitOnly`)

The five reward interventions, each a wrapper that adds its term to the reward of a step:
    T* shaping           c (T - T')       T, T': T* before and after the step, capped at the time limit
    crossings potential  c (n - n')       n, n': the crossings left before and after the step
    cooperation bonus    b                once per laser and per episode, when an agent first stands in its blocked beam
    step penalty         -p n'            every step
    PBRS                 c                the first time each agent stands in each beam

`training_reward` puts them together. Nothing here is used at evaluation.
"""

import numpy as np
from marlenv.wrappers import PotentialShaping

from . import solver
from .environment import Wrapper
from .layouts import LEVEL_6_TIME_LIMIT, TIME_LIMIT

class JointExitOnly(Wrapper):
    """The environment reward replaced by +1 on the step of joint success and 0 otherwise: nothing for an agent that
    exits alone, nothing for a death."""

    def step(self, action):
        step = super().step(action)
        step.reward = step.reward * 0 + step.info["joint_exit"]
        return step


class _Potential(PotentialShaping):
    """A potential phi(s): the term of a step is discount * phi(after) - phi(before). With discount 1 a step that
    changes nothing adds nothing. On the step where an agent dies the term is 0."""

    def __init__(self, env, strength: float, discount: float = 1.0):
        self.strength = strength
        super().__init__(env, discount)

    @property
    def world(self):
        return self.wrapped.world

    def compute_potential(self) -> float:
        state = self.world.get_state()
        if not all(state.agents_alive):
            return self._current_potential / self.gamma  # makes the term of this step 0
        return -self.strength * self.value(state)

    def value(self, state) -> float:
        raise NotImplementedError


class TStarShaping(_Potential):
    """phi(s) = -c min(T*(s), H): a step closer to joint success is paid c, a step away is charged c, and a step into
    a dead end is charged c (H - T). H is the time limit: 25 on a 5x5 layout, 78 on level 6 (LLE's: width x height / 2).
    A step on which an agent dies has no term (see `_Potential`), so under this shaping a death costs less than entering
    a dead end: a choice of the design, stated in the note of T* shaping."""

    def __init__(self, env, strength: float = 0.2, discount: float = 1.0):
        world = env.world
        self._table = solver.t_star_of(world.world_string)
        self.limit = TIME_LIMIT if world.width * world.height <= 25 else LEVEL_6_TIME_LIMIT
        super().__init__(env, strength, discount)

    def value(self, state) -> float:
        return min(self._table[solver.key(state)], self.limit)


class CrossingsPotential(_Potential):
    """phi(s) = -c n(s): a crossing is paid c, and the pay is taken back if the crossing is undone."""

    def __init__(self, env, strength: float = 0.5, discount: float = 1.0):
        self._crossings = solver.crossings_left_of(env.world.world_string)
        super().__init__(env, strength, discount)

    def value(self, state) -> float:
        return self._crossings[solver.key(state)]


class PBRS(_Potential):
    """The shaping LLE already has: phi = -c times the pairs (agent, beam) where the agent has not yet stood in the
    beam in this episode. Entering a beam for the first time pays c, the beam of the agent's own colour included.
    No solver. Two differences with LLE's own class: the observation is not changed, and an agent that dies in a beam
    is not paid."""

    def __init__(self, env, strength: float = 1.0, discount: float = 1.0):
        world = env.world
        self._beams = [{laser.pos for laser in world.lasers if laser.laser_id == source.laser_id} for source in world.laser_sources]
        self._entered = np.zeros((world.n_agents, len(self._beams)), dtype=bool)
        super().__init__(env, strength, discount)

    def reset(self, *, seed: int | None = None):
        self._entered[:] = False  # before the reset below, which computes phi of the start state
        return super().reset(seed=seed)

    def value(self, state) -> float:
        for i, position in enumerate(self.world.agents_positions):
            for j, beam in enumerate(self._beams):
                if position in beam:
                    self._entered[i, j] = True
        return float(self._entered.size - self._entered.sum())


class CooperationBonus(Wrapper):
    """b once per laser and per episode, on the first step in which an agent stands in its beam while a teammate
    blocks it. No solver: that the beam is blocked is read from the state."""

    def __init__(self, env, strength: float = 0.5):
        super().__init__(env)
        self.strength = strength
        self._crossed: set[int] = set()  # the lasers already paid in this episode

    def reset(self, *, seed: int | None = None):
        self._crossed = set()
        return super().reset(seed=seed)

    def step(self, action):
        step = super().step(action)
        new = {laser for _, laser in solver.helped(self.world)} - self._crossed
        self._crossed |= new
        step.reward += self.strength * len(new)
        return step


class StepPenalty(Wrapper):
    """-p n(s') every step: a small cost as long as a crossing is still to make."""

    def __init__(self, env, strength: float = 0.015):
        super().__init__(env)
        self.strength = strength
        self._crossings = solver.crossings_left_of(self.world.world_string)

    def step(self, action):
        step = super().step(action)
        step.reward -= self.strength * self._crossings[solver.key(self.world.get_state())]
        return step


TERMS = {"T* shaping": TStarShaping, "crossings potential": CrossingsPotential, "cooperation bonus": CooperationBonus, "step penalty": StepPenalty, "PBRS": PBRS}
STRENGTH = {"T* shaping": 0.2, "crossings potential": 0.5, "cooperation bonus": 0.5, "step penalty": 0.015, "PBRS": 1.0}  # the values used on the 5x5 layouts


def training_reward(env, term: str | None = None, strength: float | None = None, joint_exit_only: bool = False, discount: float = 1.0):
    """`env` (a plain environment) with the training reward: the environment reward or joint exit only, plus the term
    of one reward intervention. `discount`: of the two potentials of the solver; PBRS always has 1."""
    if joint_exit_only:
        env = JointExitOnly(env)
    if term is None:
        return env
    strength = STRENGTH[term] if strength is None else strength
    if term in ("T* shaping", "crossings potential"):
        return TERMS[term](env, strength, discount)
    return TERMS[term](env, strength)
