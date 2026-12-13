"""End-to-end-Rauchtest mit Streamlits AppTest: Standard, jedes Preset, jeder Regler an seinen Rändern (einzeln und alle zugleich).

Geprüft wird, dass kein Python-Fehler auftritt (auch kein `StreamlitDuplicateElementId` bei Diagrammen ohne `key`, kein `StreamlitAPIException` bei Reglern
mit berechneten Grenzen) und dass jedes Preset das Verdikt zeigt, das sein Name sagt (DEMO-PLAYBOOK §11a Punkt 7)."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import wyt_constants as C
import wyt_presets as P

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
ARTEN = ("slider", "select_slider", "radio", "selectbox")


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _verdikte(at) -> list[str]:
    """Alle Verdikt-Texte der App (success, info, warning, error)."""
    return [el.value for art in (at.success, at.info, at.warning, at.error) for el in art]


def _regler(at, key):
    for art in ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} fehlt")


def _hat(at, *teile):
    texte = " ".join(_verdikte(at))
    fehlt = [t for t in teile if t not in texte]
    assert not fehlt, f"fehlt in den Verdikten: {fehlt}"


def test_app_loads_without_exception_and_shows_all_seven_verdicts():
    at = _fresh_app()
    assert len(_verdikte(at)) == 7
    _hat(at, "(3, 5) ist P: keine der 11 Optionen ist P.", "31 P-Stellungen = 1 + 2·15", "Zeile 12, Fenster 4 000: (Vorperiode 347, Periode 48)", "Genau 153 von 1 681 Zellen",
         "28,6 besuchte Stellungen", "7 von 163 P-Stellungen", "α = 2 (Haufen ≤ 100): 30 P-Stellungen")
    assert len([s for s in at.subheader if s.value.startswith("🔬")]) == 5
    assert any(s.value.startswith("🚧") for s in at.subheader)


PRESET_ERWARTET = {
    "Standardfall: (3, 5) bei n = 40": ["Zeile 12, Fenster 4 000: (Vorperiode 347, Periode 48)", "Genau 153 von 1 681 Zellen (9,10 %, Haufen ≤ 40)"],
    "Nim-Summe bei n = 260": ["Genau 1 259 von 68 121 Zellen (1,85 %, Haufen ≤ 260)"],
    "Fenster zu kurz: Zeile 12, Fenster 260": ["Zeile 12: nicht entschieden im Fenster 260"],
    "Zeile 0 (ohne Effekt: G(0, y) = y)": ["Zeile 0, Fenster 1 000: (Vorperiode 0, Periode 1)"],
    "Suche mit kleinen Zügen zuerst": ["Mittel über alle 222 N-Starts bis Haufen 20"],
    "Diagonalzug nur bis c = 1": ["Mit Diagonalzug nur bis c = 1 sind 2 von 201 P-Stellungen"],
    "Fraenkel mit α = 1 (ohne Effekt: klassisch)": ["α = 1 (Haufen ≤ 100): 39 P-Stellungen (a ≤ b), dieselben wie im klassischen Spiel"],
}


def test_jedes_preset_hat_eine_erwartete_verdikt_zeile():
    assert set(PRESET_ERWARTET) == set(C.PRESETS)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_zeigt_was_sein_name_sagt(name):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    _hat(at, *PRESET_ERWARTET[name])
    for key, spec in P.SETTING_SPECS.items():
        assert at.session_state[key] == C.PRESETS[name][key], (name, key)


def test_preset_suche_klein_zuerst_vertauscht_die_metriken_des_einzelstarts():
    at = _fresh_app()
    erste = [m.label for m in at.metric][:2]
    assert erste == ["Besuchte Stellungen: große Züge zuerst", "Besuchte Stellungen: kleine Züge zuerst"]
    at.sidebar.button(key="preset_Suche mit kleinen Zügen zuerst").click().run(timeout=TIMEOUT)
    assert [m.label for m in at.metric][:2] == ["Besuchte Stellungen: kleine Züge zuerst", "Besuchte Stellungen: große Züge zuerst"]
    assert [m.value for m in at.metric][:3] == ["231", "2", "231"]


def test_preset_ohne_effekt_bleibt_beim_klassischen_ergebnis():
    """Fraenkel mit α = 1 zeigt dieselben 39 P-Stellungen wie das klassische Spiel; Zeile 0 hat Periode 1: beide Presets melden keinen Effekt."""
    at = _fresh_app()
    at.sidebar.button(key="preset_Fraenkel mit α = 1 (ohne Effekt: klassisch)").click().run(timeout=TIMEOUT)
    assert any("dieselben wie im klassischen Spiel" in v for v in _verdikte(at))


def _regler_keys():
    return list(P.SETTING_SPECS)


@pytest.mark.parametrize("key", _regler_keys())
def test_jeder_regler_an_seinen_raendern_einzeln_wirft_keinen_fehler(key):
    spec = P.SETTING_SPECS[key]
    werte = list(spec.choices) if spec.choices is not None else [spec.lo, spec.hi]
    for wert in werte:
        at = _fresh_app()
        _regler(at, key).set_value(wert).run(timeout=TIMEOUT)
        assert not at.exception, (key, wert, [str(e) for e in at.exception])
        assert len(_verdikte(at)) == 7, (key, wert)


@pytest.mark.parametrize("rand", ["min", "max"])
def test_alle_regler_zugleich_am_minimum_und_am_maximum(rand):
    at = _fresh_app()
    for key, spec in P.SETTING_SPECS.items():
        if spec.choices is not None:
            wert = spec.choices[0] if rand == "min" else spec.choices[-1]
        else:
            wert = spec.lo if rand == "min" else spec.hi
        _regler(at, key).set_value(wert)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert len(_verdikte(at)) == 7


def test_jeder_button_ist_ein_preset():
    at = _fresh_app()
    assert [b.label for b in at.button] == list(C.PRESETS)


def test_leere_stellung_hat_keine_optionen_und_die_app_bleibt_fehlerfrei():
    """Die Stellung (0, 0) hat keine Optionen: Verdikt ohne Gewinnzug, App ohne Fehler."""
    at = _fresh_app()
    _regler(at, "e1_a").set_value(0)
    _regler(at, "e1_b").set_value(0)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    _hat(at, "(0, 0) ist P: es gibt keinen Zug, der Ziehende verliert.")
