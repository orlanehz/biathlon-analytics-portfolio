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


def main() -> None:
    athletes = _read_json(RAW_DIR / "analysis" / "athletes.json")
    races = _read_json(RAW_DIR / "results" / "races.json")
    race_list = _read_json(RAW_DIR / "results" / "races_list.json")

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
