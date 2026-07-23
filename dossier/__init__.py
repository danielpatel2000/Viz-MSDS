"""dossier: a spy-tech minimalist plotting library built on Matplotlib."""
from .theme import apply_theme, crosshair, get_palette, rule
from .plots import (plot_area, plot_bar, plot_box, plot_heatmap,
                     plot_histogram, plot_line, plot_scatter)

__all__ = [
    "apply_theme", "get_palette", "crosshair", "rule",
    "plot_line", "plot_area", "plot_bar", "plot_scatter",
    "plot_histogram", "plot_box", "plot_heatmap",
]

__version__ = "0.1.0"
