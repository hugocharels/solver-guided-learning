"""What each reward intervention adds to the environment reward, step by step, on the late-help layout.

    uv run figures/reward_example.py

Three episodes, chosen so that no two reward terms pay on the same steps:
- the solver's shortest solution: the helper walks into its own beam (step 3) four steps before the crossing (step 7);
- the same up to the crossing, then the helped agent steps back out of the beam, crosses again, and both exit;
- the same up to the step before the crossing, then the helper exits alone (a dead end) and the other agent waits.

The numbers come from the training environment of each term (sgl/rewards.py), not from a formula: the script plays the
same actions in the plain environment and in the environment with the term, and the term is the difference of the two
rewards. It writes the table that the article reads (figures/reward-example/table.json) and the pictures of the states
next to it.
"""

import json
import math
from pathlib import Path

import numpy as np
from lle import Action

from sgl import environment, layouts, rewards, solver

LAYOUT = "late-help"
REWARDS = {"tstar": "T* shaping", "stages": "crossings potential", "help_bonus": "cooperation bonus", "step_penalty": "step penalty", "pbrs": "PBRS"}  # column of the table -> term
OUT = Path(__file__).parent / "reward-example"
N, S, STAY = Action.NORTH.value, Action.SOUTH.value, Action.STAY.value  # a joint action is [helper, helped agent]
H = rewards.TIME_LIMIT  # the value T* takes in the potential when it is infinite
C_TSTAR, C_CROSSINGS, PENALTY = rewards.STRENGTH["T* shaping"], rewards.STRENGTH["crossings potential"], rewards.STRENGTH["step penalty"]
GAMMA = 1.0  # the discount of the two potentials: a step that changes nothing is paid nothing


def calculations(t, t2, n, n2, measured):
    """The formula of each term that has one, with the numbers of this step (state before -> state after), as the
    article prints it. Each result is checked against the reward the training environment gave."""
    t, t2 = min(t, H), min(t2, H)
    values = dict(tstar=C_TSTAR * (t - GAMMA * t2), stages=C_CROSSINGS * (n - GAMMA * n2), step_penalty=-PENALTY * n2)
    for m, v in values.items():
        assert abs(v - measured[m]) < 1e-6, (m, v, measured[m])
    g = lambda x: f"{x:g}"  # noqa: E731
    return dict(
        tstar=f"{g(C_TSTAR)} × ({g(t)} − {g(t2)}) = {number(values['tstar'], fixed=True)}",
        stages=f"{g(C_CROSSINGS)} × ({g(n)} − {g(n2)}) = {number(values['stages'], fixed=True)}",
        step_penalty=f"−{g(PENALTY)} × {g(n2)} = {number(values['step_penalty'])}",
    )


def env_of(term):
    """The training environment of a term (None: the plain environment) and its world."""
    env = rewards.training_reward(environment.plain(layouts.hand_written(LAYOUT)), term=term, discount=GAMMA)
    env.reset()
    return env, env.world


def picture(world, path, scale=4):
    """LLE's picture of the current state, as in the figure of the layouts."""
    from PIL import Image

    image = Image.fromarray(world.get_image())
    path.parent.mkdir(parents=True, exist_ok=True)
    image.resize((image.width * scale, image.height * scale), Image.NEAREST).save(path)


def play(method, actions, pictures=None, first=1):
    """The reward of each step, with T* and the crossings left after it. `pictures`: a file prefix; the state after
    each step from `first` on is drawn as <prefix>-<step>.png, and the start state as <prefix>-0.png when first is 1."""
    env, world = env_of(method)
    t_star, crossings = solver.t_star_of(world.world_string), solver.crossings_left_of(world.world_string)
    out = []
    if pictures and first == 1:
        picture(world, Path(f"{pictures}-0.png"))
    for i, a in enumerate(actions, start=1):
        step = env.step(a)
        if pictures and i >= first:
            picture(world, Path(f"{pictures}-{i}.png"))
        k = solver.key(world.get_state())
        out.append(dict(reward=float(np.sum(step.reward)), T=t_star[k], n=crossings[k], done=bool(step.done)))
        if step.done:
            break
    return out


