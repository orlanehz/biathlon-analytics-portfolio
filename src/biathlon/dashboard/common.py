from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def sample_json_array(path: Path, limit: int = 50) -> list[dict]:
    docs: list[dict] = []
    decoder = json.JSONDecoder()
    buffer = ""
    pos = 0

    with path.open("r", encoding="utf-8", errors="ignore") as f:
        while len(docs) < limit:
            chunk = f.read(65536)
            if not chunk and not buffer:
                break
            buffer += chunk

            while True:
                while pos < len(buffer) and buffer[pos] in " \r\n\t[,]":
                    if buffer[pos] == "]":
                        return docs
                    pos += 1

                if pos >= len(buffer):
                    break
                if buffer[pos] != "{":
                    pos += 1
                    continue

                try:
                    doc, end = decoder.raw_decode(buffer, pos)
                except json.JSONDecodeError:
                    break

                if isinstance(doc, dict):
                    docs.append(doc)
                    if len(docs) >= limit:
                        return docs
                pos = end

            if pos > 0:
                buffer = buffer[pos:]
                pos = 0
            if not chunk:
                break

    return docs


def build_athlete_races(df: pd.DataFrame) -> pd.DataFrame:
    if "athletes" not in df.columns:
        raise ValueError("La colonne 'athletes' est introuvable dans fact_races.")

    def parse_athletes(value):
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
                return parsed if isinstance(parsed, list) else []
            except json.JSONDecodeError:
                return []
        return []

    df = df.copy()
    df["athletes"] = df["athletes"].apply(parse_athletes)

    base_cols = [c for c in ["eventId", "seasonId", "startTime", "year", "raceId"] if c in df.columns]
    exploded = df[base_cols + ["athletes"]].explode("athletes", ignore_index=True)
    exploded = exploded[exploded["athletes"].apply(lambda x: isinstance(x, dict))]

    athletes = pd.json_normalize(exploded["athletes"].tolist()).add_prefix("athlete_")
    athlete_races = pd.concat([exploded.drop(columns=["athletes"]).reset_index(drop=True), athletes], axis=1)
    athlete_races = athlete_races.loc[:, ~athlete_races.columns.duplicated()]

    if "athlete_rank" in athlete_races.columns:
        athlete_races["rank"] = pd.to_numeric(athlete_races["athlete_rank"], errors="coerce")
    else:
        athlete_races["rank"] = pd.NA

    given = athlete_races.get("athlete_givenName", pd.Series("", index=athlete_races.index, dtype="string"))
    family = athlete_races.get("athlete_familyName", pd.Series("", index=athlete_races.index, dtype="string"))
    athlete_races["athlete_name"] = (
        given.fillna("").astype(str).str.strip() + " " + family.fillna("").astype(str).str.strip()
    ).str.strip().replace("", pd.NA)

    return athlete_races
