"""Erzeuger der eingefrorenen Messwerte `data/wyt_frozen.json` (teure Raster, die die App nicht live rechnet).

    python tools/wyt_make_tables.py            schreibt data/wyt_frozen.json neu
    python tools/wyt_make_tables.py --check    rechnet neu und vergleicht mit der Datei (Exit 1 bei Abweichung)

Inhalt (alles ganzzahlig, ohne Gleitkomma und ohne Zufall, daher auf jeder Plattform gleich):
  grid600   Haufen <= 600: Zellen, P-Stellungen, Paare, Vorhersage gleich Wahrheit (Marken-Fassung)
  grundy    Zeilen n in GRUNDY_FROZEN_N: Zellen, größter Grundy-Wert, Zellen mit G > a + b, Zellen mit G = a XOR b
  rows      Zeilen 0..28, Spalten 0..299 999: (Vorperiode, Periode), kleinstes und größtes G - y; ab Zeile 13 der Kopf von G - y
  search    je n in SEARCH_N_OPTIONS und Ausgangsklasse: besuchte Stellungen je Zugreihenfolge (Starts, Summe, Median, Maximum), erreichbare (Summe)
  phi       erste Abweichung des auf d Stellen abgeschnittenen phi, d = 1..12, gesucht bis k = 3 000 000
Dauer: wenige Minuten (die Zeilen 0..28 mit 300 000 Spalten sind der längste Teil). Ein Rechenprozess."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(10000)

import wyt_beatty as B  # noqa: E402
import wyt_constants as C  # noqa: E402
import wyt_game as G  # noqa: E402
import wyt_grundy as GR  # noqa: E402
import wyt_rows as R  # noqa: E402
import wyt_search as S  # noqa: E402

OUT = ROOT / "data" / "wyt_frozen.json"


def make_grid600() -> dict:
    n = 600
    p = G.p_set_flags(n)
    pairs = B.pair_count(n)
    return {"n": n, "cells": (n + 1) ** 2, "p_count": len(p), "pairs": pairs, "equals_beatty": p == B.beatty_set(n)}


def make_grundy() -> list[dict]:
    g = GR.grundy_table(max(C.GRUNDY_FROZEN_N))
    return [GR.nim_share(g, n) for n in C.GRUNDY_FROZEN_N]


def make_rows() -> dict:
    window = C.ROW_FROZEN_WINDOW
    rows = R.strip(C.ROW_MAX, window)
    listing = []
    heads = {}
    for x, g in enumerate(rows):
        res = R.row_period(g)
        if res is None:
            raise SystemExit(f"Zeile {x}: im Fenster {window} nicht entschieden")
        y0, p = res
        lo, hi = R.deviation_range(g)
        listing.append({"row": x, "y0": y0, "p": p, "dmin": lo, "dmax": hi})
        if x >= C.ROW_HEAD_FROZEN_FROM:
            heads[str(x)] = [g[y] - y for y in range(min(window, y0 + 2 * p))]
    return {"window": window, "list": listing, "heads": heads}


def make_search() -> dict:
    out = {}
    for n in C.SEARCH_N_OPTIONS:
        p = G.p_set_flags(n)
        res = S.search_all(n, p)
        entry = {}
        for cls in ("P", "N"):
            e = {}
            for o in S.ORDERS:
                v = sorted(res["visited"][cls][o])
                e[o] = {"starts": len(v), "sum": sum(v), "median2": v[len(v) // 2] + v[(len(v) - 1) // 2], "max": v[-1]}
            r = res["reach"][cls]
            e["reach"] = {"starts": len(r), "sum": sum(r), "max": max(r)}
            entry[cls] = e
        out[str(n)] = entry
    return out


def make_phi() -> dict:
    first = {}
    for d in range(C.PHI_D_MIN, C.PHI_D_MAX + 1):
        k = B.first_deviation(d, C.PHI_KMAX)
        first[str(d)] = k
    return {"kmax": C.PHI_KMAX, "first": first}


def build() -> dict:
    t = time.time()
    data = {"version": 1}
    for name, fn in (("grid600", make_grid600), ("grundy", make_grundy), ("search", make_search), ("phi", make_phi), ("rows", make_rows)):
        data[name] = fn()
        print(f"{name}: {time.time() - t:.0f} s", flush=True)
    return data


def dumps(data: dict) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="neu rechnen und mit data/wyt_frozen.json vergleichen")
    args = ap.parse_args()
    data = build()
    text = dumps(data)
    if args.check:
        have = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if have != text:
            print("ABWEICHUNG: data/wyt_frozen.json stimmt nicht mit der Neuberechnung überein")
            return 1
        print("OK: data/wyt_frozen.json stimmt mit der Neuberechnung überein")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"geschrieben: {OUT} ({len(text)} Zeichen)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