def number(v, fixed=False):
    """+0.214, +0.5, +1, 0, with a real minus sign, as the article prints them. `fixed`: always three decimals
    (+0.210, +0.500), for the two potentials, whose column mixes large and small amounts."""
    if abs(v) < 1e-9:
        return "0"
    text = f"{v:+.3f}" if fixed else f"{v:+.3f}".rstrip("0").rstrip(".")
    return text.replace("-", "−")


def rows(actions, what, name, first=1):
    """The rows of one episode from step `first` on; `what`: the words of each of these steps."""
    plain = play(None, actions, OUT / name, first)
    with_term = {m: play(term, actions) for m, term in REWARDS.items()}
    assert len(plain) == len(actions) == first - 1 + len(what), (name, len(plain), len(actions), len(what))
    out = []
    for i in range(first - 1, len(plain)):
        row = dict(step=i + 1, what=what[i - first + 1], T="∞" if plain[i]["T"] == math.inf else str(int(plain[i]["T"])), n=str(int(plain[i]["n"])), env=number(plain[i]["reward"]))
        added = {m: with_term[m][i]["reward"] - plain[i]["reward"] for m in REWARDS}
        row |= {m: number(added[m], fixed=m in ("tstar", "stages")) for m in REWARDS}
        before = plain[i - 1] if i else START
        show = lambda t: str(int(min(t, H)))  # noqa: E731
        row |= dict(T_change=f"{show(before['T'])} → {show(plain[i]['T'])}", n_change=f"{int(before['n'])} → {int(plain[i]['n'])}", calc=calculations(before["T"], plain[i]["T"], before["n"], plain[i]["n"], added))
        out.append(row)
    return out


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # the table printed below has a real minus sign
    _, world = env_of(None)
    t_star, crossings = solver.t_star_of(world.world_string), solver.crossings_left_of(world.world_string)
    start = solver.key(world.get_state())
    START = dict(T=t_star[start], n=crossings[start])
    plan = [list(a) for a in solver.plan(world, t_star)]
    assert len(plan) == 8, "the words below are written for the solution of 8 steps"
    episodes = [
        dict(name="solution", title="The shortest solution", rows=rows(plan, [
            "the helper walks to its beam",
            "the same",
            "the helper steps into its beam",
            "both walk, the helper in its beam",
            "the same",
            "the same",
            "the helped agent crosses",
            "both exit",
        ], "solution")),
        dict(name="back", title="The helped agent steps back (steps 1 to 7 as above)", rows=rows(plan[:7] + [[STAY, N], [STAY, S], [S, S]], [
            "the helped agent steps back",
            "it crosses again",
            "both exit",
        ], "back", first=8)),
        dict(name="alone", title="The helper leaves alone (steps 1 to 6 as above)", rows=rows(plan[:6] + [[S, STAY], [STAY, STAY]], [
            "the helper exits alone",
            "the other agent waits",
        ], "alone", first=7)),
    ]
    strengths = dict(tstar=f"{C_TSTAR:g}", stages=f"{C_CROSSINGS:g}", help_bonus=f"{rewards.STRENGTH['cooperation bonus']:g}", step_penalty=f"{PENALTY:g}", pbrs=f"{rewards.STRENGTH['PBRS']:g}", gamma=f"{GAMMA:g}", H=str(H))
    table = dict(layout=LAYOUT.replace("-", "_"), start=dict(T=str(int(t_star[start])), n=str(int(crossings[start]))), strengths=strengths, episodes=episodes)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "table.json").write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for e in episodes:
        print(f"\n{e['title']}\nstep  T*  n   env   " + "  ".join(f"{m:>12}" for m in REWARDS))
        for r in e["rows"]:
            print(f"{r['step']:>4} {r['T']:>3} {r['n']:>2} {r['env']:>5}   " + "  ".join(f"{r[m]:>12}" for m in REWARDS) + f"   {r['what']}")
