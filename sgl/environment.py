"""The environment of one layout, as the learners see it.

    plain(layout)  LLE on the layout with its own reward: +1 when an agent exits, +1 more when all have exited,
                   -1 when an agent dies. This is the environment of every evaluation.

The reward interventions (`rewards.py`) are wrappers put around it for training.
"""

from lle import ObservationType, World
from lle.env import LLE, SingleObjective


def plain(layout: str, observation: str = "perspective") -> LLE:
    world = World(layout)
    return LLE(world, SingleObjective(world.n_agents), ObservationType.from_str(observation), ObservationType.from_str("flattened"))
