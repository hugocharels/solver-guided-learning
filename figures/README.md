# Figures

[Home](../README.md)

The pictures the article and the notes use that are not drawn from results. The result figures are in [`results/`](../results/README.md).

| Path | What it is | Made by |
| --- | --- | --- |
| `hand-written/` | The eight hand-written layouts at their start. | [`draw_layouts.py`](draw_layouts.py) |
| `dead-end-study/` | The six layouts of the dead-end study at their start. | [`draw_layouts.py`](draw_layouts.py) |
| `level-6.png` | Level 6 of LLE without its gems. | [`draw_layouts.py`](draw_layouts.py) |
| `reward-example/` | The worked example of the reward terms on the late-help layout: `table.json` and the pictures of its states. | [`reward_example.py`](reward_example.py) |
| `random-play.csv` | How often random play enters a dead end, and dies, on each hand-written layout. | [`random_play.py`](random_play.py) |
| `hand-written-diagrams/` | The cooperation sequence diagram of each hand-written layout, and its legend. | [`cooperation_diagrams.py`](cooperation_diagrams.py) |
| `layout-example/` | The solver's solution of generated layout 151, step by step. | [`layout_properties.py`](layout_properties.py) |
| `layout-properties.png`, `layout-properties.csv` | Properties of 600 generated layouts and of the hand-written ones (the random play there uses 300 episodes a layout). | [`layout_properties.py`](layout_properties.py), with [`sgl/properties.py`](../sgl/properties.py) |
| `settings.json` | The learner settings of the runs shown in the article, for its appendix. | [`settings_table.py`](settings_table.py) |
| `examples/` | Ten planned figures drawn from **invented values**, marked in red in the article. To be replaced by real figures. | `scripts/example_figures.py` of the earlier repository: not here |
| `lle-annotated.png` | The elements of an LLE layout. | the documentation of LLE |
| `lle-layout.png` | A layout of LLE, for the first page of the article. | the documentation of LLE |

Every file here has its script except `examples/` and the two pictures of LLE. Each script redraws its files exactly:

```
uv run figures/draw_layouts.py
uv run figures/cooperation_diagrams.py
uv run figures/reward_example.py
uv run figures/layout_properties.py
uv run figures/random_play.py
uv run figures/settings_table.py
```
