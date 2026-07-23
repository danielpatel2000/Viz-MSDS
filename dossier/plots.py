"""Chart functions for dossier. Every function takes a DataFrame first and
returns a Matplotlib Figure (never calls plt.show() or saves to disk)."""
from __future__ import annotations
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from .theme import apply_theme, style_axes
from .utils import (categorical_columns, infer_xy, numeric_columns,
                     require_columns, require_numeric)


def _setup(ax, mode: str):
    palette = apply_theme(mode)
    fig = plt.figure(figsize=(6, 4)) if ax is None else ax.figure
    ax = fig.add_subplot(111) if ax is None else ax
    return fig, ax, palette


def plot_line(df: pd.DataFrame, x=None, y=None, hue=None, *, title=None,
              ax=None, mode="dark", **kwargs) -> Figure:
    """Plot line(s) of ``y`` over ``x``, split by ``hue``. Ex: plot_line(df, x="date", y="v")."""
    x, y = infer_xy(df, x, y)
    require_numeric(df, y)
    fig, ax, palette = _setup(ax, mode)
    if hue is not None:
        require_columns(df, hue)
        for i, (key, g) in enumerate(df.sort_values(x).groupby(hue)):
            ax.plot(g[x], g[y], label=str(key), color=palette[i % len(palette)], **kwargs)
        ax.legend()
    else:
        d = df.sort_values(x)
        ax.plot(d[x], d[y], color=palette[0], **kwargs)
    ax.set_xlabel(x); ax.set_ylabel(y)
    if pd.api.types.is_datetime64_any_dtype(df[x]):
        fig.autofmt_xdate()
    style_axes(ax, title or f"{y} over {x}")
    return fig


def plot_area(df: pd.DataFrame, x=None, y=None, hue=None, *, stacked=True,
              title=None, ax=None, mode="dark", **kwargs) -> Figure:
    """Plot a filled area chart, stacking series by ``hue``. Ex: plot_area(df, x="date", y="v")."""
    x, y = infer_xy(df, x, y)
    require_numeric(df, y)
    fig, ax, palette = _setup(ax, mode)
    if hue is not None:
        require_columns(df, hue)
        piv = df.pivot_table(index=x, columns=hue, values=y, aggfunc="sum").sort_index()
        if stacked:
            ax.stackplot(piv.index, piv.T.values, labels=[str(c) for c in piv.columns],
                          colors=palette[: piv.shape[1]], alpha=0.85, **kwargs)
        else:
            for i, c in enumerate(piv.columns):
                ax.fill_between(piv.index, piv[c], color=palette[i % len(palette)], alpha=0.4, label=str(c))
                ax.plot(piv.index, piv[c], color=palette[i % len(palette)], linewidth=0.8)
        ax.legend()
    else:
        d = df.sort_values(x)
        ax.fill_between(d[x], d[y], color=palette[0], alpha=0.4, **kwargs)
        ax.plot(d[x], d[y], color=palette[0])
    ax.set_xlabel(x); ax.set_ylabel(y)
    if pd.api.types.is_datetime64_any_dtype(df[x]):
        fig.autofmt_xdate()
    style_axes(ax, title or f"{y} over {x}")
    return fig


def plot_bar(df: pd.DataFrame, x=None, y=None, hue=None, *, stacked=False,
             title=None, ax=None, mode="dark", **kwargs) -> Figure:
    """Plot grouped/stacked bars of ``y`` by ``x``. Ex: plot_bar(df, x="region", y="sales")."""
    x, y = infer_xy(df, x, y, need_cat_x=True)
    require_numeric(df, y)
    fig, ax, palette = _setup(ax, mode)
    if hue is not None:
        require_columns(df, hue)
        piv = df.pivot_table(index=x, columns=hue, values=y, aggfunc="mean")
        idx, n = np.arange(len(piv)), piv.shape[1]
        bottoms, width = np.zeros(len(piv)), 0.8 if stacked else 0.8 / max(n, 1)
        for i, c in enumerate(piv.columns):
            vals = piv[c].values
            offset = idx if stacked else idx + i * width - width * (n - 1) / 2
            ax.bar(offset, vals, width=width, bottom=bottoms if stacked else 0,
                   color=palette[i % len(palette)], label=str(c), **kwargs)
            if stacked:
                bottoms += vals
        ax.set_xticks(idx); ax.set_xticklabels(piv.index)
        ax.legend()
    else:
        agg = df.groupby(x)[y].mean()
        ax.bar(agg.index.astype(str), agg.values, color=palette[0], width=0.6, **kwargs)
    ax.set_xlabel(x); ax.set_ylabel(y)
    style_axes(ax, title or f"{y} by {x}")
    return fig


