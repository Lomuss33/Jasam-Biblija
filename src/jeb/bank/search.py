"""Bounded read-only search over the current committed bank records."""

from __future__ import annotations

import unicodedata
from pathlib import Path

from jeb.core import require

from .storage import read_managed
from .validation import safe_path


def _fold_text(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value).replace("đ", "d").replace("Đ", "D")
    stripped = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", stripped).casefold()


def _data_strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        parts: list[str] = []
        for item in value.values():
            parts.extend(_data_strings(item))
        return parts
    if isinstance(value, list):
        parts = []
        for item in value:
            parts.extend(_data_strings(item))
        return parts
    return []


def search(root: Path, query: str, limit: int = 100) -> dict:
    root = safe_path(root)
    require(isinstance(query, str), "Search query must be a string")
    query = query.strip()
    require(query, "Search query must not be blank")
    require(len(query) <= 500, "Search query exceeds 500 characters")
    require(
        not isinstance(limit, bool) and isinstance(limit, int) and 1 <= limit <= 500,
        "Search limit must be an integer between 1 and 500",
    )
    folded = _fold_text(query)
    state = read_managed(root)
    results = []
    for identity in sorted(state["records"]):
        record = state["records"][identity]
        data = record["data"]
        fields = {
            "title": record["title"],
            "kind": record["kind"],
            "processing_state": record["processing_state"],
            "data": " ".join(_data_strings(data)),
            "body": state["bodies"].get(identity, ""),
        }
        matches = [name for name, value in fields.items() if folded in _fold_text(value)]
        if matches:
            results.append(
                {
                    "id": identity,
                    "revision_id": record["revision_id"],
                    "kind": record["kind"],
                    "title": record["title"],
                    "matches": matches,
                }
            )
            if len(results) >= limit:
                break
    return {"query": query, "results": results, "approvals_created": 0}
