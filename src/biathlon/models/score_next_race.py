from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_PATH = Path("artifacts/model_baseline.pkl")
TRAINING_SET_PATH = Path("data/processed/training_set.parquet")
DEFAULT_OUTPUT = Path("artifacts/predictions/next_race_scored.parquet")
DROP_COLS = ["is_top10", "rank", "athlete_name", "startTime"]


def _read_table(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".parquet":
        return pd.read_parquet(path)
    if suffix == ".csv":
        return pd.read_csv(path)
    raise ValueError(f"Unsupported input format: {suffix}. Use .parquet or .csv")


def _write_table(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()
    if suffix == ".parquet":
        df.to_parquet(path, index=False)
        return
    if suffix == ".csv":
        df.to_csv(path, index=False)
        return
    raise ValueError(f"Unsupported output format: {suffix}. Use .parquet or .csv")


def _feature_columns_from_training(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"Training set not found: {path}. Run make build-training first.")

    train_df = pd.read_parquet(path)
    return [c for c in train_df.columns if c not in DROP_COLS]


def _prepare_features(df: pd.DataFrame, expected_cols: list[str]) -> pd.DataFrame:
    X = df.copy()
    for col in DROP_COLS:
        if col in X.columns:
            X = X.drop(columns=[col])

    for col in expected_cols:
        if col not in X.columns:
            X[col] = np.nan

    X = X.reindex(columns=expected_cols)
    X = X.replace({pd.NA: np.nan})
    X = X.astype(object).where(pd.notna(X), np.nan)
    return X


def main() -> None:
    parser = argparse.ArgumentParser(description="Score next-race candidates with trained baseline model")
    parser.add_argument("--input", required=True, help="Input table (.parquet or .csv)")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output table (.parquet or .csv)")
    parser.add_argument(
        "--training-set",
        default=str(TRAINING_SET_PATH),
        help="Training set path used to align feature columns",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    training_set_path = Path(args.training_set)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}. Run make train first.")
    if not input_path.exists():
        raise FileNotFoundError(f"Input not found: {input_path}")

    model = pd.read_pickle(MODEL_PATH)
    source = _read_table(input_path)

    expected_cols = _feature_columns_from_training(training_set_path)
    X = _prepare_features(source, expected_cols)

    scored = source.copy()
    scored["is_top10_pred"] = model.predict(X)
    if hasattr(model, "predict_proba"):
        scored["proba_top10"] = model.predict_proba(X)[:, 1]
        scored = scored.sort_values("proba_top10", ascending=False)

    _write_table(scored, output_path)
    print(f"Scored rows: {len(scored)}")
    print(f"Output written: {output_path}")


if __name__ == "__main__":
    main()
