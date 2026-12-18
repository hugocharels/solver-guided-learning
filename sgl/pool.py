"""The environment a learner trains or is evaluated on: several layouts, one per episode, in turn.

    make(layouts)            the plain environment of an evaluation
    make(layouts, **method)  the training environment: each layout with the reward and the interventions of the method
                             (the keyword arguments of `episodes.training`)

Around the layouts come the time limit of an episode and, in each agent's observation, the number of the agent, as
the learners library does. An episode is played on the next layout of the list; the first episode is on the second
layout.
"""

import marlenv
from marlenv.catalog import EnvPool

from . import episodes
from .layouts import TIME_LIMIT


def make(layouts: list[str], time_limit: int = TIME_LIMIT, **method):
    envs = [episodes.training(layout, **method) for layout in layouts]
    return marlenv.Builder(EnvPool(envs, sequential=True)).time_limit(time_limit).agent_id().build()
