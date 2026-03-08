from __future__ import annotations

import json
from pathlib import Path

RAW_DIR = Path("data/raw")


REQUIRED_FILES = [
    RAW_DIR / "analysis" / "athletes.json",
    RAW_DIR / "analysis" / "season_stats_athletes.json",
    RAW_DIR / "analysis" / "season_scores.json",
    RAW_DIR / "results" / "races.json",
    RAW_DIR / "results" / "races_list.json",
]


def _load(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    print("Running basic data validation...")
    missing = [str(p) for p in REQUIRED_FILES if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing required extracted files: {missing}")

    for path in REQUIRED_FILES:
        rows = _load(path)
        if not isinstance(rows, list):
            raise ValueError(f"Invalid file format in {path}, expected JSON array")
        print(f"- {path}: {len(rows)} rows")

    print("Validation passed.")


if __name__ == "__main__":
    main()
