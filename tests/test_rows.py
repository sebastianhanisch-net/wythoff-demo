"""Zeilenperioden: Regel für „beobachtet“, Zweig-Test der Periodenregel und Gegenprobe des Prüfers (DEMO-PLAYBOOK §1b, §12).

Die Regel (Gegenlesen A1): die zweite Hälfte des Fensters hat eine kleinste Periode p mit 3p <= Länge der Hälfte; die Vorperiode ist der Anfang
des längsten p-periodischen Rests im ganzen Fenster. Sonst „nicht entschieden“ (None). Die frühere Regel „Rest ab y0 mindestens drei Perioden“ lieferte
falsche Paare (Zeile 6, Fenster 76: (73, 1) statt (37, 12)); der Test unten muss diesen eingebauten Fehler finden können."""

import pytest

import wyt_frozen as F
import wyt_rows as R

ERWARTET = [(0, 1), (0, 3), (0, 3), (8, 6), (9, 12), (27, 24), (37, 12), (92, 24), (102, 24), (127, 24), (224, 24), (277, 48), (347, 48)]  # Zeilen 0..12 (Vormessung, hier neu gemessen)


@pytest.fixture(scope="module")
def streifen12():
    return R.strip(12, 4000)


@pytest.fixture(scope="module")
def streifen28():
    return R.strip(28, 6000)


def _falsche_paare(regel, zeilen, fenster, erwartet):
    """(Zahl falscher Paare, Zahl entschiedener Fenster) einer Periodenregel über Zeilen und Fenster (None = nicht entschieden ist erlaubt)."""
    falsch = gefunden = 0
    for x, g in zeilen:
        for fen in fenster:
            r = regel(g[:fen])
            if r is not None:
                gefunden += 1
                falsch += r != erwartet[x]
    return falsch, gefunden


