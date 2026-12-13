"""Abbildungen und Anzeigetabellen: Spuren, Achsen gesperrt, Zahlen der Anzeige gleich den Rechnungen."""

import plotly.graph_objects as go

import wyt_beatty as B
import wyt_evaluation as ev
import wyt_game as G
import wyt_grundy as GR
import wyt_variants as V
import wyt_visualization as viz


def _gesperrt(fig):
    assert isinstance(fig, go.Figure)
    return fig.layout.xaxis.fixedrange is True and fig.layout.yaxis.fixedrange is True


def test_ausgangsdiagramm_zeigt_jede_p_stellung_und_jedes_beatty_paar_einmal():
    p = G.p_set_flags(40)
    fig = viz.build_outcome(40, p, B.beatty_set(40), (3, 5))
    assert _gesperrt(fig) and len(fig.data) == 3
    assert len(fig.data[0].x) == len(p) == 31 and len(fig.data[1].x) == len(B.beatty_set(40))
    assert list(fig.data[2].x) == [3] and list(fig.data[2].y) == [5]
    assert set(zip(fig.data[0].x, fig.data[0].y)) == p


def test_xor_karte_zaehlt_die_zellen_mit_g_gleich_xor():
    g = GR.grundy_table(40)
    fig = viz.build_xor_map(40, g)
    z = fig.data[0].z
    assert _gesperrt(fig) and sum(sum(r) for r in z) == 153 and len(z) == 41 and len(z[0]) == 41


def test_grundy_karte_ist_ein_ausschnitt():
    g = GR.grundy_table(60)
    fig = viz.build_grundy_map(30, g)
    assert _gesperrt(fig) and len(fig.data[0].z) == 31 and len(fig.data[0].z[0]) == 31 and fig.data[0].z[1][3] == 4


def test_zeilendiagramm_mit_und_ohne_periode():
    d = ev.row_live(3, 200)
    fig = viz.build_row(d["d"], 8, 6, 3)
    assert _gesperrt(fig) and len(fig.data[0].y) == 200 and len(fig.layout.shapes) == 2
    ohne = viz.build_row(d["d"], None, None, 3)
    assert len(ohne.layout.shapes) == 0


def test_suchdiagramm_hat_drei_balkenreihen_gleicher_einheit():
    tbl = ev.search_tables(10)
    fig = viz.build_search(tbl)
    assert _gesperrt(fig) and len(fig.data) == 3
    assert list(fig.data[0].y) == [tbl["P"]["gross"]["mean"], tbl["N"]["gross"]["mean"]]
    assert list(fig.data[2].y) == [tbl["P"]["reach"]["mean"], tbl["N"]["reach"]["mean"]]
    assert fig.layout.yaxis.title.text == "besuchte Stellungen (Mittel, a ≤ b)"


def test_variantendiagramm_teilt_p_in_gruen_rot_und_offen():
    r = ev.variant_c(100, 3)
    fig = viz.build_variant(100, r["p"], r["classic"])
    zahlen = [len(t.x) for t in fig.data]
    assert _gesperrt(fig) and zahlen == [r["both"], r["n_p"] - r["both"], len(r["classic"]) - r["both"]]


def test_optionstabelle_der_stellung():
    p = G.p_set(6)
    zeilen = ev.option_rows(1, 2, p)
    assert [z["Ziel"] for z in zeilen] == ["(0, 2)", "(1, 1)", "(1, 0)", "(0, 1)"] and all(z["Ausgang des Ziels"] == "N" for z in zeilen)
    assert [z["Zug"] for z in zeilen] == ["Haufen 1: nimm 1", "Haufen 2: nimm 1", "Haufen 2: nimm 2", "beide Haufen: nimm je 1"]
    assert [z["Ausgang des Ziels"] for z in ev.option_rows(1, 1, p)] == ["N", "N", "P"]
    assert ev.option_rows(0, 0, p) == []


def test_phi_tabelle_hat_zwoelf_zeilen_und_nur_fibonacci_zahlen():
    zeilen = ev.phi_rows()
    assert len(zeilen) == 12 and zeilen[0]["φ_d"] == "1,6" and zeilen[11]["φ_d"] == "1,618033988749" and all(z["Fibonacci-Zahl"] == "ja" for z in zeilen)


def test_variantenmengen_halbiert():
    assert V.half({(1, 2), (2, 1), (3, 3)}) == {(1, 2), (3, 3)}
