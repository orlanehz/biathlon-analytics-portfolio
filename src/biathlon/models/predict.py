from __future__ import annotations

from pathlib import Path

import pandas as pd

MODEL_PATH = Path("artifacts/model_baseline.pkl")


def predict(df: pd.DataFrame) -> pd.Series:
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Train model first: python -m biathlon.models.train_baseline")
    model = pd.read_pickle(MODEL_PATH)
    return pd.Series(model.predict(df), index=df.index, name="is_top10_pred")
