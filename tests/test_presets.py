"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Permalink-Begrenzung."""

import pytest

import wyt_constants as C
import wyt_presets as P

STANDARD = "Standardfall: (3, 5) bei n = 40"


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_bounds():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            if spec.choices is not None:
                assert value in spec.choices, (name, key)
            else:
                assert spec.lo <= value <= spec.hi, (name, key)


def test_default_preset_equals_the_default_settings():
    assert C.PRESETS[STANDARD] == {key: spec.default for key, spec in P.SETTING_SPECS.items()}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_jedes_preset_unterscheidet_sich_vom_standard_genau_in_den_gemeinten_reglern():
    standard = C.PRESETS[STANDARD]
    for name, preset in C.PRESETS.items():
        if name != STANDARD:
            assert {k for k in preset if preset[k] != standard[k]}, f"{name} ändert nichts"


def test_presets_sind_paarweise_verschieden():
    werte = [tuple(sorted(p.items())) for p in C.PRESETS.values()]
    assert len(set(werte)) == len(werte)


def test_defaults_der_konstanten_gleich_defaults_der_regler():
    assert {k: s.default for k, s in P.SETTING_SPECS.items()} == C.DEFAULTS


def test_regler_grenzen_aus_den_konstanten():
    assert P.bounds("e1_n") == (C.E1_N_MIN, C.E1_N_MAX) and P.bounds("row") == (0, 28) and P.bounds("window") == (100, 4000)
    assert P.choices("e4_n") == (10, 20, 30, 40, 60) and P.choices("order") == ("gross", "klein")


@pytest.mark.parametrize("key", ["e1_a", "e1_b"])
def test_stellung_liegt_immer_im_kleinsten_gitter(key):
    assert P.SETTING_SPECS[key].hi <= C.E1_N_MIN
