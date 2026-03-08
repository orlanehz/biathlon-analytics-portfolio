from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def _read_json(path: Path) -> pd.DataFrame:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data:
        return pd.DataFrame()
    return pd.DataFrame(data)


def _sanitize_for_parquet(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    out = df.copy()

    for col in out.columns:
        series = out[col]
        if not pd.api.types.is_object_dtype(series):
            continue

        # Normalize string placeholders like "NaN" (common in Mongo exports).
        normalized = series.apply(
            lambda v: None
            if isinstance(v, str) and v.strip().lower() in {"nan", "none", "null", ""}
            else v
        )
        out[col] = normalized
        series = out[col]

        non_null = series.dropna()
        if non_null.empty:
            continue

        # If the column contains nested values (list/dict), store them as JSON strings.
        has_nested = non_null.apply(lambda v: isinstance(v, (dict, list, tuple, set))).any()
        if has_nested:
            out[col] = series.apply(
                lambda v: json.dumps(v, ensure_ascii=True)
                if isinstance(v, (dict, list, tuple, set))
                else (None if v is None else str(v))
            )
            continue

        numeric = pd.to_numeric(series, errors="coerce")
        ratio = numeric.notna().sum() / len(non_null)
        if ratio >= 0.9:
            out[col] = numeric
        else:
            # Keep mixed non-numeric columns as strings to avoid Arrow conversion errors.
            out[col] = series.apply(lambda v: None if v is None else str(v))

    return out.convert_dtypes()


def main() -> None:
    athletes = _sanitize_for_parquet(_read_json(RAW_DIR / "analysis" / "athletes.json"))
    races = _sanitize_for_parquet(_read_json(RAW_DIR / "results" / "races.json"))
    race_list = _sanitize_for_parquet(_read_json(RAW_DIR / "results" / "races_list.json"))

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    athletes.to_parquet(PROCESSED_DIR / "dim_athlete.parquet", index=False)
    races.to_parquet(PROCESSED_DIR / "fact_races.parquet", index=False)
    race_list.to_parquet(PROCESSED_DIR / "dim_race_list.parquet", index=False)

    print("Written:")
    print("- data/processed/dim_athlete.parquet")
    print("- data/processed/fact_races.parquet")
    print("- data/processed/dim_race_list.parquet")


if __name__ == "__main__":
    main()
