"""The environment of one layout, as the learners see it.

    plain(layout)  LLE on the layout with its own reward: +1 when an agent exits, +1 more when all have exited,
                   -1 when an agent dies. This is the environment of every evaluation.

The interventions on the reward (`rewards.py`) and on the episode (`episodes.py`) are wrappers put around it for
training; `episodes.training` puts them together.
"""

from lle import ObservationType, World
from lle.env import LLE, SingleObjective
from marlenv.wrappers import RLEnvWrapper


def plain(layout: str) -> LLE:
    """Each agent observes the grid from its own point of view ("perspective"); the state is flattened."""
    world = World(layout)
    return LLE(world, SingleObjective(world.n_agents), ObservationType.from_str("perspective"), ObservationType.from_str("flattened"))


class Wrapper(RLEnvWrapper):
    """A wrapper of an environment that still gives LLE's world, so that wrappers can be put one around the other."""

    @property
    def world(self):
        return self.wrapped.world
