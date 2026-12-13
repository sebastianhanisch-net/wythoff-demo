"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Schwelle der Art und jede Zahl im Text steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Messwerte, keine Seeds."""

import wyt_evaluation as ev


def test_verdikt_ausgang_n_stellung_nennt_gewinnzug_und_zahl_der_optionen():
    kind, text = ev.verdict_outcome(40, 1, 1, 3, [(0, 0)], 31, 15, True)
    assert kind == "success"
    assert text.startswith("(1, 1) ist N: Gewinnzug nach (0, 0) (P); 1 von 3 Optionen sind P.") and "31 P-Stellungen = 1 + 2·15 Beatty-Paare" in text


def test_verdikt_ausgang_mehrere_gewinnzuege_und_leere_stellung():
    kind, text = ev.verdict_outcome(40, 4, 9, 17, [(3, 5), (1, 1)], 31, 15, True)
    assert "Gewinnzug nach (3, 5) oder (1, 1) (P); 2 von 17 Optionen sind P." in text
    kind, text = ev.verdict_outcome(40, 0, 0, 0, [], 31, 15, True)
    assert kind == "success" and "(0, 0) ist P: es gibt keinen Zug, der Ziehende verliert." in text


def test_verdikt_ausgang_weicht_die_formel_ab_ist_es_ein_fehler():
    for equal, n_p in ((False, 31), (True, 30)):
        kind, text = ev.verdict_outcome(40, 3, 5, 11, [], n_p, 15, equal)
        assert kind == "error" and "weichen von 1 + 2·15 Beatty-Paaren ab" in text and "(3, 5) ist P: keine der 11 Optionen ist P." in text


def test_verdikt_phi():
    kind, text = ev.verdict_phi(1, 13, 3_000_000)
    assert kind == "info" and "φ auf 1 Stellen abgeschnitten weicht erstmals bei k = 13" in text and "13 ist eine Fibonacci-Zahl" in text and "bis k = 3 000 000" in text
    assert "keine Fibonacci-Zahl" in ev.verdict_phi(1, 14, 100)[1]
    assert "bis k = 100 keine Abweichung gefunden" in ev.verdict_phi(5, None, 100)[1]


def _serie(shares):
    return [{"n": 10 * (i + 1), "cells": 100, "xor_cells": s, "share": float(s), "max_g": 15 * (i + 1), "ratio": 1.5, "over_sum": 0} for i, s in enumerate(shares)]


def test_verdikt_nim_zahlen_und_richtung_der_reihe():
    res = {"n": 10, "cells": 121, "xor_cells": 30, "max_g": 15, "over_sum": 0, "row0_ok": True}
    ctl = {"n": 60, "cells": 3721, "xor_cells": 3721}
    kind, text = ev.verdict_nim(res, ctl, _serie([50, 40, 30]))
    assert kind == "info"
    assert "Genau 30 von 121 Zellen (24,79 %, Haufen ≤ 10)" in text and "3 721 von 3 721 (100 %)" in text
    assert "≤ 10: 50,00 %, ≤ 20: 40,00 %, ≤ 30: 30,00 %; der Anteil nimmt in diesen n ab" in text
    assert "Größter Grundy-Wert ÷ n: 1,500 bei Haufen ≤ 10" in text
    assert "nimmt in diesen n nicht durchgehend ab" in ev.verdict_nim(res, ctl, _serie([50, 60, 30]))[1]
    assert "nimmt in diesen n nicht durchgehend ab" in ev.verdict_nim(res, ctl, _serie([50, 50, 30]))[1]   # Gleichstand ist kein Abnehmen
    assert ev.verdict_nim(res, {**ctl, "xor_cells": 3000}, _serie([50, 40]))[0] == "warning"


