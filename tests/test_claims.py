"""Jede Zahl aus README und Verdikten wird hier nachgerechnet (DEMO-PLAYBOOK §4, §11a). Teure Raster kommen aus `data/wyt_frozen.json`
(Erzeuger `tools/wyt_make_tables.py --check`), kleine werden live neu gerechnet. Alles ganzzahlig oder aus ganzen Zahlen gebildet:
exakter Vergleich ist auf jeder Plattform erlaubt (kein libm, kein Zufall). Die README-Zeichenketten werden gegen den README-Text gehalten,
damit Text und Messung nicht auseinanderlaufen."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

import wyt_beatty as B
import wyt_constants as C
import wyt_evaluation as ev
import wyt_frozen as F
import wyt_game as G
import wyt_grundy as GR
import wyt_rows as R
import wyt_search as S
import wyt_variants as V

ROOT = Path(__file__).resolve().parent.parent
README = re.sub(r"\s+", " ", (ROOT / "README.md").read_text(encoding="utf-8"))


def _in_readme(*teile):
    fehlt = [t for t in teile if t not in README]
    assert not fehlt, f"nicht in der README: {fehlt}"


# ---------------------------------------------------------------- Ausgang und Beatty
def test_befund_ausgang_gleich_beatty():
    for n, p_count, pairs in ((40, 31, 15), (60, 47, 23), (120, 93, 46), (600, 459, 229)):
        res = ev.grid_result(n) if n <= C.E1_N_MAX else None
        p = G.p_set_flags(n)
        assert p == B.beatty_set(n) and len(p) == p_count == 1 + 2 * pairs == 1 + 2 * B.pair_count(n)
        if res is not None:
            assert res.equal and len(res.p) == p_count and res.pairs == pairs
    assert G.p_set(60) == G.p_set_flags(60) and len(G.p_set(60)) == 47
    assert 601**2 == 361201
    _in_readme("361 201 Zellen, 459 P-Stellungen = 1 + 2·229", "Haufen ≤ 60: 47 P-Stellungen", "Haufen ≤ 120: 46 Paare")


def test_befund_verdikt_beispiel_3_5_bei_n_40():
    g = ev.grid_result(40)
    kind, text = ev.verdict_outcome(40, 3, 5, len(list(G.options(3, 5))), G.winning_moves(3, 5, g.p), len(g.p), g.pairs, g.equal)
    assert kind == "success" and "(3, 5) ist P: keine der 11 Optionen ist P." in text and "31 P-Stellungen = 1 + 2·15" in text


def test_befund_abgeschnittenes_phi():
    erste = [B.first_deviation(d, 12000) for d in range(1, 9)]
    assert erste == [13, 13, 233, 233, 610, 1597, 4181, 10946]
    assert F.load()["phi"]["first"] == {str(d): k for d, k in zip(range(1, 13), [13, 13, 233, 233, 610, 1597, 4181, 10946, 28657, 196418, 514229, 1346269])}
    assert all(B.is_fibonacci(k) for k in F.load()["phi"]["first"].values())
    _in_readme("k = 13 (d = 1, 2), 233 (3, 4), 610 (5), 1 597 (6), 4 181 (7), 10 946 (8), 28 657 (9), 196 418 (10), 514 229 (11), 1 346 269 (12)")


# ---------------------------------------------------------------- Grundy und Nim-Summe
NIM = {20: (65, 441, 31), 40: (153, 1681, 62), 80: (347, 6561, 123), 160: (717, 25921, 240), 260: (1259, 68121, 401), 400: (2037, 160801, 609), 600: (3131, 361201, 910)}


def test_befund_nim_anteile_und_wachstum(grundy260):
    for n, (xor, cells, biggest) in NIM.items():
        e = F.grundy_entry(n)
        assert (e["xor_cells"], e["cells"], e["max_g"], e["over_sum"]) == (xor, cells, biggest, 0), n
        assert cells == (n + 1) ** 2
        if n <= 260:
            assert GR.nim_share(grundy260, n) == e
        share = f"{ev.de(100 * xor / cells, 2)} %"
        _in_readme(f"{n}: {ev.zahl(xor)} von {ev.zahl(cells)} ({share})" if n != 20 else f"n = 20: {xor} von {cells} ({share})")
    shares = [100 * x / c for x, c, _ in NIM.values()]
    assert all(a > b for a, b in zip(shares, shares[1:])), "Anteil sinkt in den gemessenen n"
    ratios = [m / n for n, (_, _, m) in NIM.items()]
    assert round(min(ratios), 3) == 1.500 and round(max(ratios), 3) == 1.550
    _in_readme("31 (n = 20), 62 (40), 123 (80), 240 (160), 401 (260), 609 (400), 910 (600), also 1,500 bis 1,550 mal n", "G > a + b in 0 Zellen")


def test_befund_ohne_diagonalzug_100_prozent_und_zeile_0():
    ctl = ev.nim_control()
    assert ctl == {"n": 60, "cells": 3721, "xor_cells": 3721}
    assert ev.nim_result(40)["row0_ok"]
    _in_readme("Ohne Diagonalzug sind es 100 % (Haufen ≤ 60)")


def test_befund_verdikt_nim_bei_n_40():
    kind, text = ev.verdict_nim(ev.nim_result(40), ev.nim_control(), ev.xor_series())
    assert kind == "info"
    assert "Genau 153 von 1 681 Zellen (9,10 %, Haufen ≤ 40)" in text and "3 721 von 3 721 (100 %)" in text
    assert "(1, 2) ist P (G = 0), die Nim-Summe 1 XOR 2 ist 3" in text and "der Anteil nimmt in diesen n ab" in text
    assert (1 ^ 2) == 3 and GR.grundy_table(2)[1][2] == 0


# ---------------------------------------------------------------- Zeilen
ZEILEN = [(0, 1), (0, 3), (0, 3), (8, 6), (9, 12), (27, 24), (37, 12), (92, 24), (102, 24), (127, 24), (224, 24), (277, 48), (347, 48), (382, 96), (613, 96), (693, 96),
          (771, 192), (865, 192), (919, 384), (1032, 384), (1165, 384), (1252, 768), (1293, 768), (1373, 768), (1732, 768), (2208, 768), (2314, 768), (2608, 768), (2889, 768)]


def test_befund_zeilenperioden_fenster_300000():
    assert [(e["y0"], e["p"]) for e in F.load()["rows"]["list"]] == ZEILEN and F.load()["rows"]["window"] == 300_000
    teile = ", ".join(f"({ev.zahl(y0)}, {p})" for y0, p in ZEILEN)
    _in_readme(f"(Vorperiode, Periode) = {teile}")


def test_befund_zeile_12_fenster_260_und_4000():
    live = ev.row_live(12, 260)
    assert live["period"] is None
    kind, text = ev.verdict_rows(12, 260, live["period"], F.row_entry(12))
    assert kind == "warning" and "nicht entschieden im Fenster 260" in text and "(Vorperiode 347, Periode 48)" in text and "das heißt nicht: aperiodisch" in text
    live = ev.row_live(12, 4000)
    assert live["period"] == (347, 48)
    kind, text = ev.verdict_rows(12, 4000, live["period"], F.row_entry(12))
    assert kind == "success" and "(Vorperiode 347, Periode 48)" in text and "von 347 bis 3 951" in text
    _in_readme("Zeile 12 im Fenster 260: nicht entschieden")


def test_befund_alte_regel_irrt_bei_zeile_6_fenster_76():
    from test_rows import alte_regel

    z = R.strip(6, 76)[6]
    assert alte_regel(z) == (73, 1) and R.row_period(z) in (None, (37, 12))
    _in_readme("(73, 1) statt (37, 12)")


def test_befund_fensterzahlen_der_readme():
    fenster = list(range(10, 301)) + list(range(301, 1601, 11)) + [1600]
    assert len(fenster) == 411
    _in_readme("13 Zeilen × 411 Fenstern", "Für die Zeilen 21 bis 28 (Periode 768) ist im ganzen Reglerbereich (Fenster 100 bis 4 000) kein Fenster entschieden","mit allen Reglerfenstern 100 bis 4 000 in Zehnerschritten")


# ---------------------------------------------------------------- Suche
SUCHE = {  # n: {Klasse: (Starts, Mittel groß, Mittel klein, Mittel erreichbar)}
    10: {"P": (5, 20.0, 22.0, 22.0), "N": (61, 9.6, 26.2, 26.3)},
    20: {"P": (9, 69.2, 74.7, 74.7), "N": (222, 28.6, 84.6, 84.7)},
    30: {"P": (12, 125.2, 134.9, 134.9), "N": (484, 59.1, 176.9, 177.0)},
    40: {"P": (16, 226.6, 244.1, 244.1), "N": (845, 100.3, 302.0, 302.1)},
    60: {"P": (24, 514.5, 552.0, 552.0), "N": (1867, 215.7, 652.1, 652.3)},
}


@pytest.mark.parametrize("n", sorted(SUCHE))
def test_befund_suche_mittel(n):
    tbl = ev.search_tables(n)
    assert tbl["P"]["frozen"] == tbl["N"]["frozen"] == (n > C.SEARCH_LIVE_MAX)
    for cls, (starts, gross, klein, reach) in SUCHE[n].items():
        assert tbl[cls]["gross"]["starts"] == tbl[cls]["klein"]["starts"] == tbl[cls]["reach"]["starts"] == starts
        assert (round(tbl[cls]["gross"]["mean"], 1), round(tbl[cls]["klein"]["mean"], 1), round(tbl[cls]["reach"]["mean"], 1)) == (gross, klein, reach), (n, cls)


def test_befund_suche_readme_zahlen_und_verhaeltnisse():
    _in_readme("n = 20: N-Starts 28,6 (große Züge zuerst) gegen 84,6 (kleine Züge zuerst), alle erreichbaren 84,7; P-Starts 69,2 gegen 74,7 (alle erreichbaren 74,7)",
               "n = 40: N 100,3 gegen 302,0 (302,1), P 226,6 gegen 244,1 (244,1)", "n = 60: N 215,7 gegen 652,1 (652,3), P 514,5 gegen 552,0 (552,0)")
    for n in (20, 30, 40, 60):
        t = ev.search_tables(n)
        assert round(t["P"]["reach"]["mean"] / t["P"]["gross"]["mean"], 2) in (1.07, 1.08), n
        assert 2.9 < t["N"]["reach"]["mean"] / t["N"]["gross"]["mean"] < 3.1, n
        assert abs(t["N"]["reach"]["mean"] / t["N"]["klein"]["mean"] - 1) < 0.005, n
    _in_readme("1,07 bis 1,08 bei n = 20 bis 60")


def test_befund_suche_mediane_bei_gerader_startzahl():
    assert ev.search_tables(40)["P"]["gross"]["median"] == 167.0 and ev.search_tables(60)["P"]["gross"]["median"] == 382.0
    assert ev.search_tables(20)["P"]["gross"]["median"] == 50.0 and ev.search_tables(60)["N"]["gross"]["median"] == 110.0
    _in_readme("167,0 und 382,0")


def test_befund_suche_einzelstart_20_20():
    single = ev.single_search(20, 20)
    assert single["visited"] == {"gross": 2, "klein": 231} and single["reach"] == 231 and single["outcome"] == "N" and single["formula"] == "N"
    _in_readme("Einzelstart (20, 20): 2 gegen 231 besuchte Stellungen")


def test_befund_verdikt_suche_bei_n_20():
    t = ev.search_tables(20)
    kind, text = ev.verdict_search(20, t, ev.single_search(20, 20), (20, 20))
    assert kind == "info"
    assert "Mittel über alle 222 N-Starts bis Haufen 20: 28,6 besuchte Stellungen mit „große Züge zuerst“, 84,6 mit „kleine Züge zuerst“ (alle erreichbaren: 84,7)" in text
    assert "bei den 9 P-Starts 69,2 gegen 74,7 (alle erreichbaren: 74,7)" in text and "2 gegen 231 besuchte Stellungen (erreichbar 231; Ausgang N)" in text


# ---------------------------------------------------------------- Varianten
VAR_C = {0: (301, 1), 1: (201, 2), 2: (201, 2), 3: (188, 3), 4: (180, 4), 5: (172, 4), 10: (163, 7), 20: (156, 13)}


def test_befund_variante_c():
    for c, (n_p, both) in VAR_C.items():
        r = ev.variant_c(300, c)
        assert (r["n_p"], r["both"], r["equal"]) == (n_p, both, False), c
    classic = ev.variant_c(300, 300)
    assert (classic["n_p"], classic["both"], classic["equal"]) == (115, 115, True)
    assert V.p_set_c(300, 0) == {(a, a) for a in range(301)}
    _in_readme("c = 0: 301 / 1 (P = Diagonale); c = 1: 201 / 2; c = 2: 201 / 2 (dieselbe Menge wie c = 1); c = 3: 188 / 3; c = 4: 180 / 4; c = 5: 172 / 4; c = 10: 163 / 7; c = 20: 156 / 13; klassisch: 115 / 115")


def test_befund_variante_c_nachbarn_c1_gleich_c2_sonst_verschieden():
    mengen = [V.p_set_c(300, c) for c in range(0, 22)]
    gleich = [c for c in range(21) if mengen[c] == mengen[c + 1]]
    assert gleich == [1]
    _in_readme("alle anderen benachbarten c von 0 bis 21 unterscheiden sich")


def test_befund_variante_c_gleich_klassisch_erst_bei_c_59_im_gitter_60():
    assert [c for c in range(0, 62) if V.p_set_c(60, c) == B.beatty_set(60)][0] == 59
    assert V.p_set_c(60, 58) != B.beatty_set(60) and V.p_set_c(60, 59) == B.beatty_set(60)
    _in_readme("bei Haufen ≤ 60 ist die P-Menge erst ab c = 59 gleich der klassischen")


def test_befund_variante_c_im_regler_bereich_nie_gleich_klassisch():
    for n in (60, 100, 150, 200, 300):
        for c in range(C.C_MIN, C.C_MAX + 1):
            assert not V.p_set_c(n, c) == B.beatty_set(n), (n, c)


def test_befund_fraenkel():
    erwartet = {1: 39, 2: 30, 3: 24, 4: 20, 5: 17}
    for alpha, n_p in erwartet.items():
        r = ev.variant_alpha(alpha)
        assert r["n"] == 100 and r["n_p"] == n_p and r["pred_equal"], alpha
        assert r["classic_equal"] == (alpha == 1)
        assert r["both"] == (39 if alpha == 1 else 1)
    _in_readme("α = 1: 39 (klassisch); α = 2: 30; α = 3: 24; α = 4: 20; α = 5: 17")


def test_befund_verdikte_der_varianten():
    kind, text = ev.verdict_variant_c(ev.variant_c(300, 10))
    assert kind == "info" and "Mit Diagonalzug nur bis c = 10 sind 7 von 163 P-Stellungen (a ≤ b, Haufen ≤ 300)" in text and "klassisch: 115 Stellungen" in text
    kind, text = ev.verdict_variant_alpha(ev.variant_alpha(2))
    assert "α = 2 (Haufen ≤ 100): 30 P-Stellungen (a ≤ b)" in text and "alle gleich (A_m, A_m + 2·m)" in text
    kind, text = ev.verdict_variant_alpha(ev.variant_alpha(1))
    assert "dieselben wie im klassischen Spiel" in text and "39 P-Stellungen" in text


# ---------------------------------------------------------------- Testzahl
def test_testzahl_der_readme_stimmt_mit_der_suite_ueberein():
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(ROOT / "tests")], capture_output=True, text=True, cwd=ROOT, stdin=subprocess.DEVNULL).stdout
    m = re.search(r"(\d+) tests? collected", out)
    assert m, out[-300:]
    _in_readme(f"{m.group(1)} Tests.")
