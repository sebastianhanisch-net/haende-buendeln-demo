"""Presets: vollständig, gültige Werte, das erste gleich den Voreinstellungen; je Preset die angekündigte Wirkung und jede Zahl seines Hilfetexts."""

import pytest

import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M
import hbd_presets as P


def test_every_preset_has_help_and_valid_values():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        for key, value in preset.items():
            assert value in P.SETTING_SPECS[P.PRESET_KEYS[key]].options, (name, key)


def test_first_preset_equals_the_default_settings():
    first = next(iter(C.PRESETS.values()))
    assert ev.Settings(first["moves"], first["group"], first["solver"]) == ev.Settings()


def test_presets_differ_from_each_other():
    values = [tuple(sorted(p.items())) for p in C.PRESETS.values()]
    assert len(set(values)) == len(values)


def test_setting_specs_cover_every_preset_key_and_defaults_are_options():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    for spec in P.SETTING_SPECS.values():
        assert spec.default in spec.options and spec.lo != spec.hi


def test_help_numbers_of_the_matrix_preset():
    text = C.PRESET_HELP["Feiner ist schlechter (Matrix)"]
    r = M.analyse("abc")
    assert "68/33 (2,06)" in text and str(r.loss_max) == "68/33" and ev.num(r.loss_max) == "2,06"
    coarse = M.analyse("ab")
    assert "19/12 = 1,58" in text and str(coarse.loss_max) == "19/12" and ev.num(coarse.loss_max) == "1,58"


def test_help_numbers_of_the_leduc_presets(tables):
    good = C.PRESET_HELP["Leduc: das Gegenbeispiel"]
    a, b = ev.total(tables, "jq", "best"), ev.total(tables, "fein", "best")
    assert f"{ev.num(a)} gegen {ev.num(b)}" in good and ev.num(a) == "0,98" and ev.num(b) == "1,28"
    expected = C.PRESET_HELP["Leduc: wie erwartet"]
    a, b = ev.total(tables, "qk", "cfr"), ev.total(tables, "fein", "cfr")
    assert ev.num(a) == "1,49" and ev.num(b) == "1,29" and "1,49 gegen 1,29" in expected
    assert ev.compare(a, b) == "mehr"


@pytest.mark.parametrize("name,kind", [("Feiner ist schlechter (Matrix)", "warning"), ("Leduc: das Gegenbeispiel", "warning"), ("Leduc: wie erwartet", "info")])
def test_each_preset_gives_the_announced_verdict(tables, name, kind):
    preset = C.PRESETS[name]
    group, solver = preset["group"], preset["solver"]
    got, _ = ev.verdict_group(group, ev.total(tables, group, solver), ev.total(tables, "fein", solver), solver)
    assert got == kind
    assert ev.verdict_matrix(M.analyse(preset["moves"]))[0] == "warning"
