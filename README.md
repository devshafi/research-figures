# research-figures

A [Claude Code](https://claude.com/claude-code) skill that gives research figures one consistent house style in
every project: SVG plus a 600-dpi PNG (no PDF), pure white background, caption centred at the bottom, and the
same fixed colours everywhere.

![Ten chart types in this style (made-up numbers)](examples/gallery.jpg)

## What's inside
- `SKILL.md`: the rules Claude follows whenever it makes or changes a figure.
- `figkit.py`: a small Python helper (matplotlib) with the palette, `style()`, `caption()`, `save_fig()`,
  `ramp()` / `cmap()` (computed colour ramps: deep violet for heatmaps, blue-white-magenta for +/- data),
  `check()` (colour-blind check of a palette) and `wilson()` (95 % intervals for rates).
- `examples/demo.py`: ten chart types (grouped / horizontal / stacked bars, dot plot with intervals, line,
  scatter, diverging heatmap, confusion matrix, donut, distribution).

## Install
```bash
git clone <this repo> ~/.claude/skills/research-figures
```
Claude Code then uses it automatically when you ask for a figure, or by name: `/research-figures`.
For a project, add one line to its `CLAUDE.md`: *For any figure, use the research-figures skill.*

## Use without Claude
```python
import figkit as fk
fk.style()
fig, ax = plt.subplots(figsize=fk.DOUBLE)
...
fk.caption(fig, "Attack success across five models")
fk.save_fig(fig, "study08/attack_by_model")   # figures/study08/attack_by_model.svg + .png
```
The figures folder comes from a `figures.toml` (`root = "figures"`) at the project root.

## Licence
MIT, see `LICENSE`.
