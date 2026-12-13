"""Randfälle: kleinste Haufen, Fenster zu kurz, Regelgrenzen (DEMO-PLAYBOOK §12)."""

import pytest

import wyt_beatty as B
import wyt_evaluation as ev
import wyt_game as G
import wyt_grundy as GR
import wyt_rows as R
import wyt_search as S
import wyt_variants as V


def test_haufen_0_nur_die_leere_stellung_ist_p():
    assert G.p_set(0) == {(0, 0)} == G.p_set_flags(0) == B.beatty_set(0)
    assert list(G.options(0, 0)) == []


def test_einzelner_haufen_ist_n_wenn_nicht_leer():
    """(1, 0): Wegnehmen des Steins führt nach (0, 0), also N; ebenso (0, 5)."""
    p = G.p_set(5)
    assert (1, 0) not in p and (0, 5) not in p
    assert G.winning_moves(1, 0, p) == [(0, 0)]


def test_haufen_1_hat_nur_das_paar_1_2():
    assert G.p_set(2) == {(0, 0), (1, 2), (2, 1)}


def test_grundy_tabelle_haufen_0_und_1():
    assert GR.grundy_table(0) == [[0]]
    assert GR.grundy_table(1) == [[0, 1], [1, 2]]


def test_fenster_zu_kurz_gibt_nicht_entschieden():
    z = R.strip(12, 260)[12]
    assert R.row_period(z) is None
    assert R.row_period([]) is None
    assert R.row_period([0]) is None
    assert R.row_period([0, 1]) is None


def test_zeile_0_ist_in_jedem_fenster_ab_6_entschieden():
    for fenster in range(6, 200):
        assert R.row_period(R.strip(0, fenster)[0]) == (0, 1)


def test_c_gleich_0_ist_nim_mit_zwei_haufen():
    assert V.p_set_c(40, 0) == {(a, a) for a in range(41)}


def test_c_gleich_1_erste_p_stellungen():
    erste = sorted(q for q in V.p_set_c(40, 1) if q[0] <= q[1])[:6]
    assert erste == [(0, 0), (1, 2), (3, 3), (4, 5), (6, 6), (7, 8)]


def test_fraenkel_alpha_2_erste_paare():
    erste = sorted(q for q in V.predicted_alpha(45, 2) if q[0] <= q[1])[:5]
    assert erste == [(0, 0), (1, 3), (2, 6), (4, 10), (5, 13)]
    assert sorted(V.half(V.p_set_alpha(45, 2)))[:5] == erste


def test_suche_von_0_0_und_entartete_starts():
    assert S.search(0, 0, "gross") == ("P", 1)
    assert S.search(0, 3, "klein")[0] == "N"
    assert S.search_all(0, {(0, 0)})["visited"]["P"]["gross"] == [1]


def test_start_paare():
    assert ev.start_pair(20, "nn") == (20, 20)
    assert ev.start_pair(20, "halb") == (10, 20)
    a, b = ev.start_pair(20, "paar")
    assert (a, b) == (B.floor_phi(B.pair_count(20)), B.floor_phi(B.pair_count(20)) + B.pair_count(20)) and b <= 20
    assert G.p_set(20).issuperset({(a, b)})
    with pytest.raises(ValueError):
        ev.start_pair(20, "unbekannt")


def test_abgeschnittenes_phi_findet_keine_abweichung_wenn_kmax_klein():
    assert B.first_deviation(6, 100) is None
    assert B.first_deviation(1, 12) is None and B.first_deviation(1, 13) == 13


def test_formatierung():
    assert ev.de(14.7391, 2) == "14,74" and ev.zahl(1681) == "1 681" and ev.zahl(7) == "7"
