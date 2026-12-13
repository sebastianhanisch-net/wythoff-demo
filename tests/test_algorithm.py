"""Einzelne Einheiten an Mini-Instanzen, deren Ergebnis von Hand gerechnet ist (DEMO-PLAYBOOK §1b)."""

import pytest

import wyt_beatty as B
import wyt_game as G
import wyt_grundy as GR
import wyt_rows as R
import wyt_search as S


def test_optionen_von_1_2_von_hand():
    """(1, 2): Haufen 1 → (0, 2); Haufen 2 → (1, 1), (1, 0); beide → (0, 1). Vier Optionen."""
    assert set(G.options(1, 2)) == {(0, 2), (1, 1), (1, 0), (0, 1)}
    assert len(list(G.options(1, 2))) == 4


def test_zahl_der_optionen_ist_a_plus_b_plus_min():
    for a in range(8):
        for b in range(8):
            assert len(list(G.options(a, b))) == a + b + min(a, b)


def test_p_bis_haufen_5_von_hand():
    """Von Hand: (1, 2) ist P, weil (0, 2), (1, 1), (1, 0), (0, 1) alle N sind; so weiter bis 5."""
    assert G.p_set(5) == {(0, 0), (1, 2), (2, 1), (3, 5), (5, 3)}


def test_definition_von_p_und_n():
    """P: keine Option ist P. N: mindestens eine Option ist P."""
    p = G.p_set(12)
    for a in range(13):
        for b in range(13):
            hat_p_option = any(o in p for o in G.options(a, b))
            assert hat_p_option != ((a, b) in p)


def test_nim_summe_versagt_von_hand():
    assert (1 ^ 2) == 3 and (1, 2) in G.p_set(2)       # Nim-Summe ungleich 0, trotzdem P
    assert (1 ^ 1) == 0 and (1, 1) not in G.p_set(2)   # Nim-Summe gleich 0, trotzdem N (Diagonalzug nach (0, 0))


def test_gewinnzuege():
    p = G.p_set(6)
    assert G.winning_moves(1, 1, p) == [(0, 0)]
    assert G.winning_moves(1, 2, p) == []
    assert G.winning_moves(4, 4, p) == [(0, 0)]


def test_kanonische_form():
    assert G.canon(5, 3) == (3, 5) and G.canon(3, 5) == (3, 5) and G.canon(4, 4) == (4, 4)


def test_floor_phi_handwerte():
    """k·φ für k = 1..6: 1,618 / 3,236 / 4,854 / 6,472 / 8,090 / 9,708; b_k = a_k + k."""
    assert [B.floor_phi(k) for k in range(0, 7)] == [0, 1, 3, 4, 6, 8, 9]
    assert B.beatty_pairs(6) == [(1, 2), (3, 5), (4, 7), (6, 10), (8, 13), (9, 15)]


def test_zu_grobes_phi_weicht_bei_k_13_ab():
    """13·φ = 21,03 gegen 13·1,6 = 20,8: das auf eine Stelle abgeschnittene φ irrt zuerst bei k = 13."""
    assert B.floor_phi(13) == 21 and int(13 * 1.6) == 20
    assert B.first_deviation(1, 1000) == 13


def test_formel_fuer_grosse_haufen():
    """618·φ = 999,97 und 382·φ² = 1000,07, also sind (999, 1617) und (618, 1000) P, (1000, 1618) ist N."""
    assert B.floor_phi(618) == 999 and B.floor_phi(382) == 618
    assert B.formula_outcome(999, 1617) == "P" and B.formula_outcome(618, 1000) == "P" and B.formula_outcome(1000, 1618) == "N"
    assert B.formula_outcome(1617, 999) == "P"          # Spiegelung


def test_paarzahl_und_fibonacci():
    assert B.pair_count(120) == 46 and B.pair_count(1) == 0 and B.pair_count(2) == 1
    assert [k for k in range(1, 60) if B.is_fibonacci(k)] == [1, 2, 3, 5, 8, 13, 21, 34, 55]


def test_grundy_handwerte():
    """G(1,1) = mex{1,1,0} = 2; G(1,3) = mex{3,0,2,1,2} = 4; G(2,2) = mex{2,0,2,0,2,0}... = 1; G(2,3) = mex{3,4,2,0,1,0,1} = 5; G(3,3) = 6."""
    g = GR.grundy_table(5)
    assert g[1][1] == 2 and g[1][2] == 0 and g[1][3] == 4 and g[2][2] == 1 and g[2][3] == 5 and g[3][3] == 6
    assert all(g[a][b] == g[b][a] for a in range(6) for b in range(6))


def test_mex_der_bitmaske():
    assert GR.mex_mask(0) == 0 and GR.mex_mask(0b1) == 1 and GR.mex_mask(0b1011) == 2 and GR.mex_mask(0b111) == 3


def test_zeile_0_ist_ein_nim_haufen():
    g = GR.grundy_table(40)
    assert [g[0][y] for y in range(41)] == list(range(41))


def test_zeile_1_von_hand():
    g = GR.grundy_table(16)
    assert [g[1][y] for y in range(16)] == [1, 2, 0, 4, 5, 3, 7, 8, 6, 10, 11, 9, 13, 14, 12, 16]


def test_zeile_3_vorperiode_8_periode_6():
    """Zeile 3: ab y = 8 gilt G(3, y + 6) = G(3, y) + 6; die erste Ausnahme davor liegt bei y = 7."""
    z = R.strip(3, 400)[3]
    assert R.row_period(z) == (8, 6)
    assert z[7 + 6] != z[7] + 6 and z[8 + 6] == z[8] + 6
    assert R.additive_periodic(z, 8, 6) and not R.additive_periodic(z, 7, 6)


def test_streifen_gleich_tabelle():
    streifen = R.strip(12, 261)
    tabelle = GR.grundy_table(260)
    assert all(streifen[x][y] == tabelle[x][y] for x in range(13) for y in range(261))


def test_suche_start_8_13_ist_p_und_zugreihenfolge_aendert_den_ausgang_nicht():
    for o in S.ORDERS:
        assert S.search(8, 13, o)[0] == "P"
        assert S.search(13, 8, o)[0] == "P"
        assert S.search(1, 1, o)[0] == "N"
        assert S.search(0, 0, o) == ("P", 1)


def test_suche_unbekannte_reihenfolge():
    with pytest.raises(ValueError):
        S.search(1, 1, "mitte")


def test_zahl_erreichbarer_stellungen_gegen_aufzaehlung():
    for a, b in [(0, 0), (1, 2), (3, 5), (4, 4), (7, 11), (11, 7)]:
        aa, bb = G.canon(a, b)
        assert S.reachable(a, b) == len({G.canon(x, y) for x in range(aa + 1) for y in range(bb + 1)})


def test_start_20_20_zugreihenfolge_entscheidet():
    """Gewinnzug nach (0, 0) steht bei „große Züge zuerst“ vorn: 2 gegen 231 besuchte Stellungen; alle erreichbaren: 231."""
    assert S.search(20, 20, "gross") == ("N", 2) and S.search(20, 20, "klein") == ("N", 231) and S.reachable(20, 20) == 231
