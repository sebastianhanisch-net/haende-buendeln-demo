"""Hände zusammenfassen in Leduc-Poker und zurück ins volle Spiel (nach Waugh, Schnizlein, Bowling und Szafron, AAMAS 2009).

Zusammenfassen: Ein Spieler sieht von seiner Karte nur die Gruppe und von der öffentlichen Karte nur „Paar oder kein Paar“. Das kleine Spiel wird gerechnet, dann
spielt im vollen Spiel jede Karte die Strategie ihrer Gruppe (`lift`); dort wird gemessen, was die beste Antwort gewinnt.

Zählweise: je Sitz die Ausnutzbarkeit der Strategie dieses Sitzes (Chips je Hand), in den Summen beide Sitze zusammen. Sitz 0 ist der erste Spieler."""

from functools import lru_cache

import numpy as np

import hbd_cfr as CF
import hbd_games as G
import hbd_seqform as Q
import hbd_strategy as S
from hbd_rng import SplitMix64
from hbd_tree import build

GRUPPEN = {
    "fein": ((0,), (1,), (2,)),
    "jq": ((0, 1), (2,)),
    "qk": ((0,), (1, 2)),
    "jqk": ((0, 1, 2),),
}


class Gebuendelt(G.Leduc):
    """Die Sitze in `who` sehen von der eigenen Karte nur die Gruppe und in Runde 2 nur, ob ein Paar vorliegt; die übrigen sehen alles wie im vollen Spiel."""

    def __init__(self, classes, who=(0, 1)):
        self.classes, self.who = classes, tuple(who)

    def cls(self, c):
        return next(i for i, b in enumerate(self.classes) if c in b)

    def infokey(self, s, p):
        key = G.Leduc.infokey(self, s, p)
        if p not in self.who:
            return key
        return abstract_key(self, key)


def abstract_key(game, key):
    """Schlüssel der Informationsmenge im vollen Spiel (Sitz, Karte, öffentliche Karte, Verlauf Runde 1, Verlauf Runde) auf den zusammengefassten Schlüssel abbilden."""
    p, card, pub, h1, h = key
    return (p, game.cls(card), None if pub is None else card == pub, h1, h)


def lift(T, Ta, game, beh, p):
    """Die Strategie von Sitz p aus dem kleinen Spiel (Baum Ta) ins volle Spiel (Baum T): jede Karte spielt die Zeile ihrer Gruppe."""
    return [list(beh[Ta.ikeys[p][abstract_key(game, k)]]) for k in T.ilist[p]]


@lru_cache(maxsize=None)
def full_game():
    """(Baum des vollen Spiels, Sequenzform, Spielwert an den ersten Spieler)."""
    T = build(G.Leduc())
    SF = Q.SeqForm(T)
    v0, _ = Q.solve_lp(SF, 0)
    return T, SF, v0


@lru_cache(maxsize=None)
def abstract_tree(name, who=(0, 1)):
    game = Gebuendelt(GRUPPEN[name], who)
    return game, build(game)


def seat_value(p, v0):
    """Spielwert aus Sicht von Sitz p."""
    return v0 if p == 0 else -v0


def gaps(T, st, v0):
    """(Ausnutzbarkeit der Strategie von Sitz 0, die von Sitz 1) im vollen Spiel. `exploitability` nennt umgekehrt die Gewinne der besten Antworten je Sitz."""
    g0, g1, _ = S.exploitability(T, st, v0)
    return g1, g0


def info_sets(name):
    """Zahl der Informationsmengen je Sitz im kleinen Spiel (beide Sitze zusammengefasst)."""
    _, Ta = abstract_tree(name)
    return list(Ta.ninfo)


def one_sided_gap(name, p):
    """Nur Sitz p ist zusammengefasst, der andere spielt das volle Spiel: Ausnutzbarkeit der LP-Lösung von Sitz p (Spielwert minus Wert des kleinen Spiels)."""
    _, _, v0 = full_game()
    _, T1 = abstract_tree(name, (p,))
    v_one, _ = Q.solve_lp(Q.SeqForm(T1), p)
    return seat_value(p, v0) - v_one


def _view(SF, p):
    """Auszahlungsmatrix und Nebenbedingungen aus Sicht des Maximierers p."""
    A = SF.dense_A()
    E, F = SF.E.astype(float), SF.F.astype(float)
    return (A, E, F) if p == 0 else (-A.T, F, E)