def plot_scatter(df: pd.DataFrame, x=None, y=None, hue=None, *, title=None,
                  ax=None, mode="dark", **kwargs) -> Figure:
    """Plot a scatter of ``y`` vs ``x``, colored by ``hue``. Ex: plot_scatter(df, x="h", y="w")."""
    x, y = infer_xy(df, x, y)
    require_numeric(df, x, y)
    fig, ax, palette = _setup(ax, mode)
    kwargs.setdefault("s", 18); kwargs.setdefault("alpha", 0.85)
    if hue is not None:
        require_columns(df, hue)
        for i, (key, g) in enumerate(df.groupby(hue)):
            ax.scatter(g[x], g[y], color=palette[i % len(palette)], label=str(key), **kwargs)
        ax.legend()
    else:
        ax.scatter(df[x], df[y], color=palette[0], **kwargs)
    ax.set_xlabel(x); ax.set_ylabel(y)
    style_axes(ax, title or f"{y} vs {x}")
    return fig


def plot_histogram(df: pd.DataFrame, x=None, y=None, hue=None, *, bins=25,
                    title=None, ax=None, mode="dark", **kwargs) -> Figure:
    """Plot a histogram of ``x``, overlaying groups by ``hue``. Ex: plot_histogram(df, x="v")."""
    if x is None:
        nums = numeric_columns(df)
        if not nums:
            raise ValueError("Could not infer x: DataFrame has no numeric column")
        x = nums[0]
    require_columns(df, x); require_numeric(df, x)
    fig, ax, palette = _setup(ax, mode)
    if hue is not None:
        require_columns(df, hue)
        for i, (key, g) in enumerate(df.groupby(hue)):
            ax.hist(g[x], bins=bins, color=palette[i % len(palette)], alpha=0.6, label=str(key), **kwargs)
        ax.legend()
    else:
        ax.hist(df[x], bins=bins, color=palette[0], alpha=0.85, **kwargs)
    ax.set_xlabel(x); ax.set_ylabel("count")
    style_axes(ax, title or f"distribution of {x}")
    return fig


def plot_box(df: pd.DataFrame, x=None, y=None, hue=None, *, title=None,
             ax=None, mode="dark", **kwargs) -> Figure:
    """Plot boxplots of numeric ``y`` grouped by ``x``. Ex: plot_box(df, x="region", y="sales")."""
    x, y = infer_xy(df, x, y, need_cat_x=True)
    require_numeric(df, y)
    fig, ax, palette = _setup(ax, mode)
    if hue is not None:
        require_columns(df, hue)
    groups = df.groupby([x, hue] if hue is not None else [x])[y]
    labels = ["\n".join(map(str, k)) if isinstance(k, tuple) else str(k) for k in groups.groups]
    bp = ax.boxplot([g.values for _, g in groups], patch_artist=True, widths=0.5,
                     medianprops={"color": "#0E1116" if mode == "light" else "#F4F3EF"}, **kwargs)
    ax.set_xticks(range(1, len(labels) + 1)); ax.set_xticklabels(labels)
    for i, box in enumerate(bp["boxes"]):
        box.set_facecolor(palette[i % len(palette)]); box.set_edgecolor(palette[i % len(palette)])
    ax.set_xlabel(x); ax.set_ylabel(y)
    style_axes(ax, title or f"{y} by {x}")
    return fig


def plot_heatmap(df: pd.DataFrame, x=None, y=None, hue=None, *, title=None,
                  ax=None, mode="dark", **kwargs) -> Figure:
    """Plot a correlation matrix, or a pivot of ``hue`` over ``x``/``y``. Ex: plot_heatmap(df)."""
    fig, ax, _ = _setup(ax, mode)
    if x is not None and y is not None:
        require_columns(df, x, y, hue)
        matrix = df.pivot_table(index=y, columns=x, values=hue, aggfunc="mean")
        title = title or f"{hue} by {x} and {y}"
    else:
        nums = numeric_columns(df)
        if len(nums) < 2:
            raise ValueError("Need at least 2 numeric columns for a correlation heatmap")
        matrix, title = df[nums].corr(), title or "correlation matrix"
        kwargs.setdefault("vmin", -1); kwargs.setdefault("vmax", 1)
    im = ax.imshow(matrix.values, cmap="RdGy_r" if mode == "dark" else "RdGy", aspect="auto", **kwargs)
    ax.set_xticks(range(len(matrix.columns))); ax.set_xticklabels(matrix.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(matrix.index))); ax.set_yticklabels(matrix.index)
    ax.grid(False)
    fig.colorbar(im, ax=ax, shrink=0.8)
    style_axes(ax, title)
    return fig
