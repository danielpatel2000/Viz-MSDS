"""Spy-tech minimalism theme: rcParams + palettes for dossier plots."""
from __future__ import annotations
import matplotlib as mpl
from matplotlib.font_manager import FontProperties, findfont

_FONTS = ["IBM Plex Mono", "JetBrains Mono", "DejaVu Sans Mono", "monospace"]
_PALETTES = {
    "dark": {"bg": "#0E1116", "fg": "#C9D1D9", "grid": "#2A2F3A",
              "accents": ["#C9A227", "#5B7C99", "#4E8B7C", "#9C9C94",
                          "#B0524D", "#7C88A6", "#6E9887", "#A68A5B"]},
    "light": {"bg": "#F4F3EF", "fg": "#20242B", "grid": "#D8D5CC",
               "accents": ["#9C7A1E", "#3F5D77", "#3E7266", "#7A7A72",
                           "#8F3F3B", "#5E6A88", "#537A6C", "#8A7245"]},
}


def _resolve_font() -> str:
    for name in _FONTS:
        try:
            findfont(FontProperties(family=name), fallback_to_default=False)
            return name
        except Exception:
            continue
    return "monospace"


def get_palette(mode: str = "dark") -> list[str]:
    """Return the 8-color accent palette for ``mode``. Ex: get_palette("dark")."""
    if mode not in _PALETTES:
        raise ValueError(f"mode must be 'dark' or 'light', got {mode!r}")
    return list(_PALETTES[mode]["accents"])


def apply_theme(mode: str = "dark") -> list[str]:
    """Apply the spy-tech rcParams theme; return its palette. Ex: apply_theme("dark")."""
    p = _PALETTES.get(mode)
    if p is None:
        raise ValueError(f"mode must be 'dark' or 'light', got {mode!r}")
    mpl.rcParams.update({
        "figure.facecolor": p["bg"], "axes.facecolor": p["bg"], "savefig.facecolor": p["bg"],
        "text.color": p["fg"], "axes.edgecolor": p["fg"], "axes.labelcolor": p["fg"],
        "xtick.color": p["fg"], "ytick.color": p["fg"],
        "font.family": _resolve_font(), "font.size": 9,
        "axes.titlesize": 10, "axes.titleweight": "bold", "axes.labelsize": 8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": p["grid"], "grid.linestyle": ":", "grid.linewidth": 0.5,
        "xtick.direction": "in", "ytick.direction": "in",
        "lines.linewidth": 1.0, "patch.edgecolor": p["bg"],
        "legend.frameon": True, "legend.fontsize": 7, "legend.facecolor": p["bg"],
        "legend.edgecolor": p["grid"], "legend.framealpha": 0.9,
        "boxplot.whiskerprops.color": p["fg"], "boxplot.capprops.color": p["fg"],
        "boxplot.medianprops.color": p["bg"], "boxplot.flierprops.markeredgecolor": p["fg"],
        "axes.prop_cycle": mpl.cycler(color=p["accents"]),
    })
    return list(p["accents"])


def style_axes(ax, title: str | None = None) -> None:
    """Apply dossier title/label casing conventions to an existing axes."""
    if title:
        ax.set_title(title.upper(), loc="left", pad=10)
    if ax.get_xlabel():
        ax.set_xlabel(ax.get_xlabel().upper())
    if ax.get_ylabel():
        ax.set_ylabel(ax.get_ylabel().upper())


def crosshair(ax, x: float, y: float, size: float = 0.02, color: str = "#C9A227") -> None:
    """Draw a small corner-tick crosshair at data point (x, y). Ex: crosshair(ax, 3, 10.5)."""
    xr, yr = ax.get_xlim(), ax.get_ylim()
    dx, dy = (xr[1] - xr[0]) * size, (yr[1] - yr[0]) * size
    ax.plot([x - dx, x + dx], [y, y], color=color, linewidth=0.8, zorder=5)
    ax.plot([x, x], [y - dy, y + dy], color=color, linewidth=0.8, zorder=5)


def rule(ax, y: float | None = None, x: float | None = None, color: str = "#5B7C99") -> None:
    """Draw a thin dotted reference rule at a fixed x and/or y. Ex: rule(ax, y=0)."""
    if y is not None:
        ax.axhline(y, color=color, linewidth=0.6, linestyle=(0, (4, 3)), zorder=1)
    if x is not None:
        ax.axvline(x, color=color, linewidth=0.6, linestyle=(0, (4, 3)), zorder=1)
