"""Orakel: ein anderer Rechenweg (tests/oracle_leduc.py ohne Demo-Module; das Matrixspiel mit HiGHS und einem Raster) gegen die Zahlen und Funktionen der Demo."""

from fractions import Fraction as Fr
from itertools import combinations

import numpy as np
import pytest
from scipy import optimize

import hbd_abstraktion as AB
import hbd_constants as C
import hbd_matrix as M
import oracle_leduc as O

SUBSETS = ["".join(c) for k in range(1, 5) for c in combinations("abcd", k)]


@pytest.fixture(scope="module")
def full():
    v0, v1, F = O.game_values()
    assert v0 == pytest.approx(-v1, abs=1e-9)
    return (v0, v1), F


def test_the_full_game_is_the_same_game(full):
    """Zwei Bäume, ein Spiel: gleicher Spielwert, gleiche Zahl der Sequenzen und Informationsmengen."""
    (v0, _), F = full
    T, SF, v_demo = AB.full_game()
    assert v_demo == pytest.approx(v0, abs=1e-8)
    assert [len(F.id[0]), len(F.id[1])] == SF.n
    assert [len(F.info[0]), len(F.info[1])] == T.ninfo


@pytest.mark.parametrize("name", C.GROUPS)
def test_best_equilibrium_and_one_sided_values(full, tables, name):
    v, _ = full
    row = tables["groups"][name]
    for p in (0, 1):
        assert row["best"][p] == pytest.approx(O.best_equilibrium_gap(O.CLASSES[name], p, v[p]), abs=1e-5), (name, p)
        assert row["einseitig"][p] == pytest.approx(O.one_sided_gap(O.CLASSES[name], p, v[p]), abs=1e-7), (name, p)


@pytest.mark.parametrize("name", C.GROUPS)
def test_lifted_strategy_is_judged_the_same_by_an_independent_best_response(full, name):
    """Die Demo hebt die CFR+-Strategie ins volle Spiel und bewertet sie; die eigene beste Antwort des Orakels muss dieselben Zahlen geben (50 Schritte)."""
    (v0, v1), F = full
    T, _, v_demo = AB.full_game()
    game, Ta = AB.abstract_tree(name)
    solver = AB.CF.CFRSolver(Ta, "cfrplus")
    for _ in range(50):
        solver.step()
    avg = solver.average()
    lifted = [AB.lift(T, Ta, game, avg[p], p) for p in (0, 1)]
    demo = AB.gaps(T, lifted, v_demo)
    for p in (0, 1):
        beh = {}
        for i, key in enumerate(T.ilist[p]):
            _, card, pub, h1, h = key
            beh[(card, None, h, "") if pub is None else (card, pub, h1, h)] = lifted[p][i]
        assert set(beh) == set(F.info[p])
        gap = O.br_value(F, O.realization(F, beh, p), p) - ((v0, v1)[1 - p])
        assert demo[p] == pytest.approx(gap, abs=1e-9), (name, p)


@pytest.mark.parametrize("p", [0, 1])
def test_satz_3_no_refinement_hurts_if_the_opponent_is_not_abstracted(full, p):
    """Alle Paare feiner/gröber unter den fünf Zerlegungen der drei Ränge: nur die eigene Seite vergröbert, Verfeinern schadet nie (Waugh u. a., Satz 3)."""
    v, _ = full
    values = [O.one_sided_gap(c, p, v[p]) for c in O.ALL_PARTITIONS]
    checked = 0
    for i, fine in enumerate(O.ALL_PARTITIONS):
        for j, coarse in enumerate(O.ALL_PARTITIONS):
            if i != j and all(any(set(block) <= set(big) for big in coarse) for block in fine):
                checked += 1
                assert values[i] <= values[j] + 1e-9, (fine, coarse)
    assert checked == 7


@pytest.mark.parametrize("moves", SUBSETS)
def test_matrix_solution_against_linear_program_and_grid(moves):
    r = M.analyse(moves)
    # max z mit z <= Gerade(p) für jeden Zug, 0 <= p <= 1
    A_ub = [[-(b - a), 1] for a, b in (C.MATRIX[m] for m in moves)]
    b_ub = [C.MATRIX[m][0] for m in moves]
    res = optimize.linprog([0, -1], A_ub=A_ub, b_ub=b_ub, bounds=[(0, 1), (None, None)], method="highs")
    assert res.status == 0
    assert float(r.value) == pytest.approx(-res.fun, abs=1e-9)
    # Raster mit dem Nenner 792 (kleinstes gemeinsames Vielfaches von 8, 9 und 11): jede optimale Stelle liegt im Intervall, die Ränder und Verluste kommen heraus
    N = 792
    ps = [Fr(i, N) for i in range(N + 1)]
    best = [p for p in ps if M.worst(p, moves) == r.value]
    assert best and min(best) == r.p_low and max(best) == r.p_high
    losses = [M.loss(p) for p in best]
    assert min(losses) == r.loss_min and max(losses) == r.loss_max


def test_matrix_full_value_by_support_enumeration():
    """Volles Spiel: 16/3 bei p = 8/9 (Schnitt der Züge c und d), numerisch nachgerechnet."""
    p = np.linspace(0, 1, 90001)
    worst = np.min([np.asarray([a * (1 - p) + b * p for a, b in (C.MATRIX[m],)])[0] for m in "abcd"], axis=0)
    assert worst.max() == pytest.approx(16 / 3, abs=1e-4)
    assert p[worst.argmax()] == pytest.approx(8 / 9, abs=1e-4)
