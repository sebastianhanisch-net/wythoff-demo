"""Eingefrorene Messwerte (`data/wyt_frozen.json`) gegen Neuberechnung. Der volle Vergleich läuft als `python tools/wyt_make_tables.py --check`
(rund 45 s); hier werden die Teile neu gerechnet, die schnell genug sind. Alles ganzzahlig, daher auf jeder Plattform gleich."""

import wyt_beatty as B
import wyt_constants as C
import wyt_frozen as F
import wyt_game as G
import wyt_grundy as GR
import wyt_search as S


def test_aufbau_der_datei():
    d = F.load()
    assert set(d) == {"version", "grid600", "grundy", "rows", "search", "phi"}
    assert [e["n"] for e in d["grundy"]] == list(C.GRUNDY_FROZEN_N)
    assert sorted(map(int, d["search"])) == sorted(C.SEARCH_N_OPTIONS)
    assert [e["row"] for e in d["rows"]["list"]] == list(range(29)) and d["rows"]["window"] == C.ROW_FROZEN_WINDOW
    assert sorted(map(int, d["rows"]["heads"])) == list(range(C.ROW_HEAD_FROZEN_FROM, 29))
    for x, head in ((int(k), v) for k, v in d["rows"]["heads"].items()):
        e = F.row_entry(x)
        assert len(head) == e["y0"] + 2 * e["p"]
    assert d["phi"]["kmax"] == C.PHI_KMAX and sorted(map(int, d["phi"]["first"])) == list(range(1, 13))


def test_gitter_600_neu_gerechnet():
    p = G.p_set_flags(600)
    g = F.load()["grid600"]
    assert g == {"n": 600, "cells": 601**2, "p_count": len(p), "pairs": B.pair_count(600), "equals_beatty": p == B.beatty_set(600)}
    assert (g["cells"], g["p_count"], g["pairs"], g["equals_beatty"]) == (361201, 459, 229, True)


def test_grundy_kennzahlen_neu_gerechnet_bis_600():
    tabelle = GR.grundy_table(600)
    for n in C.GRUNDY_FROZEN_N:
        assert GR.nim_share(tabelle, n) == F.grundy_entry(n), n


def test_grundy_null_genau_auf_p_in_361201_zellen():
    tabelle = GR.grundy_table(600)
    p = G.p_set_flags(600)
    assert sum(1 for a in range(601) for b in range(601) if (tabelle[a][b] == 0) == ((a, b) in p)) == 361201


def test_suche_eingefroren_gleich_neu_gerechnet_bis_40():
    for n in (10, 20, 30, 40):
        res = S.search_all(n, G.p_set_flags(n))
        e = F.search_entry(n)
        for cls in ("P", "N"):
            for o in S.ORDERS:
                v = sorted(res["visited"][cls][o])
                assert e[cls][o] == {"starts": len(v), "sum": sum(v), "median2": v[len(v) // 2] + v[(len(v) - 1) // 2], "max": v[-1]}, (n, cls, o)
                s = F.summary(e[cls][o])
                assert s == S.summarize(v)
            assert e[cls]["reach"]["sum"] == sum(res["reach"][cls]) and e[cls]["reach"]["starts"] == len(res["reach"][cls])


def test_phi_eingefroren_gleich_neu_gerechnet_bis_d_9():
    for d in range(1, 10):
        assert F.load()["phi"]["first"][str(d)] == B.first_deviation(d, 100_000), d


def test_phi_alle_ersten_abweichungen_sind_fibonacci_zahlen():
    erste = F.load()["phi"]["first"]
    assert all(B.is_fibonacci(k) for k in erste.values())
    assert [erste[str(d)] for d in range(1, 13)] == [13, 13, 233, 233, 610, 1597, 4181, 10946, 28657, 196418, 514229, 1346269]