def alte_regel(g):
    """Die verworfene Regel (nur als Mutationsprobe des Prüfers): kleinstes p mit mindestens drei Perioden im Rest ab der letzten Ausnahme."""
    fenster = len(g)
    for p in range(1, fenster // 3 + 1):
        letzte = -1
        for y in range(fenster - p):
            if g[y + p] != g[y] + p:
                letzte = y
        if fenster - (letzte + 1) >= 3 * p:
            return letzte + 1, p
    return None


def test_zeilen_0_bis_12_vorperiode_und_periode(streifen12):
    for x, erwartet in enumerate(ERWARTET):
        assert R.row_period(streifen12[x]) == erwartet, f"Zeile {x}"
        y0, p = erwartet
        assert R.additive_periodic(streifen12[x], y0, p)
        if y0 > 0:
            assert not R.additive_periodic(streifen12[x], y0 - 1, p), f"Zeile {x}: Vorperiode ist genau y0"


def test_periode_ist_nicht_monoton_in_der_zeile():
    assert ERWARTET[5][1] == 24 and ERWARTET[6][1] == 12


def test_zweig_test_kein_falsches_paar_in_keinem_fenster_zeilen_0_bis_12(streifen12):
    fenster = list(range(10, 301)) + list(range(301, 1601, 11)) + [1600]
    falsch, gefunden = _falsche_paare(R.row_period, list(enumerate(streifen12)), fenster, ERWARTET)
    assert falsch == 0 and gefunden > 0


def test_zweig_test_zeilen_13_bis_28_fenster_100_bis_4000(streifen28):
    erwartet = {e["row"]: (e["y0"], e["p"]) for e in F.load()["rows"]["list"]}
    zeilen = [(x, streifen28[x][:4000]) for x in range(29)]
    falsch, gefunden = _falsche_paare(R.row_period, zeilen, list(range(100, 4001, 37)) + [4000], erwartet)
    assert falsch == 0 and gefunden > 0


def test_alle_reglerfenster_100_bis_4000_in_zehnerschritten_kein_falsches_paar_und_zeilen_21_bis_28_nie_entschieden(streifen28):
    """Voll-Scan des Fensterreglers (Schritt 10, 391 Fenster) für alle 29 Zeilen; ab Zeile 21 (Periode 768) ist 3p = 2 304 größer als die halbe Fensterlänge (höchstens 2 000)."""
    erwartet = {e["row"]: (e["y0"], e["p"]) for e in F.load()["rows"]["list"]}
    fenster = list(range(100, 4001, 10))
    assert len(fenster) == 391
    falsch, gefunden = _falsche_paare(R.row_period, [(x, streifen28[x][:4000]) for x in range(29)], fenster, erwartet)
    assert falsch == 0 and gefunden > 0
    for x in range(21, 29):
        assert erwartet[x][1] == 768 and 3 * 768 > 4000 // 2
        assert all(R.row_period(streifen28[x][:fen]) is None for fen in fenster), f"Zeile {x}"


def test_die_pruefung_findet_den_eingebauten_fehler_der_alten_regel(streifen12):
    """Mutationsprobe von Hand: dieselbe Zählung mit der alten Regel meldet falsche Paare (Zeile 6, Fenster 76; Zeile 5, Fenster 40 bis 44)."""
    assert alte_regel(streifen12[6][:76]) not in (None, ERWARTET[6])
    fenster = list(range(10, 100))
    falsch, _ = _falsche_paare(alte_regel, [(5, streifen12[5]), (6, streifen12[6])], fenster, ERWARTET)
    assert falsch > 0
    falsch_neu, _ = _falsche_paare(R.row_period, [(5, streifen12[5]), (6, streifen12[6])], fenster, ERWARTET)
    assert falsch_neu == 0


def test_zeile_5_fenster_40_bis_44_und_zeile_6_fenster_76(streifen12):
    assert all(R.row_period(streifen12[5][:fen]) in (None, ERWARTET[5]) for fen in range(40, 45))
    assert R.row_period(streifen12[6][:76]) in (None, ERWARTET[6])


def test_fenster_1600_entscheidet_alle_dreizehn_zeilen(streifen12):
    assert [R.row_period(streifen12[x][:1600]) for x in range(13)] == ERWARTET


def test_zeilen_10_bis_12_im_fenster_261_nicht_entschieden(streifen12):
    """Die Zeilen 10 bis 12 ohne Periode im Fenster 260 waren ein Fensterproblem, kein Befund über die Zeile."""
    assert all(R.row_period(streifen12[x][:261]) is None for x in (10, 11, 12))
    assert R.row_period(streifen12[10][:260]) is None


def test_eingefroren_zeilen_13_bis_28_gleich_neuem_streifen_im_fenster_6000(streifen28):
    """Die eingefrorene Messung (Fenster 300 000) wird im Fenster 6 000 neu gefunden; der Kopf der Kurve ist gleich."""
    for e in F.load()["rows"]["list"]:
        x = e["row"]
        assert R.row_period(streifen28[x]) == (e["y0"], e["p"]), f"Zeile {x}"
        # Das Fenster 6 000 enthält Vorperiode und eine volle Periode jeder Zeile; danach wiederholt sich G − y, die Extremwerte ändern sich nicht mehr.
        assert R.deviation_range(streifen28[x]) == (e["dmin"], e["dmax"]), f"Zeile {x}"
        head = F.row_head(x)
        if head is not None:
            assert head == [streifen28[x][y] - y for y in range(len(head))]


def test_groesstes_g_minus_y_ist_die_zeilennummer():
    """Messung in den Zeilen 0 bis 28 (kein Satz)."""
    assert all(e["dmax"] == e["row"] for e in F.load()["rows"]["list"])


def test_vorperioden_wachsen_ab_zeile_3_streng_und_perioden_haben_die_form_3_mal_2_hoch_j():
    liste = F.load()["rows"]["list"]
    assert all(liste[x]["y0"] < liste[x + 1]["y0"] for x in range(3, 28))
    for e in liste[1:]:
        p = e["p"]
        assert p % 3 == 0 and (p // 3) & (p // 3 - 1) == 0, e   # 3 * 2^j
