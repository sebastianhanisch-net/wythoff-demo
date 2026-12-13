"""Orakel-Test wythoff-demo / wythoff: Kernroutinen gegen unabhängige Rechenwege (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK).

Wahrheit zuerst: der Ausgang jeder Stellung kommt aus der Rückwärtsinduktion mit EXPLIZITER Optionenliste (`wyt_game.p_set`), ohne mex, XOR und Beatty-Formel;
der Grundy-Wert zusätzlich über das Produkt mit einem Nim-Haufen (kein mex). Erst danach werden die schnelle Fassung (Marken), die Beatty-Formel,
die mex-Tabelle, die Zeilenstreifen, die Suche und die Regelvarianten dagegen geprüft. Die Referenzen hier sind unabhängig vom Kern geschrieben
(eigene Optionenzählung, `decimal` statt ganzzahliger Wurzel, Aufzählung statt Marken)."""

from decimal import Decimal, getcontext

import pytest

import wyt_beatty as B
import wyt_game as G
import wyt_grundy as GR
import wyt_rows as R
import wyt_search as S
import wyt_variants as V


def _orakel_optionen(a, b):
    """Unabhängige Optionenliste: alle (x, y) mit x <= a, y <= b, die durch genau einen erlaubten Zug erreichbar sind."""
    out = set()
    for x in range(a + 1):
        for y in range(b + 1):
            if (x, y) == (a, b):
                continue
            da, db = a - x, b - y
            if da == 0 or db == 0 or da == db:
                out.add((x, y))
    return out


def test_optionen_gleich_unabhaengiger_aufzaehlung():
    for a in range(10):
        for b in range(10):
            assert set(G.options(a, b)) == _orakel_optionen(a, b)


def test_marken_fassung_gleich_optionenliste_bis_60(p60):
    assert G.p_set_flags(60) == p60
    assert len(p60) == 47


def test_beatty_gleich_wahrheit_bis_120():
    p = G.p_set(120)
    assert p == B.beatty_set(120)
    assert len(p) == 1 + 2 * 46


def test_beatty_gleich_marken_wahrheit_bis_600():
    p = G.p_set_flags(600)
    assert p == B.beatty_set(600)
    assert len(p) == 459 == 1 + 2 * 229 and B.pair_count(600) == 229


def test_ganzzahlige_wurzel_gleich_decimal():
    getcontext().prec = 60
    phi = (1 + Decimal(5).sqrt()) / 2
    for k in range(1, 3001):
        assert int(k * phi) == B.floor_phi(k)
        assert int(k * phi * phi) == B.floor_phi(k) + k


def test_mex_paare_gleich_formel():
    assert B.mex_pairs(1500) == B.beatty_pairs(1500)


def test_jede_zahl_genau_einmal_als_a_oder_b():
    n = 20000
    anzahl = [0] * (n + 1)
    for a, b in B.beatty_pairs(n):
        for v in (a, b):
            if v <= n:
                anzahl[v] += 1
    assert all(anzahl[v] == 1 for v in range(1, n + 1))


def test_double_phi_weicht_bis_drei_millionen_nicht_ab():
    phi = (1 + 5**0.5) / 2
    assert all(int(k * phi) == B.floor_phi(k) for k in range(1, 3_000_001))


def test_produkt_wahrheit_gleich_mex_tabelle():
    produkt = GR.grundy_by_product(20)
    tabelle = GR.grundy_table(20)
    assert all(produkt[(a, b)] == tabelle[a][b] for a in range(21) for b in range(21))


def test_grundy_null_genau_auf_p(grundy260):
    p = G.p_set_flags(260)
    assert all((grundy260[a][b] == 0) == ((a, b) in p) for a in range(261) for b in range(261))


def test_tabelle_ohne_diagonale_ist_nim():
    g = GR.grundy_table(40, diag=False)
    assert all(g[a][b] == (a ^ b) for a in range(41) for b in range(41))
    assert GR.grundy_table(40) != g


def test_streifen_gleich_tabelle_bis_zeile_28():
    streifen = R.strip(28, 150)
    tabelle = GR.grundy_table(150)
    assert all(streifen[x][y] == tabelle[x][y] for x in range(29) for y in range(150))


def test_suche_gleich_wahrheit_bis_haufen_20_beide_reihenfolgen():
    p = G.p_set(20)
    for a in range(21):
        for b in range(21):
            wahr = "P" if (a, b) in p else "N"
            for o in S.ORDERS:
                assert S.search(a, b, o)[0] == wahr, (a, b, o)
                assert S.search(a, b, o)[1] <= S.reachable(a, b)


def test_formelausgang_gleich_wahrheit_bis_haufen_120():
    p = G.p_set(120)
    assert all(B.formula_outcome(a, b) == ("P" if (a, b) in p else "N") for a in range(121) for b in range(121))


@pytest.mark.parametrize("c", [0, 1, 2, 3, 5, 10])
def test_variante_c_schnell_gleich_definition(c):
    assert V.p_set_c(40, c) == V.p_set_c_slow(40, c)


@pytest.mark.parametrize("alpha", [1, 2, 3, 4, 5])
def test_variante_alpha_schnell_gleich_definition_und_vorhersage(alpha):
    schnell = V.p_set_alpha(45, alpha)
    assert schnell == V.p_set_alpha_slow(45, alpha) == V.predicted_alpha(45, alpha)


def test_alpha_1_ist_das_klassische_spiel_und_c_unbegrenzt_auch():
    assert V.p_set_alpha_slow(45, 1) == G.p_set(45) == V.p_set_c_slow(45, 45) == V.p_set_c(45, 45)
