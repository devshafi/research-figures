---
name: research-figures
description: House style for research figures in any project. Use whenever making, changing or saving a chart, plot or figure (matplotlib, seaborn, notebooks, paper figures). SVG plus a high-quality PNG, pure white background, caption centred at the bottom, the same fixed colours in every project.
---

# Research figures

Every figure in every project looks the same way. Follow these rules; don't ask about them.

## Output
- Save each figure twice with the same name: **SVG** (slides, editing) and **PNG at 600 dpi** (papers: Overleaf
  takes PNG, not SVG). **Never PDF.**
- **Pure white background** (`#ffffff`) in both.
- SVG text stays **editable text** (`svg.fonttype: none`), and saving an unchanged figure gives an unchanged file
  (no date, fixed IDs), so git shows no false changes.

## Layout
- **Caption at the bottom, centred**, in the author's words when given:
  `fig.text(0.5, 0.01, caption, ha="center", va="bottom", fontsize=10.5)` and leave room for it
  (`fig.tight_layout(rect=(0, 0.07, 1, 1))`). A short descriptive phrase, no full stop.
- **No title or other text at the top**, and no study / experiment labels ("Study 8") inside the figure.
- Light grid, no box around the plot, legend without a frame, axis labels in plain words with units.
- Long tick labels: wrap them over two lines ("lane\nchange"), don't slant them.
- For papers: single column 3.4 in wide, double column 7 in wide.

## Colours (identical in every project)
- Text `#0b0b0b`, secondary text `#52514e`, grid `#e4e3df`, grey for "other" / baselines `#b0aea8`.
- **Categories** (models, methods, groups), in this order, never cycled:
  `#4cc9f0 #4361ee #f72585 #7209b7 #b5179e #a4133c #3c096c #2b9348`.
  Once a thing has a colour in a project, it keeps it in every figure (record it in that project's `figkit.py`).
  Related items (e.g. small and large version of one model) get shades of one colour.
  The one weak pair for colour-blind readers, `#7209b7` / `#b5179e`, should not sit side by side.
- **More than 8 categories:** change the figure, not the palette: colour the few that matter and grey the rest,
  group small ones as "other", or split into small multiples. New colours only by adding them to this skill,
  after `figkit.check()` (every pair >= 8 for normal vision and colour blindness).
- **Heatmaps and confusion matrices:** white -> deep violet `#3c096c` (`figkit.cmap("heat")`), one colour getting
  lighter with smaller values. Not hue-changing maps (magma etc.): they make small values look important.
- **Plus/minus data** (change vs baseline): blue `#4361ee` - white - magenta `#f72585` (`figkit.cmap("diverging")`),
  white = no change, centred on zero.
- Good / bad pairs (e.g. correct vs wrong): `#3a0ca3` vs `#f72585`.
- Ramps are **computed** from these anchors (`figkit.ramp`), never picked by eye. Colour is never the only clue:
  label lines and points directly, keep labels from overlapping.

## Where figures go (asked once per project)
1. Look for `figures.toml` at the project root. If it exists, use it.
2. If not, look for an existing figures folder, then **ask once**: keep the default or choose another place.
   Default: `figures/studyNN/<name>.svg` + `.png` (two-digit numbers) and `figures/videos/` for videos. Other
   projects may use topic folders (e.g. `eda/`, `models/`).
   **One copy of each figure only** (single source of truth): the paper uses the files where they are, no
   separate paper folder or copies.
3. Write the answer to `figures.toml` (`root`, `subfolders`), then never ask again in that project.

## The helper file
This skill ships `figkit.py` (palette, `style()`, `caption()`, `save_fig()`, `ramp()`, `cmap()`, `check()`, `wilson()`). On first use in a project,
copy it next to the notebooks or code that make figures and import it. It carries a `VERSION`; if the project's
copy is older than the skill's, say so and offer to update it (never re-render old figures unless asked).

## Before calling a figure done
Open the PNG and look at it: no overlapping labels, caption fully visible, colours as listed, legend readable.
