"""The settings of the learners in the runs the article shows, for its appendix: writes settings.json.

    uv run figures/settings_table.py

One table per group of runs and family of learners, one row per setting, one column per learner; then the length,
the evaluation interval and the time limit of each group. The settings are those of the plain learner of each group
(sgl/experiments.py), every default filled in (sgl/learners.py).
"""
import json
from pathlib import Path

from sgl import experiments, learners

VALUE, PPO = ("dqn", "vdn", "qmix"), ("ippo", "mappo")
# table -> (title, experiment, name of the plain run of a learner, the learners)
TABLES = {
    "short-value": ("DQN, VDN and QMIX on the 5x5 layouts", "rq2-short-runs", "reference/{}/plain", VALUE),
    "short-ppo": ("IPPO and MAPPO on the 5x5 layouts", "rq2-short-runs", "reference/{}/plain", PPO),
    "level6-value": ("DQN, VDN and QMIX on level 6", "level-6", "{}/plain", VALUE),
}
NAMES = {  # setting -> its name in the article, in the order of the rows
    "mlp_sizes": "hidden layers", "independent": "one network per agent", "gamma": "discount",
    "duelling": "duelling", "double_q": "double Q-learning", "memory_size": "replay memory, transitions", "batch_size": "batch",
    "train_every": "environment steps per update", "lr": "learning rate", "optimiser": "optimiser", "target_tau": "target network, rate of update",
    "grad_norm_clipping": "gradient clipping", "epsilon": "random actions, probability", "epsilon_over": "random actions fall over",
    "mixer_embed": "mixer, embedding", "hypernet_embed": "mixer, hypernetwork",
    "rollout": "steps per update", "epochs": "passes per update", "minibatch_size": "minibatch", "lr_actor": "learning rate, actor",
    "lr_critic": "learning rate, critic", "clip": "clipping of the policy ratio", "value_coef": "weight of the value loss",
    "entropy_coef": "entropy coefficient", "gae_lambda": "GAE lambda", "value_loss": "value loss", "mixer": "mixer of the critics",
}  # fmt: skip
NOT_SHOWN = {"noisy", "normalize_advantages", "epsilon_start", "epsilon_end", "epsilon_fraction", "epsilon_steps"}  # the same everywhere, or folded in two rows


def text(value) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return ", ".join(str(x) for x in value)
    if isinstance(value, float):
        return f"{value:g}"
    return f"{value:,}" if isinstance(value, int) else str(value)


def settings(run) -> dict:
    p = {k: v for k, v in learners.resolve(run.learner, run.params).items() if v is not None}
    if run.learner == "mappo":
        p["mixer"] = "vdn"  # MAPPO sums the critics' values (learners.py)
    if "epsilon_start" in p:
        p["epsilon"] = f"{p['epsilon_start']:g} to {p['epsilon_end']:g}"
        p["epsilon_over"] = f"{p['epsilon_steps']:,} steps" if "epsilon_steps" in p else f"{round(p['epsilon_fraction'] * run.steps):,} steps ({p['epsilon_fraction']:g} of the run)"
    assert not set(p) - set(NAMES) - NOT_SHOWN, f"a setting has no name in the article: {set(p) - set(NAMES) - NOT_SHOWN}"
    return {NAMES[k]: text(p[k]) for k in NAMES if k in p}


out = {}
for table, (title, experiment, name, these) in TABLES.items():
    runs = experiments.runs(experiment, 0)
    columns = [settings(runs[name.format(learner)]) for learner in these]
    rows = [n for n in NAMES.values() if any(n in c for c in columns)]
    out[table] = dict(title=title, learners=[x.upper() for x in these], rows=[[n, *(c.get(n, "") for c in columns)] for n in rows])
groups = {"RQ2, hand-written layouts": experiments.runs("rq2-short-runs", 0)["reference/vdn/plain"], "Dead-end termination": experiments.runs("dead-end-study", 0)["beside-exit/vdn/plain"], "Level 6": experiments.runs("level-6", 0)["vdn/plain"]}
out["runs"] = [[name, f"{r.steps:,}", f"{r.eval_every:,}", str(r.time_limit), "perspective"] for name, r in groups.items()]
path = Path(__file__).parent / "settings.json"
path.write_text(json.dumps(out, indent=1), encoding="utf-8")
print("written", path)
