# dossierviz

A small, opinionated Python plotting library on top of Matplotlib. Every
public function takes a pandas `DataFrame` and returns a `Figure`, styled in
a muted "spy-tech minimalism" aesthetic — dark (or light) background, thin
lines, inward ticks, faint dotted gridlines, monospace type.

## Install

```bash
pip install dossierviz
```

The distribution is named `dossierviz`, but you import it as `dossier`:

```python
import dossier as dz
```

To work from a clone instead, install it in editable mode:

```bash
pip install -e .
```

## Usage

```python
import pandas as pd
import dossier as dz

df = pd.DataFrame({"date": pd.date_range("2025-01-01", periods=30),
                    "sales": range(30), "region": ["N", "S"] * 15})
fig = dz.plot_line(df, x="date", y="sales", hue="region", title="Sales")
fig.savefig("sales.png", dpi=150, bbox_inches="tight")
```

## Chart types

`plot_line`, `plot_area`, `plot_bar` (grouped/stacked via `stacked=`),
`plot_scatter`, `plot_histogram`, `plot_box`, `plot_heatmap`
(correlation matrix by default, or a pivoted heatmap when `x`/`y`/`hue`
are all given).

Every function shares the same signature convention:

```python
plot_<type>(df, x=None, y=None, hue=None, *, title=None, ax=None, mode="dark", **kwargs)
```

`x`/`y` are inferred from column dtypes when omitted, and missing/wrong-typed
columns raise a clear `ValueError`.

## Theme

`apply_theme(mode="dark"|"light")` sets the rcParams theme and returns its
8-color accent palette; it's called automatically by every plot function.
`get_palette(mode)` returns the palette without mutating rcParams.
`crosshair(ax, x, y)` and `rule(ax, y=..., x=...)` draw the corner-tick and
thin-rule annotations used throughout.

## Examples

```bash
python examples/generate_examples.py
```

Generates one figure per chart type into `examples/output/`.
