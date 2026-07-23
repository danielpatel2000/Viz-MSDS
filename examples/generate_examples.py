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

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_REPO_ROOT, "src"))
import dossier as dz

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


REGIONS = {
    # base sales, $/day growth trend, weekly-seasonality amplitude/phase, cost as a
    # fraction of sales, fixed cost overhead, noise scale
    "North": {"base": 90, "trend": 0.30, "amp": 6, "phase": 0.0, "cost_frac": 0.55, "overhead": 10, "noise": 6},
    "South": {"base": 140, "trend": -0.35, "amp": 10, "phase": 1.5, "cost_frac": 0.70, "overhead": 25, "noise": 9},
    "East": {"base": 70, "trend": 0.85, "amp": 4, "phase": 3.0, "cost_frac": 0.40, "overhead": 5, "noise": 5},
    "West": {"base": 150, "trend": 0.10, "amp": 14, "phase": 4.5, "cost_frac": 0.62, "overhead": 30, "noise": 11},
}


def make_data(seed: int = 7) -> pd.DataFrame:
    """Build a synthetic daily DataFrame with real per-region growth trends,
    weekly seasonality, a seasonal temperature cycle, and sales/cost/signal
    correlations -- rather than every region drawing from one distribution."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", periods=90, freq="D")
    t = np.arange(len(dates))
    frames = []
    for region, p in REGIONS.items():
        sales = (p["base"] + p["trend"] * t
                 + p["amp"] * np.sin(2 * np.pi * t / 7 + p["phase"])
                 + rng.normal(0, p["noise"], len(t)))
        sales = np.clip(sales, 5, None)
        cost = p["cost_frac"] * sales + p["overhead"] + rng.normal(0, p["noise"] * 0.4, len(t))
        cost = np.clip(cost, 1, None)
        frames.append(pd.DataFrame({"date": dates, "region": region, "sales": sales, "cost": cost}))
    df = pd.concat(frames, ignore_index=True)
    df["profit"] = df["sales"] - df["cost"]

    # a common seasonal warming trend across the quarter, plus regional noise
    df["temperature"] = (12 + 10 * np.sin(2 * np.pi * (df["date"].dt.dayofyear) / 365 - np.pi / 2)
                          + rng.normal(0, 2, len(df)))
    # signal tracks each region's profit margin (a real, discoverable correlation)
    margin = (df["profit"] / df["sales"]).to_numpy()
    df["signal"] = 2 * (margin - margin.mean()) / margin.std() + rng.normal(0, 0.4, len(df))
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