def best_equilibrium_gap(name, p, tol=1e-9):
    """Kleinste Ausnutzbarkeit im vollen Spiel unter allen Gleichgewichtsstrategien von Sitz p im beidseitig zusammengefassten Spiel (ein LP, Waugh u. a. Gleichung 15).

    Variablen x (Realisierungsplan von p auf den Sequenzen mit zusammengefasstem p), q1 (Duale gegen den vollen Gegner), qb (Duale gegen den zusammengefassten Gegner).
    Bedingungen: E x = e; Gegner voll: F1ᵀ q1 ≤ A1ᵀ x; Gegner zusammengefasst: Fbᵀ qb ≤ Abᵀ M x mit qb_0 ≥ Wert des kleinen Spiels. Maximiert wird q1_0."""
    from scipy import optimize

    _, _, v0 = full_game()
    _, Tb = abstract_tree(name)
    _, T1 = abstract_tree(name, (p,))
    SFb, SF1 = Q.SeqForm(Tb), Q.SeqForm(T1)
    Ab, _, Fb = _view(SFb, p)
    A1, E1, F1 = _view(SF1, p)
    v_abs, _ = Q.solve_lp(SFb, p)
    n = A1.shape[0]
    M = np.zeros((Ab.shape[0], n))          # x in den Sequenzen von SF1 (Index) auf die von SFb
    M[0, 0] = 1
    for sid, (i, act) in enumerate(SF1.seq[p][1:], 1):
        M[SFb.seqid[p][(Tb.ikeys[p][T1.ilist[p][i]], act)], sid] = 1
    if M.shape[0] != n or not (M.sum(axis=1) == 1).all():
        raise RuntimeError("Sequenzen des kleinen Spiels lassen sich nicht zuordnen")
    r1, rb = F1.shape[0], Fb.shape[0]
    c = np.concatenate([np.zeros(n), -np.eye(r1)[0], np.zeros(rb)])
    A_ub = np.vstack([
        np.hstack([-A1.T, F1.T, np.zeros((A1.shape[1], rb))]),
        np.hstack([-Ab.T @ M, np.zeros((Ab.shape[1], r1)), Fb.T]),
        np.concatenate([np.zeros(n + r1), -np.eye(rb)[0]])[None, :],
    ])
    b_ub = np.zeros(A_ub.shape[0])
    b_ub[-1] = -(v_abs - tol)
    A_eq = np.hstack([E1, np.zeros((E1.shape[0], r1 + rb))])
    b_eq = np.zeros(E1.shape[0])
    b_eq[0] = 1
    res = optimize.linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * n + [(None, None)] * (r1 + rb), method="highs")
    if res.status != 0:
        raise RuntimeError(f"bestes Gleichgewicht nicht gelöst: {res.message}")
    return float(seat_value(p, v0) - (-res.fun))


def perturbed_tree(Ta, seed, amplitude):
    """Kopie des Baums, dessen Auszahlungen an jedem Endknoten um höchstens ±amplitude verschoben sind (SplitMix64-Strom `seed`)."""
    import copy

    rng = SplitMix64(seed)
    T = copy.copy(Ta)
    T.payf = [None if x is None else x + amplitude * (2.0 * rng.uniform() - 1.0) for x in Ta.payf]
    return T


def cfr_gaps(name, steps, checkpoints=(), noise_seed=None, amplitude=1e-12):
    """CFR⁺ im beidseitig zusammengefassten Spiel (name None: im vollen Spiel). Gibt je Prüfschritt (checkpoints, immer auch `steps`) die Ausnutzbarkeit
    der gehobenen Durchschnittsstrategie beider Sitze im vollen Spiel: {t: (Sitz 0, Sitz 1)}.

    noise_seed: Auszahlungen des gerechneten Baums um ±amplitude stören (Rundungsprobe); bewertet wird immer auf dem ungestörten vollen Spiel."""
    T, _, v0 = full_game()
    if name is None:
        game, Ta = None, T
    else:
        game, Ta = abstract_tree(name)
    if noise_seed is not None:
        Ta = perturbed_tree(Ta, noise_seed, amplitude)
    solver = CF.CFRSolver(Ta, "cfrplus")
    marks = set(checkpoints) | {steps}
    out = {}
    for t in range(1, steps + 1):
        solver.step()
        if t in marks:
            avg = solver.average()
            st = [avg[p] if game is None else lift(T, Ta, game, avg[p], p) for p in (0, 1)]
            out[t] = gaps(T, st, v0)
    return out
