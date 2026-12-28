"""Randfälle: Züge-Teilmengen, Intervallränder, Schwellen der Verdikte (inklusive Grenze), Zahlformat, Zurückheben ohne Zusammenfassen."""

from fractions import Fraction as Fr

import pytest

import hbd_abstraktion as AB
import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M


def test_single_move_and_two_moves_that_meet_at_a_border():
    """Nur Zug a (konstant 7): jedes p ist optimal. Nur Zug c (8 − 3p): die Ecke p = 0 ist optimal."""
    r = M.analyse("a")
    assert (r.p_low, r.p_high) == (Fr(0), Fr(1)) and r.value == 7
    r = M.analyse("c")
    assert r.unique and r.p_low == 0 and r.value == 8 and r.loss_max == Fr(16, 3)


def test_the_optimum_of_the_full_game_is_inside_the_ab_interval():
    r = M.analyse("ab")
    assert r.p_low < Fr(8, 9) < r.p_high and r.loss_min == 0 and not r.unique


def test_loss_is_zero_only_at_the_full_optimum():
    assert M.loss(Fr(8, 9)) == 0
    for p in (Fr(0), Fr(5, 8), Fr(6, 11), Fr(1)):
        assert M.loss(p) > 0


def test_compare_boundaries_are_inclusive_for_equal():
    assert ev.compare(1.0 - C.TIE_TOLERANCE, 1.0) == "gleich"
    assert ev.compare(1.0 + C.TIE_TOLERANCE, 1.0) == "gleich"
    assert ev.compare(1.0 - 2 * C.TIE_TOLERANCE, 1.0) == "weniger"
    assert ev.compare(1.0 + 2 * C.TIE_TOLERANCE, 1.0) == "mehr"


def test_number_format_has_no_negative_zero():
    assert ev.num(-0.001) == "0,00" and ev.num(1.284) == "1,28" and ev.num(Fr(68, 33)) == "2,06"


@pytest.mark.parametrize("name", C.GROUPS)
def test_lifting_gives_hands_of_one_group_the_same_row(name):
    """Beim Zurückheben spielen zwei Karten derselben Gruppe mit gleichem Paar-Status dieselbe Zeile, verschiedene Gruppen dürfen sich unterscheiden."""
    T, _, _ = AB.full_game()
    game, Ta = AB.abstract_tree(name)
    for p in (0, 1):
        # Jede Informationsmenge des kleinen Spiels bekommt eine eigene Zeile (ihre Nummer), damit die Zuordnung sichtbar wird.
        beh = [[[i + a / 10 for a in range(n)] for i, n in enumerate(Ta.nact[q])] for q in (0, 1)]
        lifted = AB.lift(T, Ta, game, beh[p], p)
        seen = {}
        for key, row in zip(T.ilist[p], lifted):
            assert len(row) == len(T.iacts[p][T.ikeys[p][key]])
            _, card, pub, h1, h = key
            group = (game.cls(card), None if pub is None else card == pub, h1, h)
            assert seen.setdefault(group, row) == row, key
        assert len({tuple(r) for r in seen.values()}) == Ta.ninfo[p]
