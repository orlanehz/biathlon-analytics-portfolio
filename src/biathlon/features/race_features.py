from __future__ import annotations

import pandas as pd


def build_basic_race_features(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    out = df.copy()
    for col in ["rank", "points", "time", "season"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")

    if "rank" in out.columns:
        out["is_top10"] = (out["rank"] <= 10).astype("Int64")
        out["is_podium"] = (out["rank"] <= 3).astype("Int64")

    return out
