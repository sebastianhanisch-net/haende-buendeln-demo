"""Unabhängiger Rechenweg für die Orakel-Tests: Leduc-Poker als Sequenzform, ohne ein einziges Modul der Demo (eigener Baum über die Aktionsfolgen,
eigene Karten- und Paarrechnung, eigene beste Antwort; LP mit HiGHS)."""

import numpy as np
from scipy import optimize

SIZE = {1: 2, 2: 4}
CLASSES = {"fein": ((0,), (1,), (2,)), "jq": ((0, 1), (2,)), "qk": ((0,), (1, 2)), "jqk": ((0, 1, 2),)}
ALL_PARTITIONS = [((0,), (1,), (2,)), ((0, 1), (2,)), ((0,), (1, 2)), ((0, 2), (1,)), ((0, 1, 2),)]


def actions(h):
    if h.endswith("r"):
        return "fcr" if h.count("r") < 2 else "fc"
    return "cr"


def over(h):
    return h.endswith("cc") or h.endswith("rc")


def stakes(h, i0, i1, rnd):
    st = [i0, i1]
    for n, a in enumerate(h):
        p = n % 2
        if a == "c":
            st[p] = max(st)
        elif a == "r":
            st[p] = st[1 - p] + SIZE[rnd]
    return st


def deals():
    for c0 in range(3):
        for c1 in range(3):
            yield c0, c1, (2 / 6) * ((2 - (c1 == c0)) / 5)


def publics(c0, c1):
    for u in range(3):
        n = 2 - (c0 == u) - (c1 == u)
        if n:
            yield u, n / 4


def showdown(c0, c1, u, st):
    a, b = (c0 == u, c0), (c1 == u, c1)
    if a == b:
        return 0.0
    return float(st[1]) if a > b else -float(st[0])


class Seq:
    def __init__(self):
        self.id = [{(): 0}, {(): 0}]
        self.info = [{}, {}]          # Schlüssel -> (Elternsequenz, Aktionen)
        self.pay = {}

    def add(self, p, key, parent, acts):
        if key in self.info[p]:
            assert self.info[p][key] == (parent, tuple(acts)), ("kein perfektes Erinnern", key)
        else:
            self.info[p][key] = (parent, tuple(acts))
            for a in acts:
                self.id[p][(key, a)] = len(self.id[p])
        return [self.id[p][(key, a)] for a in acts]

    def leaf(self, s0, s1, v):
        self.pay[(s0, s1)] = self.pay.get((s0, s1), 0.0) + v

    def matrices(self):
        n = [len(self.id[0]), len(self.id[1])]
        A = np.zeros(n)
        for (a, b), v in self.pay.items():
            A[a, b] = v
        E = []
        for p in (0, 1):
            M = np.zeros((1 + len(self.info[p]), n[p]))
            M[0, 0] = 1
            for row, (key, (parent, acts)) in enumerate(self.info[p].items(), 1):
                M[row, parent] -= 1
                for a in acts:
                    M[row, self.id[p][(key, a)]] += 1
            E.append(M)
        return A, E[0], E[1]


def build(classes=None, who=()):
    """Sequenzform von Leduc; die Sitze in `who` sehen nur die Kartengruppe und von der öffentlichen Karte Paar oder kein Paar."""
    S = Seq()

    def key(p, card, pub, h1, h2):
        if p not in who:
            return (card, pub, h1, h2)
        group = next(i for i, b in enumerate(classes) if card in b)
        return (group, None if pub is None else ("paar", card == pub), h1, h2)

    def round2(c0, c1, u, h1, h2, st, s, pr):
        if h2.endswith("f"):
            cur = stakes(h2, st[0], st[1], 2)
            folder = (len(h2) - 1) % 2
            S.leaf(s[0], s[1], pr * (-cur[0] if folder == 0 else cur[1]))
            return
        if over(h2):
            S.leaf(s[0], s[1], pr * showdown(c0, c1, u, stakes(h2, st[0], st[1], 2)))
            return
        p = len(h2) % 2
        al = actions(h2)
        ids = S.add(p, key(p, (c0, c1)[p], u, h1, h2), s[p], al)
        for a, sid in zip(al, ids):
            t = list(s)
            t[p] = sid
            round2(c0, c1, u, h1, h2 + a, st, t, pr)

    def round1(c0, c1, h1, s, pr):
        if h1.endswith("f"):
            cur = stakes(h1, 1, 1, 1)
            folder = (len(h1) - 1) % 2
            S.leaf(s[0], s[1], pr * (-cur[0] if folder == 0 else cur[1]))
            return
        if over(h1):
            st = stakes(h1, 1, 1, 1)
            for u, pu in publics(c0, c1):
                round2(c0, c1, u, h1, "", st, s, pr * pu)
            return
        p = len(h1) % 2
        al = actions(h1)
        ids = S.add(p, key(p, (c0, c1)[p], None, h1, ""), s[p], al)
        for a, sid in zip(al, ids):
            t = list(s)
            t[p] = sid
            round1(c0, c1, h1 + a, t, pr)

    for c0, c1, pr in deals():
        round1(c0, c1, "", [0, 0], pr)
    return S


