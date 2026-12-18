"""The properties of a layout, against the worked example of the article and the table of properties."""
import csv

from sgl import layouts, properties

TABLE = {(r["source"], r["layout"]): r for r in csv.DictReader(open(layouts.FOLDER.parent / "figures" / "layout-properties.csv"))}


def test_the_worked_example_of_the_article():
    """Layout 151, read off the pictures of its solution: length 5, way to the beam 2, early exit 1, temptation 5 - 1 = 4."""
    p = properties.of(layouts.generated(151))
    assert (p["length of the solution"], p["way to the beam"], p["early exit"], p["temptation"]) == (5, 2, 1, 4)


def test_the_hand_written_layouts_match_the_table():
    for name in layouts.HAND_WRITTEN:
        row = TABLE["hand-written", name.replace("-", " ")]
        assert {k: str(v) for k, v in properties.of(layouts.hand_written(name)).items()} == {k: row[k] for k in properties.of(layouts.hand_written(name))}


def test_random_play_is_the_same_every_time():
    once, again = (properties.random_play(layouts.hand_written("temptation"), 200) for _ in range(2))
    assert once == again and 0.5 < once["dead ends in random play"] < 0.8
