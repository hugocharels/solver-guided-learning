"""Properties of a layout, computed without any training: by the solver, and by random play.

From the solver, over the shortest ways to joint success from the start state ("every shortest way"):
    length of the solution   T* of the start
    way to the beam          fewest steps until a helper (the agent of a laser's colour) stands in its own beam
    early exit               fewest steps until a dead end with a helper on an exit: the helper has left alone
    temptation               length of the solution minus early exit, 0 if the helper can never leave alone: how long
                             before joint success the helper could already have exited
    delay                    fewest steps after the last step that ends inside a blocked beam
    waiting                  fewest steps in which an agent not yet on an exit keeps its tile
    dead ends                reachable states where every agent is alive and joint success is impossible
Each "fewest" is taken property by property: the value holds on every shortest way. A helper that can never do
something gets 99.

From random play (`random_play`): both agents choose uniformly among their available actions.
"""
import itertools
import math
import random
from collections import deque

from lle import World, WorldState

from . import solver
from .layouts import TIME_LIMIT

NEVER = 99


def _set(world: World, k) -> None:
    world.reset()  # LLE can refuse a valid state set after a state with a dead agent
    world.set_state(WorldState(list(k[0]), list(k[1]), list(k[2])))


def _steps_to(world: World, goal) -> int | None:
    """Fewest steps from the start state to a state that meets `goal`, None if no reachable state does."""
    world.reset()
    exits = set(world.exit_pos)
    start = solver.key(world.get_state())
    depth, queue = {start: 0}, deque([start])
    while queue:
        k = queue.popleft()
        if goal(k):
            return depth[k]
        if not all(k[2]) or all(p in exits for p in k[0]):
            continue  # the episode ends here
        _set(world, k)
        for joint in itertools.product(*world.available_actions()):
            _set(world, k)
            world.step(list(joint))
            k2 = solver.key(world.get_state())
            if k2 not in depth:
                depth[k2] = depth[k] + 1
                queue.append(k2)
    return None


def of(layout: str) -> dict[str, int]:
    """The properties of a layout from the solver (module docstring)."""
    table = solver.t_star_of(layout)
    world = World(layout)
    world.reset()
    start = solver.key(world.get_state())
    assert table[start] < math.inf, "joint success is unreachable from the start state"
    exits = set(world.exit_pos)
    helpers = {laser.agent_id for laser in world.lasers if laser.agent_id < world.n_agents}
    beams = {i: {laser.pos for laser in world.lasers if laser.agent_id == i} for i in helpers}

    def helper_out(k) -> bool:
        return table[k] == math.inf and all(k[2]) and any(k[0][i] in exits for i in helpers)

    wait, delay = {}, {}  # over the shortest ways from each state, from joint success backwards
    for k in sorted((k for k, t in table.items() if t < math.inf), key=table.get):
        if table[k] == 0:
            wait[k], delay[k] = 0, None  # no step inside a blocked beam on the way from here
            continue
        _set(world, k)
        arrived = {i for i, p in enumerate(k[0]) if p in exits}
        steps = []  # (successor, inside a blocked beam after the step, an agent kept its tile)
        for joint in itertools.product(*world.available_actions()):
            _set(world, k)
            world.step(list(joint))
            k2 = solver.key(world.get_state())
            if table[k2] == table[k] - 1:
                steps.append((k2, bool(solver.helped(world)), any(k2[0][i] == k[0][i] for i in range(world.n_agents) if i not in arrived)))
        wait[k] = min(wait[k2] + kept for k2, _, kept in steps)
        after = [d for d in (delay[k2] if delay[k2] is not None else (table[k2] if inside else None) for k2, inside, _ in steps) if d is not None]
        delay[k] = min(after) if after else None
    early = _steps_to(world, helper_out)
    to_beam = _steps_to(world, lambda k: any(k[2][i] and k[0][i] in tiles for i, tiles in beams.items()))
    world.reset()
    length = int(table[start])
    return {
        "length of the solution": length,
        "way to the beam": to_beam if to_beam is not None else NEVER,
        "early exit": early if early is not None else NEVER,
        "temptation": max(0, length - early) if early is not None else 0,
        "delay": int(delay[start]) if delay[start] is not None else 0,
        "waiting": wait[start],
        "dead ends": sum(t == math.inf and all(k[2]) for k, t in table.items()),
    }


def random_play(layout: str, episodes: int, seed: int = 0) -> dict[str, float]:
    """Episodes of 25 steps with uniformly random available actions. Returns the share of the episodes that enter a
    dead end (the episode goes on after it, as in LLE) and the share that end with a death."""
    table, world, rng = solver.t_star_of(layout), World(layout), random.Random(seed)
    entered = deaths = 0
    for _ in range(episodes):
        world.reset()
        dead_end = False
        for _ in range(TIME_LIMIT):
            world.step([rng.choice(actions) for actions in world.available_actions()])
            state = world.get_state()
            if not all(state.agents_alive):
                deaths += 1
                break
            t = table[solver.key(state)]
            if t == 0:
                break
            dead_end = dead_end or t == math.inf
        entered += dead_end
    return {"dead ends in random play": entered / episodes, "deaths in random play": deaths / episodes}