def test_verdikt_zeilen_drei_zweige():
    frozen = {"y0": 347, "p": 48}
    kind, text = ev.verdict_rows(12, 260, None, frozen)
    assert kind == "warning" and "Zeile 12: nicht entschieden im Fenster 260" in text and "(Vorperiode 347, Periode 48)" in text and "bei y = 347" in text
    kind, text = ev.verdict_rows(12, 4000, (347, 48), frozen)
    assert kind == "success" and "Zeile 12, Fenster 4 000: (Vorperiode 347, Periode 48)" in text and "für alle y von 347 bis 3 951" in text
    kind, text = ev.verdict_rows(12, 4000, (350, 48), frozen)
    assert kind == "error" and "(350, 48) weicht vom Paar (347, 48)" in text


def _tabelle(gross_n=10.0, klein_n=30.0, reach_n=31.0):
    def eintrag(starts, mean, median, maximum):
        return {"starts": starts, "mean": mean, "median": median, "max": maximum}

    return {
        "N": {"gross": eintrag(100, gross_n, 5.0, 40), "klein": eintrag(100, klein_n, 20.0, 60), "reach": {"starts": 100, "mean": reach_n}},
        "P": {"gross": eintrag(8, 70.26, 50.0, 90), "klein": eintrag(8, 75.5, 60.0, 99), "reach": {"starts": 8, "mean": 75.5}},
    }


def test_verdikt_suche_zahlen_und_einheit():
    single = {"outcome": "P", "visited": {"gross": 12, "klein": 15}, "reach": 20, "formula": "P"}
    kind, text = ev.verdict_search(20, _tabelle(), single, (8, 13))
    assert kind == "info"
    assert "Mittel über alle 100 N-Starts bis Haufen 20: 10,0 besuchte Stellungen mit „große Züge zuerst“, 30,0 mit „kleine Züge zuerst“ (alle erreichbaren: 31,0)" in text
    assert "bei den 8 P-Starts 70,3 gegen 75,5 (alle erreichbaren: 75,5)" in text
    assert "Die Reihenfolge ist eine Wahl, keine Fairness" in text and "Zähleinheit sind besuchte Stellungen" in text
    assert "Der Einzelstart (8, 13) ist ein Einzelfall, kein Mittelwert: 12 gegen 15 besuchte Stellungen (erreichbar 20; Ausgang P)" in text


def _c(n_p, both, classic, equal, c=3, n=300):
    return {"n": n, "c": c, "p": set(), "classic": set(range(classic)), "n_p": n_p, "both": both, "equal": equal}


def test_verdikt_variante_c_zweige():
    kind, text = ev.verdict_variant_c(_c(188, 3, 115, False))
    assert kind == "info" and "sind 3 von 188 P-Stellungen (a ≤ b, Haufen ≤ 300)" in text and "klassisch: 115 Stellungen" in text and "reines Nim" not in text
    assert "c = 0 ist reines Nim (P = Diagonale)" in ev.verdict_variant_c(_c(301, 1, 115, False, c=0))[1]
    text = ev.verdict_variant_c(_c(23, 23, 23, True, c=59, n=60))[1]
    assert "die 23 P-Stellungen (a ≤ b, Haufen ≤ 60) genau die Stellungen der Beatty-Vorhersage" in text and "wirkt bei Haufen ≤ 60 nicht" in text


def _a(alpha, n_p, both, pred_equal, classic_equal):
    return {"n": 100, "alpha": alpha, "n_p": n_p, "both": both, "pred_equal": pred_equal, "classic_equal": classic_equal, "classic": set(range(39))}


def test_verdikt_variante_alpha_zweige():
    text = ev.verdict_variant_alpha(_a(2, 30, 1, True, False))[1]
    assert "α = 2 (Haufen ≤ 100): 30 P-Stellungen (a ≤ b), davon 1 auch im klassischen Spiel P" in text and "alle gleich (A_m, A_m + 2·m)" in text and "nur für α = 1 bis 5" in text
    text = ev.verdict_variant_alpha(_a(3, 24, 1, False, False))[1]
    assert "nicht gleich (A_m, A_m + 3·m)" in text
    text = ev.verdict_variant_alpha(_a(1, 39, 39, True, True))[1]
    assert "dieselben wie im klassischen Spiel" in text and "Bei α = 1 ist es die klassische Regel" in text
