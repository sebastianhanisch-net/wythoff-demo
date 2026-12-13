"""Permalink (Begrenzen), Presets und Reglergrenzen. Es gibt keinen Zufall in dieser Demo (alle Stellungen werden aufgezählt), also keinen Zufalls-Seed."""

from dataclasses import dataclass

import streamlit as st

import wyt_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    choices: tuple | None = None   # bei Auswahlreglern: erlaubte Werte (statt lo/hi)


SETTING_SPECS = {
    "e1_n": SettingSpec("n1", int, C.E1_N_DEFAULT, C.E1_N_MIN, C.E1_N_MAX),
    "e1_a": SettingSpec("a", int, C.E1_A_DEFAULT, C.HEAP_MIN, C.HEAP_MAX),
    "e1_b": SettingSpec("b", int, C.E1_B_DEFAULT, C.HEAP_MIN, C.HEAP_MAX),
    "phi_d": SettingSpec("d", int, C.PHI_D_DEFAULT, C.PHI_D_MIN, C.PHI_D_MAX),
    "e2_n": SettingSpec("n2", int, C.E2_N_DEFAULT, C.E2_N_MIN, C.E2_N_MAX),
    "row": SettingSpec("row", int, C.ROW_DEFAULT, C.ROW_MIN, C.ROW_MAX),
    "window": SettingSpec("win", int, C.WINDOW_DEFAULT, C.WINDOW_MIN, C.WINDOW_MAX),
    "e4_n": SettingSpec("n4", int, C.SEARCH_N_DEFAULT, choices=C.SEARCH_N_OPTIONS),
    "order": SettingSpec("order", str, "gross", choices=C.SEARCH_ORDERS),
    "start": SettingSpec("start", str, "nn", choices=C.SEARCH_STARTS),
    "c": SettingSpec("c", int, C.C_DEFAULT, C.C_MIN, C.C_MAX),
    "e5_n": SettingSpec("n5", int, C.E5_N_DEFAULT, C.E5_N_MIN, C.E5_N_MAX),
    "alpha": SettingSpec("alpha", int, C.ALPHA_DEFAULT, C.ALPHA_MIN, C.ALPHA_MAX),
}
PRESET_KEYS = {key: key for key in SETTING_SPECS}   # Preset-Schlüssel = Regler-Schlüssel


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def choices(state_key):
    return SETTING_SPECS[state_key].choices


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt bzw. auf erlaubte Auswahlwerte geprüft."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param not in qp:
            continue
        try:
            value = spec.caster(qp[spec.url_param])
        except (ValueError, TypeError):
            continue
        if spec.choices is not None:
            if value not in spec.choices:
                continue
        else:
            value = min(spec.hi, max(spec.lo, value))
        st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler (auch den, zu dem das Preset nichts sagt, auf seinen Standardwert), damit Hervorhebung und Anzeige zusammenpassen."""
    for state_key, spec in SETTING_SPECS.items():
        st.session_state[state_key] = C.PRESETS[name].get(PRESET_KEYS[state_key], spec.default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
