"""Generate one example figure per dossier chart type from synthetic data.

Run from the repo root:
    python examples/generate_examples.py
Figures are saved as PNGs under examples/output/.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dossier as dz

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def make_data(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", periods=60, freq="D")
    regions = ["North", "South", "East", "West"]
    rows = []
    for d in dates:
        for r in regions:
            rows.append({
                "date": d,
                "region": r,
                "sales": max(0, rng.normal(100 + 10 * regions.index(r), 20)),
                "cost": max(0, rng.normal(60, 12)),
                "temperature": rng.normal(18, 5),
                "signal": rng.normal(0, 1),
            })
    df = pd.DataFrame(rows)
    df["profit"] = df["sales"] - df["cost"]
    return df


def main() -> None:
    os.makedirs(OUTDIR, exist_ok=True)
    df = make_data()
    mode = "dark"

    daily = df.groupby("date", as_index=False)[["sales", "cost", "profit"]].mean()
    fig = dz.plot_line(daily, x="date", y="sales", title="Daily Sales", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "line.png"), dpi=150, bbox_inches="tight")

    fig = dz.plot_area(df, x="date", y="sales", hue="region", title="Sales by Region", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "area.png"), dpi=150, bbox_inches="tight")

    monthly = df.copy()
    month_order = monthly["date"].dt.strftime("%b").drop_duplicates().tolist()
    monthly["month"] = pd.Categorical(monthly["date"].dt.strftime("%b"),
                                       categories=month_order, ordered=True)
    fig = dz.plot_bar(monthly, x="month", y="sales", hue="region", stacked=True,
                       title="Monthly Sales (Stacked)", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "bar_stacked.png"), dpi=150, bbox_inches="tight")

    fig = dz.plot_bar(monthly, x="month", y="sales", hue="region", stacked=False,
                       title="Monthly Sales (Grouped)", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "bar_grouped.png"), dpi=150, bbox_inches="tight")

    fig = dz.plot_scatter(df, x="cost", y="sales", hue="region", title="Sales vs Cost", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "scatter.png"), dpi=150, bbox_inches="tight")

    fig = dz.plot_histogram(df, x="temperature", hue="region", title="Temperature Distribution", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "histogram.png"), dpi=150, bbox_inches="tight")

    fig = dz.plot_box(df, x="region", y="profit", title="Profit by Region", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "box.png"), dpi=150, bbox_inches="tight")

    fig = dz.plot_heatmap(df, title="Correlation Matrix", mode=mode)
    fig.savefig(os.path.join(OUTDIR, "heatmap.png"), dpi=150, bbox_inches="tight")

    print(f"Saved 8 example figures to {OUTDIR}")


if __name__ == "__main__":
    main()
