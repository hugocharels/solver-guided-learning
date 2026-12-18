"""The exact solver of a layout: T*, the dead ends, the plan and the crossings left.

T*(s) is the fewest joint steps from state s to joint success (every agent on an exit).

Method:
1. A breadth-first search forward from the start state over joint actions lists every reachable state and, for
   each, the states one step before it.
2. A breadth-first search backward from the goal states gives T*: a state found at depth d needs exactly d steps.
3. A reachable state the backward search never meets cannot lead to joint success: T* is infinite. This covers the
   dead ends (every agent alive, success impossible) and the states with a dead agent.

T* ignores the time limit of the episode. The search lists every state, so it is for small layouts: a 5x5 layout
with two agents has a few hundred states.
"""

import functools
import itertools
import math
from collections import deque

from lle import Action, World, WorldState

Key = tuple  # (positions of the agents, gems collected, who is alive): what tells two states apart
Table = dict[Key, float]  # state -> a number, T* or the crossings left


def key(state: WorldState) -> Key:
    return (tuple(state.agents_positions), tuple(state.gems_collected), tuple(state.agents_alive))


def _set(world: World, state: WorldState):
    world.reset()  # LLE can refuse a valid state when it is set after a state with a dead agent
    world.set_state(state)


def t_star(world: World) -> Table:
    """T* of every reachable state of the world, math.inf where joint success is impossible. The world is reset after."""
    world.reset()
    start = world.get_state()
    states = {key(start): start}
    before: dict[Key, set[Key]] = {}  # state -> the states one step before it
    goals = []
    queue = deque([key(start)])
    while queue:  # 1. forward
        k = queue.popleft()
        state = states[k]
        _set(world, state)
        if not all(state.agents_alive):
            continue  # a death ends the episode
        if all(agent.has_arrived for agent in world.agents):
            goals.append(k)
            continue  # joint success ends the episode
        for joint_action in itertools.product(*world.available_actions()):
            _set(world, state)
            world.step(list(joint_action))
            after = world.get_state()
            before.setdefault(key(after), set()).add(k)
            if key(after) not in states:
                states[key(after)] = after
                queue.append(key(after))
    table = {k: math.inf for k in states}
    for goal in goals:
        table[goal] = 0
    queue = deque(goals)
    while queue:  # 2. backward
        k = queue.popleft()
        for previous in before.get(k, ()):
            if table[previous] == math.inf:
                table[previous] = table[k] + 1
                queue.append(previous)
    world.reset()
    return table


def dead_ends(table: Table) -> list[Key]:
    """The states where every agent is alive and joint success is impossible."""
    return [k for k, t in table.items() if t == math.inf and all(k[2])]


def solver_action(world: World, table: Table) -> list[int] | None:
    """The first joint action, in LLE's order, that brings joint success one step closer from the current state.
    None when the state is a goal or joint success is impossible. The world is left in its current state."""
    state = world.get_state()
    if not isinstance(table, dict):  # the array of dense_solver.py has its own rule
        return table.action(key(state))
    t = table[key(state)]
    if not 0 < t < math.inf:
        return None
    for joint_action in itertools.product(*world.available_actions()):
        _set(world, state)
        world.step(list(joint_action))
        if table[key(world.get_state())] == t - 1:
            _set(world, state)
            return [action.value for action in joint_action]
    raise AssertionError("a state with a finite T* has a step that lowers it")


def plan(world: World, table: Table) -> list[list[int]]:
    """The joint actions of the solver's shortest way to joint success from the start state. The world is reset after."""
    world.reset()
    actions = []
    while (action := solver_action(world, table)) is not None:
        actions.append(action)
        world.step([Action(a) for a in action])
    world.reset()
    return actions


def helped(world: World) -> set[tuple[int, int]]:
    """The pairs (agent, laser) such that the agent stands in a beam of another colour that a teammate blocks."""
    positions = world.agents_positions
    return {(i, laser.laser_id) for laser in world.lasers if not laser.is_on for i, position in enumerate(positions) if position == laser.pos and i != laser.agent_id}


def crossings_left(world: World, table: Table) -> Table:
    """n(s) of every state: the fewest crossings still to make on a shortest way to joint success. A crossing is
    counted when an agent enters a blocked beam it was not standing in. The states from which joint success is
    impossible get the largest value met. The world is reset after."""
    crossings: Table = {}
    for k in sorted((k for k, t in table.items() if t < math.inf), key=table.get):  # the states closest to the goal first
        if table[k] == 0:
            crossings[k] = 0
            continue
        state = WorldState(list(k[0]), list(k[1]), list(k[2]))
        _set(world, state)
        already = helped(world)
        best = math.inf
        for joint_action in itertools.product(*world.available_actions()):
            _set(world, state)
            world.step(list(joint_action))
            after = key(world.get_state())
            if table[after] == table[k] - 1:
                best = min(best, crossings[after] + len(helped(world) - already))
        crossings[k] = best
    worst = max(crossings.values())
    world.reset()
    return {k: crossings.get(k, worst) for k in table}


# ---- for any layout

def start(layout: str) -> Key:
    """The key of the start state of a layout."""
    world = World(layout)
    world.reset()
    return key(world.get_state())


def t_star_of(layout: str):
    """T* of a layout, computed once per process: the table of `t_star` for a small layout, the array of
    `dense_solver.py` for a layout with more than two agents or more than 25 tiles. Both answer `table[key]`."""
    return _t_star_of(World(layout).world_string)  # one entry per layout, whether it comes from a file or from LLE


@functools.cache
def _t_star_of(layout: str):
    world = World(layout)
    if world.n_agents > 2 or world.width * world.height > 25:
        from .dense_solver import DenseTable

        return DenseTable(layout)
    return t_star(world)


def crossings_left_of(layout: str):
    """The crossings left of a layout, computed once per process (see `t_star_of`). Answers `crossings[key]`."""
    return _crossings_left_of(World(layout).world_string)


@functools.cache
def _crossings_left_of(layout: str):
    table = t_star_of(layout)
    world = World(layout)
    if isinstance(table, dict):
        return crossings_left(world, table)
    from .dense_solver import DenseCrossings

    world.reset()
    return DenseCrossings(table, key(world.get_state()))
