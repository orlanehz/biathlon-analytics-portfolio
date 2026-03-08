from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, f1_score, roc_auc_score

MODEL_PATH = Path("artifacts/model_baseline.pkl")
OUTPUT_PATH = Path("artifacts/metrics/evaluation_latest.json")

from biathlon.models.dataset import build_xy, load_training_data, temporal_train_valid_test_split


def _evaluate_split(model, X: pd.DataFrame, y: pd.Series) -> dict:
    preds = model.predict(X)
    out = {
        "rows": int(len(y)),
        "accuracy": float(accuracy_score(y, preds)),
        "f1": float(f1_score(y, preds, zero_division=0)),
        "classification_report": classification_report(y, preds, zero_division=0),
    }
    if hasattr(model, "predict_proba"):
        probas = model.predict_proba(X)[:, 1]
        out["auc"] = float(roc_auc_score(y, probas))
    return out


def main() -> None:
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Run build-training and training first.")

    df = load_training_data()
    _, valid_df, test_df, split_info = temporal_train_valid_test_split(df)
    X_valid, y_valid = build_xy(valid_df)
    X_test, y_test = build_xy(test_df)
    model = pd.read_pickle(MODEL_PATH)
    valid_metrics = _evaluate_split(model, X_valid, y_valid)
    test_metrics = _evaluate_split(model, X_test, y_test)

    print("Validation:")
    print(valid_metrics["classification_report"])
    print("Test:")
    print(test_metrics["classification_report"])

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_path": str(MODEL_PATH),
        "split": split_info,
        "validation": valid_metrics,
        "test": test_metrics,
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")
    print(f"Evaluation written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
