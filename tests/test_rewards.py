"""The reward terms, against the worked example of the article: three episodes on the late-help layout, with what
each term adds at each step (figures/reward-example/table.json)."""
import json

import numpy as np
import pytest
from lle import Action

from sgl import environment, layouts, rewards, solver

TABLE = json.loads((layouts.FOLDER.parent / "figures" / "reward-example" / "table.json").read_text(encoding="utf-8"))
COLUMN = {"T* shaping": "tstar", "crossings potential": "stages", "cooperation bonus": "help_bonus", "step penalty": "step_penalty", "PBRS": "pbrs"}
N, S, STAY = Action.NORTH.value, Action.SOUTH.value, Action.STAY.value  # a joint action is [helper, helped agent]


def episodes() -> dict[str, list]:
    env = environment.plain(layouts.hand_written("late-help"))
    plan = solver.plan(env.world, solver.t_star_of(env.world.world_string))
    return {"solution": plan, "back": plan[:7] + [[STAY, N], [STAY, S], [S, S]], "alone": plan[:6] + [[S, STAY], [STAY, STAY]]}


def play(actions, **reward) -> list[float]:
    env = rewards.training_reward(environment.plain(layouts.hand_written("late-help")), **reward)
    env.reset()
    return [float(np.sum(env.step(a).reward)) for a in actions]


def number(text: str) -> float:
    return float(text.replace("−", "-"))


@pytest.mark.parametrize("term", COLUMN)
def test_each_term_adds_what_the_article_says(term):
    assert rewards.STRENGTH[term] == float(TABLE["strengths"][COLUMN[term]])
    for episode in TABLE["episodes"]:
        actions = episodes()[episode["name"]]
        plain, with_term = play(actions), play(actions, term=term)
        for row in episode["rows"]:
            i = row["step"] - 1
            assert plain[i] == pytest.approx(number(row["env"]))
            assert with_term[i] - plain[i] == pytest.approx(number(row[COLUMN[term]]), abs=1e-6), (episode["name"], row["step"])


def test_joint_exit_only_pays_one_at_joint_success_and_nothing_else():
    actions = episodes()
    assert play(actions["solution"], joint_exit_only=True) == [0] * 7 + [1]
    assert play(actions["alone"], joint_exit_only=True) == [0] * 8 and play(actions["alone"])[6] == 1  # the exit alone pays 1 in LLE
    assert play(actions["solution"], joint_exit_only=True, term="cooperation bonus") == [0] * 6 + [0.5, 1]


def test_with_the_learners_discount_a_step_that_changes_nothing_is_still_paid():
    wait = [[STAY, STAY]]
    assert play(wait, term="T* shaping") == [0]
    assert play(wait, term="T* shaping", discount=0.99) == pytest.approx([0.2 * 0.01 * 8])  # c (T - 0.99 T) with T* = 8