def view(S, p):
    A, E, F = S.matrices()
    return (A, E, F) if p == 0 else (-A.T, F, E)


def solve(A, E, F):
    """max q0 : E x = e, x >= 0, F^T q <= A^T x."""
    n, m = A.shape
    r = F.shape[0]
    c = np.zeros(n + r)
    c[n] = -1
    b_eq = np.zeros(E.shape[0])
    b_eq[0] = 1
    res = optimize.linprog(c, A_ub=np.hstack([-A.T, F.T]), b_ub=np.zeros(m), A_eq=np.hstack([E, np.zeros((E.shape[0], r))]), b_eq=b_eq,
                           bounds=[(0, None)] * n + [(None, None)] * r, method="highs")
    assert res.status == 0, res.message
    return float(res.x[n]), res.x[:n]


def br_value(S, x, p):
    """Wert der besten Antwort des anderen Sitzes auf den Realisierungsplan x von p (Rückwärtsrechnung über seine Informationsmengen)."""
    A, _, _ = S.matrices()
    q = 1 - p
    val = np.array(-(A.T @ x) if q == 1 else A @ x, dtype=float)
    for key, (parent, acts) in reversed(list(S.info[q].items())):
        val[parent] += max(val[S.id[q][(key, a)]] for a in acts)
    return float(val[0])


def behaviour(S, x, p):
    out = {}
    for key, (parent, acts) in S.info[p].items():
        if x[parent] > 1e-11:
            row = [max(x[S.id[p][(key, a)]], 0.0) for a in acts]
            total = sum(row)
            out[key] = [v / total for v in row]
        else:
            out[key] = [1 / len(acts)] * len(acts)
    return out


def realization(S, beh, p):
    x = np.zeros(len(S.id[p]))
    x[0] = 1
    for key, (parent, acts) in S.info[p].items():
        for i, a in enumerate(acts):
            x[S.id[p][(key, a)]] = x[parent] * beh[key][i]
    return x


def game_values():
    """(Spielwert an Sitz 0 aus Sicht von Sitz 0, aus Sicht von Sitz 1, Sequenzform des vollen Spiels)."""
    F = build()
    return solve(*view(F, 0))[0], solve(*view(F, 1))[0], F


def best_equilibrium_gap(classes, p, v_p):
    """Kleinste Ausnutzbarkeit (voll) unter allen Gleichgewichtsstrategien des beidseitig zusammengefassten Spiels für Sitz p."""
    B = build(classes, (0, 1))
    C = build(classes, (p,))
    va = solve(*view(B, p))[0]
    A1, E1, F1 = view(C, p)
    Ab, Eb, Fb = view(B, p)
    n = A1.shape[0]
    assert Ab.shape[0] == n
    M = np.zeros((n, n))
    for entry, sid in C.id[p].items():
        M[B.id[p][entry], sid] = 1
    r1, rb = F1.shape[0], Fb.shape[0]
    c = np.zeros(n + r1 + rb)
    c[n] = -1
    floor = np.zeros(n + r1 + rb)
    floor[n + r1] = -1
    A_ub = np.vstack([np.hstack([-A1.T, F1.T, np.zeros((A1.shape[1], rb))]), np.hstack([-Ab.T @ M, np.zeros((Ab.shape[1], r1)), Fb.T]), floor])
    b_ub = np.zeros(A_ub.shape[0])
    b_ub[-1] = -(va - 1e-9)
    A_eq = np.hstack([E1, np.zeros((E1.shape[0], r1 + rb))])
    b_eq = np.zeros(E1.shape[0])
    b_eq[0] = 1
    res = optimize.linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * n + [(None, None)] * (r1 + rb), method="highs")
    assert res.status == 0, res.message
    return float(v_p - res.x[n])


def one_sided_gap(classes, p, v_p):
    """Nur Sitz p zusammengefasst: Spielwert minus Wert des kleinen Spiels (Sitz p)."""
    return float(v_p - solve(*view(build(classes, (p,)), p))[0])
