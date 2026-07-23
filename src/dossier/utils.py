"""Validation and column-inference helpers shared by dossier plot functions."""
from __future__ import annotations
import pandas as pd


def require_columns(df: pd.DataFrame, *cols: str | None) -> None:
    """Raise ValueError if any named column is missing from ``df``."""
    missing = [c for c in cols if c is not None and c not in df.columns]
    if missing:
        raise ValueError(f"Column(s) not found in DataFrame: {missing}")


def require_numeric(df: pd.DataFrame, *cols: str | None) -> None:
    """Raise ValueError if any named column is not numeric."""
    for c in cols:
        if c is not None and not pd.api.types.is_numeric_dtype(df[c]):
            raise ValueError(f"Column {c!r} must be numeric, got dtype {df[c].dtype}")


def numeric_columns(df: pd.DataFrame) -> list[str]:
    return list(df.select_dtypes("number").columns)


def categorical_columns(df: pd.DataFrame) -> list[str]:
    return list(df.select_dtypes(exclude="number").columns)


def infer_xy(df: pd.DataFrame, x: str | None, y: str | None,
             need_cat_x: bool = False) -> tuple[str, str]:
    """Fill in unset x/y from df's columns and dtypes, then validate both exist."""
    nums, cats = numeric_columns(df), categorical_columns(df)
    if x is None:
        pool = cats if (need_cat_x and cats) else list(df.columns)
        if not pool:
            raise ValueError("Could not infer x: DataFrame has no usable columns")
        x = pool[0]
    if y is None:
        candidates = [c for c in nums if c != x]
        if not candidates:
            raise ValueError("Could not infer y: no numeric column distinct from x")
        y = candidates[0]
    require_columns(df, x, y)
    return x, y
