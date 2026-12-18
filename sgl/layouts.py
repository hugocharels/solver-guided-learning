"""The layouts of the study, as text files in the folder `layouts/` of the repository.

    generated/0000.txt to 5999.txt  5x5, two agents, one laser, each certified to require cooperation
    hand-written/<name>.txt         eight 5x5 layouts, one per difficulty
    dead-end-study/<name>.txt       six 5x5 layouts where a dead end is easy to reach
    level-6.txt                     level 6 of LLE without its gems: 13x12, four agents, three lasers

The generated layouts are cut in three splits. The test layouts are for the final numbers only, so they are given
only when asked for by name: `split("test", open_test=True)`.
"""

from collections.abc import Iterator
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "layouts"
SPLITS = {"train": range(0, 5000), "validation": range(5000, 5500), "test": range(5500, 6000)}
HAND_WRITTEN = ("reference", "temptation", "exposure", "detour", "hazard", "late-help", "mutual-dependence", "crossed-exit")
DEAD_END_STUDY = ("beside-exit", "between-exits", "three-exits", "exit-on-path", "hold-the-beam", "door")
TIME_LIMIT = 25  # steps of an episode on a 5x5 layout
LEVEL_6_TIME_LIMIT = 78


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def generated(i: int) -> str:
    """Generated layout i. Use `split` to take layouts of a split: this function does not protect the test layouts."""
    return _read(FOLDER / "generated" / f"{i:04d}.txt")


def split(name: str, first: int = 0, size: int | None = None, *, open_test: bool = False) -> list[str]:
    """`size` layouts of a split from its layout `first` on (default: to its end)."""
    if name == "test" and not open_test:
        raise PermissionError("the test layouts are for the final numbers: pass open_test=True to read them")
    indices = SPLITS[name][first : None if size is None else first + size]
    if size is not None and len(indices) != size:
        raise ValueError(f"the {name} split has {len(SPLITS[name])} layouts: cannot take {size} from {first}")
    return [generated(i) for i in indices]


def hand_written(name: str) -> str:
    return _read(FOLDER / "hand-written" / f"{name}.txt")


def dead_end_study(name: str) -> str:
    return _read(FOLDER / "dead-end-study" / f"{name}.txt")


def level_6() -> str:
    return _read(FOLDER / "level-6.txt")


def generate(n: int) -> Iterator[str]:
    """The first n generated layouts, drawn again: seeds 0, 1, 2, ..., one per layout, duplicates skipped.
    `python -m sgl.layouts` checks that this gives back the files of `generated/`."""
    import lle

    builder = lle.generate(width=5, height=5, n_agents=2).random().lasers(1).walls("auto").gems(0).cooperative().cap(TIME_LIMIT)
    seen, seed = set(), 0
    while len(seen) < n:
        layout = builder.build(seed=seed).world_string
        seed += 1
        if layout not in seen:
            seen.add(layout)
            yield layout


if __name__ == "__main__":
    n = len(list((FOLDER / "generated").glob("*.txt")))
    different = [i for i, layout in enumerate(generate(n)) if layout != generated(i)]
    print(f"{n} layouts drawn again, {len(different)} differ from the files" + (f": {different[:10]}" if different else ""))
