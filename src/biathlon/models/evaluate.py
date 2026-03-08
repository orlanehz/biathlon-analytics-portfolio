from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from biathlon.features.race_features import build_basic_race_features

DATA_PATH = Path("data/processed/fact_races.parquet")
MODEL_PATH = Path("artifacts/model_baseline.pkl")


def main() -> None:
    if not DATA_PATH.exists() or not MODEL_PATH.exists():
        raise FileNotFoundError("Run training first: python -m biathlon.models.train_baseline")

    df = pd.read_parquet(DATA_PATH)
    df = build_basic_race_features(df)

    y = df["is_top10"].fillna(0).astype(int)
    X = df.drop(columns=[c for c in ["is_top10", "is_podium"] if c in df.columns])

    model = pd.read_pickle(MODEL_PATH)
    preds = model.predict(X)

    print(f"Accuracy: {accuracy_score(y, preds):.4f}")
    print(f"F1: {f1_score(y, preds):.4f}")


if __name__ == "__main__":
    main()
