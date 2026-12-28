"""Jede Zahl der README und der App-Texte wird hier nachgerechnet (Tabellen: data/tables.json, deren Werte test_measurements.py und das Orakel neu rechnen)."""

import re
from fractions import Fraction as Fr
from pathlib import Path

import pytest

import hbd_abstraktion as AB
import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M
import hbd_texts as T

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def _summe(tables, g, weg):
    return ev.total(tables, g, weg)


def test_headline_numbers(tables):
    assert "mit **0,98** Chips je Hand ausnutzbar" in README and "mit **1,28**" in README and "(jeweils bestes Gleichgewicht; mit CFR⁺ 1,29)" in README
    assert ev.num(_summe(tables, "jq", "best")) == "0,98"
    assert ev.num(_summe(tables, "fein", "best")) == "1,28"
    assert ev.num(_summe(tables, "fein", "cfr")) == "1,29"
    assert ev.num(_summe(tables, "jq", "cfr")) == "0,98"


@pytest.mark.parametrize("g", C.GROUPS)
def test_findings_table_row_is_what_the_tables_give(tables, g):
    name = {"fein": "J.Q.K (alle getrennt)", "jq": "JQ.K (Bube und Dame zusammen)", "qk": "J.QK (Dame und König zusammen)", "jqk": "JQK (alle zusammen)"}[g]
    cells = []
    for weg in ("best", "cfr"):
        s0, s1 = ev.seats(tables, g, weg)
        cells.append(f"**{ev.num(s0 + s1)}** ({ev.num(s0)} + {ev.num(s1)})")
    line = f"| {name} | {tables['groups'][g]['info'][0]} | {cells[0]} | {cells[1]} | {ev.num(ev.one_sided_total(tables, g))} |"
    assert line in README, line


def test_counterexample_holds_for_each_seat_both_ways_and_at_100_and_1000_steps(tables):
    for weg in ("best", "cfr"):
        fine, coarse = ev.seats(tables, "fein", weg), ev.seats(tables, "jq", weg)
        assert all(c < f - 0.05 for c, f in zip(coarse, fine)), weg
    for t, a, b in ((100, "0,94", "1,12"), (1000, "0,97", "1,28")):
        coarse = sum(tables["groups"]["jq"]["cfr"][str(t)])
        fine = sum(tables["groups"]["fein"]["cfr"][str(t)])
        assert ev.num(coarse) == a and ev.num(fine) == b and f"({a} gegen {b})" in README


def test_the_others_are_as_expected(tables):
    for g in ("qk", "jqk"):
        for weg in ("best", "cfr"):
            assert ev.compare(_summe(tables, g, weg), _summe(tables, "fein", weg)) == "mehr", (g, weg)


def test_literature_values(tables):
    """Erster Sitz allein in mb/h (1 mb = 0,002 Chips): Tabelle 3 (bestes Gleichgewicht) und Tabelle 1 (Gegner im vollen Spiel) von Waugh u. a."""
    for g, best, one in (("fein", 358.6, 55.2), ("jq", 272.2, 69.0), ("qk", 440.6, 126.3), ("jqk", 710.2, 219.3)):
        assert tables["groups"][g]["best"][0] / 0.002 == pytest.approx(best, abs=0.05), g
        assert tables["groups"][g]["einseitig"][0] / 0.002 == pytest.approx(one, abs=0.05), g
    assert "358,6 (J.Q.K), 272,2 (JQ.K), 440,6 (J.QK) und 710,2 mb/h (JQK)" in README
    assert "55,2, 69,0, 126,3 und 219,3 mb/h" in README


def test_full_game_and_tree_numbers(tables):
    assert "1 939 Knoten und 144 Informationsmengen" in README and tables["nodes"] == 1939 and tables["info_full"] == [144, 144]
    assert "−0,0856 Chips je Hand" in README and ev.num(tables["game_value"], 4) == "-0,0856"
    assert "3 000 Schritten auf 0,0001" in README and ev.num(sum(tables["full_cfr"]), 4) == "0,0001"


