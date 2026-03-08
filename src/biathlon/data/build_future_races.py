from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

FACT_RACES_PATH = Path("data/processed/fact_races.parquet")
OUTPUT_PATH = Path("data/processed/future_races.parquet")


def _parse_athletes(value):
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, list) else []
        except json.JSONDecodeError:
            return []
    return []


def _coerce_numeric_from_candidates(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    for col in candidates:
        if col not in df.columns:
            continue
        series = df[col]
        if series.map(lambda v: isinstance(v, dict)).any():
            series = series.map(lambda v: v.get("time") if isinstance(v, dict) else v)
        numeric = pd.to_numeric(series, errors="coerce")
        out = out.fillna(numeric)
    return out


def _future_races_only(df: pd.DataFrame, today_utc: datetime) -> pd.DataFrame:
    # TODO: switch from date-based filtering to strict datetime (startTime > now UTC).
    if "startTime" not in df.columns:
        return df.iloc[0:0].copy()

    parsed = pd.to_datetime(df["startTime"], errors="coerce", utc=True)
    return df[parsed.dt.date > today_utc.date()].copy()


def build_future_races(df: pd.DataFrame, today_utc: datetime) -> pd.DataFrame:
    if "athletes" not in df.columns:
        raise ValueError("Missing 'athletes' column in fact_races.")

    future_df = _future_races_only(df, today_utc=today_utc)
    if future_df.empty:
        return pd.DataFrame(
            columns=[
                "raceId",
                "eventId",
                "seasonId",
                "year",
                "startTime",
                "catId",
                "disciplineId",
                "athlete_ibuid",
                "athlete_name",
                "athlete_nation",
                "rank",
                "shots",
                "hits",
                "penaltytime",
                "skitime",
            ]
        )

    base_cols = [c for c in ["raceId", "eventId", "seasonId", "year", "startTime", "catId", "disciplineId"] if c in future_df.columns]
    work = future_df[base_cols + ["athletes"]].copy()
    work["athletes"] = work["athletes"].apply(_parse_athletes)

    exploded = work.explode("athletes", ignore_index=True)
    exploded = exploded[exploded["athletes"].apply(lambda x: isinstance(x, dict))]

    athletes = pd.json_normalize(exploded["athletes"].tolist()).add_prefix("athlete_")
    out = pd.concat([exploded.drop(columns=["athletes"]).reset_index(drop=True), athletes], axis=1)
    out = out.loc[:, ~out.columns.duplicated()]

    out["rank"] = _coerce_numeric_from_candidates(out, ["athlete_rank"])
    out["shots"] = _coerce_numeric_from_candidates(out, ["athlete_shots"])
    out["hits"] = _coerce_numeric_from_candidates(out, ["athlete_hits"])
    out["penaltytime"] = _coerce_numeric_from_candidates(
        out,
        ["athlete_penaltytime.time", "athlete_penaltyTime.time", "athlete_penaltytime", "athlete_penaltyTime"],
    )
    out["skitime"] = _coerce_numeric_from_candidates(
        out,
        ["athlete_skitime.time", "athlete_skiTime.time", "athlete_skitime", "athlete_skiTime", "athlete_time"],
    )

    given = out.get("athlete_givenName", pd.Series("", index=out.index, dtype="string"))
    family = out.get("athlete_familyName", pd.Series("", index=out.index, dtype="string"))
    out["athlete_name"] = (given.fillna("") + " " + family.fillna("")).str.strip().replace("", pd.NA)

    selected_cols = [
        c
        for c in [
            "raceId",
            "eventId",
            "seasonId",
            "year",
            "startTime",
            "catId",
            "disciplineId",
            "athlete_ibuid",
            "athlete_name",
            "athlete_nation",
            "rank",
            "shots",
            "hits",
            "penaltytime",
            "skitime",
        ]
        if c in out.columns
    ]
    out = out[selected_cols].copy()
    if "year" in out.columns:
        out["year"] = pd.to_numeric(out["year"], errors="coerce")
    return out


def main() -> None:
    if not FACT_RACES_PATH.exists():
        raise FileNotFoundError(f"Missing {FACT_RACES_PATH}. Run make build-marts first.")

    today_utc = datetime.now(timezone.utc)
    df = pd.read_parquet(FACT_RACES_PATH)
    candidates = build_future_races(df, today_utc=today_utc)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    candidates.to_parquet(OUTPUT_PATH, index=False)

    print(f"Future races written: {OUTPUT_PATH}")
    print(f"Reference UTC date: {today_utc.date().isoformat()}")
    print(f"Rows: {len(candidates)} | Cols: {len(candidates.columns)}")


if __name__ == "__main__":
    main()
