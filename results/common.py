"""What the plot scripts share: the order and the colour of the learners and the methods, and how steps are written."""
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.ticker import FuncFormatter

LEARNERS = ["DQN", "VDN", "QMIX", "IPPO", "MAPPO"]
LEARNER_COLOR = {"DQN": "#777777", "VDN": "#2a78d6", "QMIX": "#1aa37a", "IPPO": "#f0622d", "MAPPO": "#8e44ad"}
# One colour per method in every figure. On joint exit only a method has the light shade of its colour.
COLOR = {
    "plain": "#555555", "plain, dead-end termination": "#008000",
    "T* shaping": "#2a78d6", "crossings potential": "#1aa37a", "cooperation bonus": "#e8a000", "step penalty": "#e879a8", "PBRS": "#8c564b",
    "jump-start": "#f0622d", "reverse curriculum": "#e8454a",
    "demonstration replay": "#8e44ad", "imitation loss": "#8e44ad", "demonstrations": "#8e44ad",
    "imitation only": "#c39bd3", "DQfD": "#4a235a",
}
ENVIRONMENT, JOINT_ONLY = "environment reward", "joint exit only"


def colour(method: str, reward: str = ENVIRONMENT):
    r, g, b = to_rgb(COLOR[method])
    return (r, g, b) if reward == ENVIRONMENT else tuple(1 - 0.5 * (1 - x) for x in (r, g, b))


def label(method: str, reward: str = ENVIRONMENT) -> str:
    return method if reward == ENVIRONMENT else f"{method}, {JOINT_ONLY}"


def steps_axis(ax):
    """Steps written 50k, 1M."""
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: "0" if x == 0 else f"{x / 1e6:g}M" if x >= 1e6 else f"{x / 1e3:g}k"))


def trailing(values, n: int = 5):
    """Mean of the last n evaluations at each evaluation, to read a curve of 0s and 1s."""
    return values.rolling(n, min_periods=1).mean()


def legend_below(fig, handles, columns: int):
    """One legend under all the panels."""
    fig.legend(handles=handles, loc="lower center", ncol=columns, frameon=False)


def save(fig, path, dpi: int = 150):
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print("written", path)
