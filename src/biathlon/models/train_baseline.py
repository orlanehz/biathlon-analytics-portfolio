from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

MODEL_PATH = Path("artifacts/model_baseline.pkl")
METRICS_PATH = Path("artifacts/metrics/baseline_metrics.json")

from biathlon.models.dataset import build_xy, load_training_data, temporal_train_valid_test_split


def _evaluate_split(model: Pipeline, X: pd.DataFrame, y: pd.Series) -> dict:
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
    df = load_training_data()
    train_df, valid_df, test_df, split_info = temporal_train_valid_test_split(df)
    X_train, y_train = build_xy(train_df)
    X_valid, y_valid = build_xy(valid_df)
    X_test, y_test = build_xy(test_df)

    # Drop columns with no observed values in train, then align valid/test.
    keep_cols = X_train.columns[X_train.notna().any()].tolist()
    X_train = X_train[keep_cols]
    X_valid = X_valid.reindex(columns=keep_cols)
    X_test = X_test.reindex(columns=keep_cols)

    numeric_features = X_train.select_dtypes(include=["number"]).columns.tolist()
    categorical_features = [c for c in X_train.columns if c not in numeric_features]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline([("imputer", SimpleImputer(strategy="median"))]),
                numeric_features,
            ),
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("ohe", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical_features,
            ),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocess", preprocessor),
            ("clf", RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1)),
        ]
    )

    model.fit(X_train, y_train)
    valid_metrics = _evaluate_split(model, X_valid, y_valid)
    test_metrics = _evaluate_split(model, X_test, y_test)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(model, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")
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
    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")
    print(f"Metrics written to {METRICS_PATH}")


if __name__ == "__main__":
    main()
