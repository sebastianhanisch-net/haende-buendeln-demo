"""AppTest: Start, jedes Preset, alle Kombinationen der Auswahlen, Permalink, PDF-Knopf, veraltete Tabellen."""

import itertools
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _messages(at):
    return [e.value for e in list(at.success) + list(at.info) + list(at.warning)]


def test_app_loads_and_shows_the_default_verdicts(tables):
    at = _fresh()
    text = " ".join(_messages(at))
    assert "68/33" in text and "Feiner ist hier nicht besser" in text
    assert not at.warning or all("data/tables.json" not in w.value for w in at.warning)
    assert at.title[0].value.endswith("ist feiner immer besser?")


@pytest.mark.parametrize("moves,group,solver", list(itertools.product(C.MOVE_SETS, C.GROUPS, C.SOLVERS)))
def test_every_combination_of_controls(tables, moves, group, solver):
    at = _fresh(zuege=moves, gruppe=group, weg=solver)
    assert at.radio(key="moves_radio").value == moves and at.selectbox(key="group_select").value == group and at.radio(key="solver_radio").value == solver
    kind, text = ev.verdict_group(group, ev.total(tables, group, solver), ev.total(tables, C.FINE, solver), solver)
    assert text in _messages(at)
    assert ev.verdict_matrix(M.analyse(moves))[1] in _messages(at)


def test_unknown_permalink_values_are_ignored():
    at = _fresh(zuege="xy", gruppe="niemand", weg="raten")
    assert at.radio(key="moves_radio").value == C.DEFAULT_MOVES
    assert at.selectbox(key="group_select").value == C.DEFAULT_GROUP
    assert at.radio(key="solver_radio").value == C.DEFAULT_SOLVER


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset_button(name):
    at = _fresh()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    preset = C.PRESETS[name]
    assert at.radio(key="moves_radio").value == preset["moves"]
    assert at.selectbox(key="group_select").value == preset["group"]
    assert at.radio(key="solver_radio").value == preset["solver"]


def test_pdf_button_creates_a_pdf():
    at = _fresh()
    at.button(key="pdf_button").click().run()
    assert not at.exception
    stored = at.session_state["pdf_bytes"]
    assert stored[1][:5] == b"%PDF-" and len(stored[1]) > 1500


def test_the_card_row_names_the_groups():
    for group, expected in (("fein", "getrennt"), ("jqk", "alle drei Ränge sind eins")):
        at = _fresh(gruppe=group)
        assert any(expected in m.value for m in at.markdown)
        assert any("Bube" in h.proto.body and "König" in h.proto.body for h in at.get("html"))


def test_outdated_tables_show_a_warning(monkeypatch):
    monkeypatch.setattr(ev, "tables_hash", lambda: "0000000000000000")
    at = _fresh()
    assert any("data/tables.json" in w.value for w in at.warning)


def test_no_placeholders_left():
    root = Path(APP_PATH).parent
    for path in [*root.glob("*.py"), root / "README.md"]:
        text = path.read_text(encoding="utf-8")
        assert "TODO" not in text and "Kandidaten" not in text, path.name
