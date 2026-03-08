from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_PATH = Path("data/processed/training_set.parquet")
TARGET_COL = "is_top10"


def load_training_data(path: Path = DATA_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run make build-training first.")

    df = pd.read_parquet(path).copy()
    if TARGET_COL not in df.columns:
        raise ValueError(f"Column '{TARGET_COL}' not found in training_set.")

    df = df.dropna(subset=[TARGET_COL]).copy()
    df[TARGET_COL] = df[TARGET_COL].astype(int)
    return df


def temporal_train_valid_test_split(
    df: pd.DataFrame, year_col: str = "year"
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    if year_col not in df.columns:
        raise ValueError(f"Column '{year_col}' is required for temporal split.")

    work = df.copy()
    work[year_col] = pd.to_numeric(work[year_col], errors="coerce")
    work = work.dropna(subset=[year_col]).copy()
    if work.empty:
        raise ValueError(f"Column '{year_col}' has no valid values for temporal split.")

    years = sorted(work[year_col].astype(int).unique().tolist())
    if len(years) < 3:
        raise ValueError(
            "Temporal train/valid/test split requires at least 3 distinct years in training_set."
        )

    valid_year = years[-2]
    test_year = years[-1]

    train_df = work[work[year_col] < valid_year].copy()
    valid_df = work[work[year_col] == valid_year].copy()
    test_df = work[work[year_col] == test_year].copy()

    if train_df.empty or valid_df.empty or test_df.empty:
        raise ValueError(
            "Temporal split produced an empty partition. Check year distribution in training_set."
        )

    split_info = {
        "year_col": year_col,
        "train_years": sorted(train_df[year_col].astype(int).unique().tolist()),
        "valid_year": int(valid_year),
        "test_year": int(test_year),
        "train_rows": int(len(train_df)),
        "valid_rows": int(len(valid_df)),
        "test_rows": int(len(test_df)),
    }
    return train_df, valid_df, test_df, split_info


def build_xy(
    df: pd.DataFrame, target_col: str = TARGET_COL
) -> tuple[pd.DataFrame, pd.Series]:
    drop_cols = [c for c in [target_col, "rank", "athlete_name", "startTime"] if c in df.columns]
    X = df.drop(columns=drop_cols).copy()

    # Scikit-learn can fail on pandas nullable scalars (pd.NA) in object arrays.
    # Force all missing markers to numpy NaN with plain dtypes.
    X = X.replace({pd.NA: np.nan})
    for col in X.columns:
        X[col] = X[col].map(lambda v: np.nan if v is pd.NA else v)

    X = X.convert_dtypes()
    X = X.astype(object).where(pd.notna(X), np.nan)

    y = df[target_col].astype(int)
    return X, y
