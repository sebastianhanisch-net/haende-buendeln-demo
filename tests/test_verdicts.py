"""Verdikte als reine Funktionen: jeder Zweig, jede Zahl im Text und die Schwelle. Die Matrixwerte kommen aus der Bruchrechnung."""

import hbd_evaluation as ev
import hbd_matrix as M


def test_matrix_verdict_finer_is_worse_names_both_losses():
    kind, text = ev.verdict_matrix(M.analyse("abc"))
    assert kind == "warning"
    assert "B = 6/11 eindeutig" in text and "68/33 (2,06)" in text and "höchstens bei 19/12 (1,58)" in text


def test_matrix_verdict_many_solutions():
    kind, text = ev.verdict_matrix(M.analyse("ab"))
    assert kind == "info"
    assert "von 5/8 bis 1" in text and "zwischen 0 und 19/12 (1,58)" in text


def test_matrix_verdict_full_game():
    kind, text = ev.verdict_matrix(M.analyse("abcd"))
    assert kind == "success"
    assert "B mit 8/9" in text and "Ausnutzbarkeit 0" in text


def test_group_verdict_counterexample():
    kind, text = ev.verdict_group("jq", 0.98, 1.29, "cfr")
    assert kind == "warning" and "Feiner ist hier nicht besser" in text and "JQ.K" in text
    assert "0,98 gegen 1,29" in text and "CFR+ (3 000 Schritte)" in text


def test_group_verdict_as_expected():
    kind, text = ev.verdict_group("qk", 1.48, 1.28, "best")
    assert kind == "info" and "Wie erwartet" in text and "J.QK" in text and "1,48 gegen 1,28" in text and "bestes Gleichgewicht" in text


def test_group_verdict_tie_is_not_called_a_counterexample():
    kind, text = ev.verdict_group("jq", 1.285, 1.29, "cfr")
    assert kind == "info" and "gleichauf" in text


def test_group_verdict_fine_against_the_full_game():
    kind, text = ev.verdict_group("fein", 1.28, 1.28, "best")
    assert kind == "info" and "1,28" in text and "volle Spiel" in text and "Paar oder kein Paar" in text
