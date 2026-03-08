from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from biathlon.config import get_mongo_config
from biathlon.data.mongo_client import get_client

OUTPUT_PATH = Path("docs/metadata_report.md")
SAMPLE_SIZE = 200


def _safe_db_stats(db) -> dict[str, Any]:
    try:
        return db.command("dbStats")
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def _safe_coll_stats(db, coll_name: str) -> dict[str, Any]:
    try:
        return db.command("collStats", coll_name)
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def _safe_indexes(db, coll_name: str) -> list[dict[str, Any]]:
    try:
        return list(db[coll_name].list_indexes())
    except Exception as exc:  # noqa: BLE001
        return [{"error": str(exc)}]


def _value_type_name(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if isinstance(value, list):
        return "list"
    if isinstance(value, dict):
        return "dict"
    return type(value).__name__


def _collect_field_types(doc: dict[str, Any], field_counter: dict[str, Counter], prefix: str = "") -> None:
    for key, value in doc.items():
        field = f"{prefix}.{key}" if prefix else key
        tname = _value_type_name(value)
        field_counter[field][tname] += 1

        if isinstance(value, dict):
            _collect_field_types(value, field_counter, prefix=field)
        elif isinstance(value, list):
            for item in value[:5]:
                item_type = _value_type_name(item)
                field_counter[f"{field}[]"][item_type] += 1
                if isinstance(item, dict):
                    _collect_field_types(item, field_counter, prefix=f"{field}[]")


def _schema_profile(db, coll_name: str, sample_size: int = SAMPLE_SIZE) -> tuple[int, dict[str, Counter]]:
    field_counter: dict[str, Counter] = defaultdict(Counter)
    sampled = 0
    cursor = db[coll_name].find({}, limit=sample_size)
    for doc in cursor:
        sampled += 1
        _collect_field_types(doc, field_counter)
    return sampled, field_counter


def _fmt_bytes(value: Any) -> str:
    if not isinstance(value, (int, float)):
        return "n/a"
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{value} B"


def _append_db_section(lines: list[str], client, db_name: str) -> None:
    db = client[db_name]
    lines.append(f"## Database `{db_name}`")
    stats = _safe_db_stats(db)
    if "error" in stats:
        lines.append(f"- dbStats error: `{stats['error']}`")
        lines.append("")
        return

    lines.append(f"- Collections: `{stats.get('collections', 'n/a')}`")
    lines.append(f"- Objects: `{stats.get('objects', 'n/a')}`")
    lines.append(f"- Data size: `{_fmt_bytes(stats.get('dataSize'))}`")
    lines.append(f"- Storage size: `{_fmt_bytes(stats.get('storageSize'))}`")
    lines.append("")

    collections = db.list_collection_names()
    if not collections:
        lines.append("_No collections found._")
        lines.append("")
        return

    for coll_name in collections:
        lines.append(f"### Collection `{coll_name}`")
        cstats = _safe_coll_stats(db, coll_name)
        if "error" in cstats:
            lines.append(f"- collStats error: `{cstats['error']}`")
            lines.append("")
            continue

        lines.append(f"- Documents: `{cstats.get('count', 'n/a')}`")
        lines.append(f"- Avg doc size: `{cstats.get('avgObjSize', 'n/a')}`")
        lines.append(f"- Storage: `{_fmt_bytes(cstats.get('storageSize'))}`")
        lines.append(f"- Total index size: `{_fmt_bytes(cstats.get('totalIndexSize'))}`")

        indexes = _safe_indexes(db, coll_name)
        lines.append("- Indexes:")
        for idx in indexes:
            if "error" in idx:
                lines.append(f"  - error: `{idx['error']}`")
                continue
            key_spec = idx.get("key", {})
            idx_name = idx.get("name", "unnamed")
            lines.append(f"  - `{idx_name}`: `{dict(key_spec)}`")

        sampled, field_counter = _schema_profile(db, coll_name)
        lines.append(f"- Schema profile: sampled `{sampled}` documents")
        lines.append("| Field | Observed Types |")
        lines.append("|---|---|")
        for field in sorted(field_counter.keys()):
            types = ", ".join(
                f"{t}:{n}" for t, n in sorted(field_counter[field].items(), key=lambda x: x[0])
            )
            lines.append(f"| `{field}` | `{types}` |")
        lines.append("")


def main() -> None:
    cfg = get_mongo_config()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines: list[str] = []
    lines.append("# MongoDB Metadata Report")
    lines.append("")
    lines.append(f"Generated at: `{now}`")
    lines.append(f"Sample size per collection for schema profile: `{SAMPLE_SIZE}`")
    lines.append("")

    with get_client(cfg.uri) as client:
        _append_db_section(lines, client, cfg.db_analysis)
        _append_db_section(lines, client, cfg.db_results)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Metadata report written: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
