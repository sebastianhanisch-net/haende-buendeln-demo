"""Vorgerechnete Tabellen (data/tables.json): Erzeuger-Hash, Aufbau, Stichproben neu gerechnet (als Band, weil CFR+ auf Rundung reagiert)."""

import pytest

import hbd_abstraktion as AB
import hbd_constants as C
import hbd_evaluation as ev
from hbd_tree import perfect_recall


def test_tables_match_the_current_sources(tables):
    assert tables["hash"] == ev.tables_hash(), "data/tables.json ist veraltet: python tools/make_grid.py"
    assert tables["steps"] == C.CFR_STEPS and tables["noise_amplitude"] == C.NOISE_AMPLITUDE and tables["noise_seeds"] == list(C.NOISE_SEEDS)
    assert set(tables["groups"]) == set(C.GROUPS) == set(AB.GRUPPEN)
    for row in tables["groups"].values():
        assert set(row["cfr"]) == {str(t) for t in (*C.CFR_CHECKPOINTS, C.CFR_STEPS)}
        assert len(row["cfr_noise"]) == len(C.NOISE_SEEDS)


@pytest.mark.parametrize("name", C.GROUPS)
def test_linear_programs_again(tables, name):
    row = tables["groups"][name]
    for p in (0, 1):
        assert row["best"][p] == pytest.approx(AB.best_equilibrium_gap(name, p), abs=1e-5)
        assert row["einseitig"][p] == pytest.approx(AB.one_sided_gap(name, p), abs=1e-7)
    assert row["info"] == AB.info_sets(name)


@pytest.mark.parametrize("name", C.GROUPS)
def test_cfr_after_100_steps_again_as_a_band(tables, name):
    got = AB.cfr_gaps(name, 100)[100]
    for p in (0, 1):
        assert got[p] == pytest.approx(tables["groups"][name]["cfr"]["100"][p], rel=2e-2, abs=5e-3)


def test_cfr_after_3000_steps_again_for_the_default_grouping(tables):
    """Ein voller Lauf der voreingestellten Zusammenfassung; Band statt Gleichheit (Rundung je Plattform)."""
    got = AB.cfr_gaps("jq", C.CFR_STEPS)[C.CFR_STEPS]
    for p in (0, 1):
        assert got[p] == pytest.approx(tables["groups"]["jq"]["cfr"][str(C.CFR_STEPS)][p], abs=5e-3)


def test_perturbation_really_changes_the_payoffs_only():
    _, Ta = AB.abstract_tree("jq")
    noisy = AB.perturbed_tree(Ta, 1, C.NOISE_AMPLITUDE)
    changed = [(a, b) for a, b in zip(Ta.payf, noisy.payf) if a is not None]
    assert all(abs(a - b) <= 1.01 * C.NOISE_AMPLITUDE for a, b in changed)   # 1,01: Rundung der Addition selbst
    assert any(a != b for a, b in changed)
    assert noisy.kids is Ta.kids and Ta.payf is not noisy.payf
    assert AB.perturbed_tree(Ta, 1, 0.0).payf == Ta.payf


@pytest.mark.parametrize("name", C.GROUPS)
def test_every_abstracted_tree_keeps_perfect_recall(name):
    for who in ((0, 1), (0,), (1,)):
        assert perfect_recall(AB.abstract_tree(name, who)[1]), (name, who)


def test_full_abstraction_has_fewer_information_sets(tables):
    assert tables["info_full"] == [144, 144]
    assert [tables["groups"][g]["info"][0] for g in C.GROUPS] == sorted((tables["groups"][g]["info"][0] for g in C.GROUPS), reverse=True)
    assert tables["groups"]["jq"]["info"][0] < tables["groups"]["fein"]["info"][0] < 144
    assert tables["nodes"] == 1939
