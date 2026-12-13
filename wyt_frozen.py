"""Lader der eingefrorenen Messwerte (`data/wyt_frozen.json`, erzeugt von `tools/wyt_make_tables.py`)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_PATH = Path(__file__).resolve().parent / "data" / "wyt_frozen.json"


@lru_cache(maxsize=1)
def load() -> dict:
    """Der gesamte eingefrorene Datensatz (einmal je Prozess gelesen)."""
    return json.loads(_PATH.read_text(encoding="utf-8"))


def row_entry(row: int) -> dict:
    """Eingefrorene Messung der Zeile (Vorperiode, Periode, kleinstes und größtes G - y) im Fenster 300 000."""
    return load()["rows"]["list"][row]


def row_head(row: int) -> list[int] | None:
    """Kopf der Folge G - y der Zeile (nur ab Zeile 13), sonst None."""
    return load()["rows"]["heads"].get(str(row))


def grundy_entry(n: int) -> dict:
    """Eingefrorene Kennzahlen der Grundy-Tabelle für Haufen <= n (n aus GRUNDY_FROZEN_N)."""
    return next(e for e in load()["grundy"] if e["n"] == n)


def search_entry(n: int) -> dict:
    """Eingefrorene Suchkosten für alle Starts mit Haufen <= n (n aus SEARCH_N_OPTIONS)."""
    return load()["search"][str(n)]


def summary(entry: dict) -> dict:
    """Starts, Mittel, Median, Maximum aus dem eingefrorenen Eintrag einer Reihenfolge."""
    return {"starts": entry["starts"], "mean": entry["sum"] / entry["starts"], "median": entry["median2"] / 2, "max": entry["max"]}