def test_rounding_probe(tables):
    """Fünf Störläufe je Zusammenfassung: höchstens 0,0004 Chips Abweichung, größte bei J.Q.K, Richtung aller Vergleiche wie ungestört."""
    spreads = {g: ev.noise_range(tables, g)[1] - ev.noise_range(tables, g)[0] for g in C.GROUPS}
    assert max(spreads.values()) <= 0.0004 and max(spreads, key=spreads.get) == "fein"
    lo, hi = ev.noise_range(tables, "fein")
    assert ev.num(lo, 4) == "1,2880" and ev.num(hi, 4) == "1,2884" and "1,2880 bis 1,2884" in README
    assert "höchstens 0,0004 Chips" in README and "höchstens 0,0004 Chips" in T.ASSUMPTIONS_MARKDOWN
    fine = [sum(v) for v in tables["groups"]["fein"]["cfr_noise"]]
    assert all(sum(v) < min(fine) for v in tables["groups"]["jq"]["cfr_noise"])
    for g in ("qk", "jqk"):
        assert all(sum(v) > max(fine) for v in tables["groups"][g]["cfr_noise"])


def test_satz_3_column(tables):
    values = {g: ev.one_sided_total(tables, g) for g in C.GROUPS}
    assert values["fein"] <= values["jq"] <= values["jqk"] and values["fein"] <= values["qk"] <= values["jqk"]
    assert "die vier Fassungen" in README and "alle sieben Paare" in README


def test_matrix_table():
    ab, abc, full = M.analyse("ab"), M.analyse("abc"), M.analyse("abcd")
    assert (ab.p_low, ab.p_high, ab.value, ab.loss_min, ab.loss_max) == (Fr(5, 8), 1, 7, 0, Fr(19, 12))
    assert (abc.p_low, abc.p_high, abc.value, abc.loss_max) == (Fr(6, 11), Fr(6, 11), Fr(70, 11), Fr(68, 33))
    assert (full.p_low, full.value, full.loss_max) == (Fr(8, 9), Fr(16, 3), 0)
    assert "| a, b | jedes B von 5/8 bis 1 | 7 | 0 bis 19/12 (1,58) |" in README
    assert "| a, b, c | 6/11 | 70/11 | 68/33 (2,06) |" in README and "| alle | 8/9 | 16/3 | 0 |" in README
    assert abc.loss_max > ab.loss_max and "68/33 > 19/12" in README
    assert C.MATRIX == {"a": (7, 7), "b": (2, 10), "c": (8, 5), "d": (0, 6)}
    assert "| A | 7 | 2 | 8 | 0 |" in README and "| B | 7 | 10 | 5 | 6 |" in README


def test_hand_calculation_in_the_app_caption():
    p = Fr(6, 11)
    assert 2 + 8 * p == 8 - 3 * p == M.solve("abc")[0]


def test_assumptions_are_the_same_in_app_and_readme():
    for block in T.ASSUMPTIONS_MARKDOWN.strip().split("\n"):
        assert block in README, block


def test_texts_of_the_app_have_no_hidden_numbers():
    """In den Erklärtexten der App stehen nur Zahlen, die aus den Spielregeln, der Quelle oder den Tests oben stammen."""
    allowed = {"0", "1", "2", "3", "4", "5", "6", "000", "00041", "10⁻¹²"}
    for text in (T.INTRO, T.EXPLAINER, T.LEDUC_RULES, T.PART_A_TEXT, T.NOT_IN_THIS_DEMO):
        for number in re.findall(r"(?<![\w.])\d[\d,]*", text):
            number = number.rstrip(",")
            assert number in allowed or number in {"2009", "7", "0"}, (number, text[:60])


def test_stated_test_count_is_recorded():
    """Die README nennt eine Testzahl; die Suite selbst prüft sie nicht (sie kennt sich nicht vollständig), `pytest --collect-only` tut es vor dem Commit."""
    assert re.search(r"\*\*\d+ Tests\*\*", README)


def test_info_sets_of_the_three_coarse_variants(tables):
    assert [AB.info_sets(g)[0] for g in C.GROUPS] == [99, 66, 66, 33]
