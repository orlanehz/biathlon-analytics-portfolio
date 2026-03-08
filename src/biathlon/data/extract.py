from __future__ import annotations

import json
from pathlib import Path

from biathlon.config import get_collections_config, get_mongo_config
from biathlon.data.mongo_client import get_client

RAW_DIR = Path("data/raw")


def _dump_collection(db, collection_name: str, output_path: Path, limit: int | None = None) -> int:
    query = db[collection_name].find({})
    if limit:
        query = query.limit(limit)

    records = []
    for doc in query:
        doc["_id"] = str(doc.get("_id"))
        records.append(doc)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(records, ensure_ascii=True, indent=2), encoding="utf-8")
    return len(records)


def main() -> None:
    mongo_cfg = get_mongo_config()
    coll_cfg = get_collections_config()

    with get_client(mongo_cfg.uri) as client:
        db_analysis = client[mongo_cfg.db_analysis]
        db_results = client[mongo_cfg.db_results]

        print("Extracting Analysis collections...")
        for alias, coll_name in coll_cfg.analysis.items():
            count = _dump_collection(
                db_analysis,
                coll_name,
                RAW_DIR / "analysis" / f"{alias}.json",
            )
            print(f"- {coll_name}: {count} rows")

        print("Extracting Results collections...")
        for alias, coll_name in coll_cfg.results.items():
            count = _dump_collection(
                db_results,
                coll_name,
                RAW_DIR / "results" / f"{alias}.json",
            )
            print(f"- {coll_name}: {count} rows")


if __name__ == "__main__":
    main()
