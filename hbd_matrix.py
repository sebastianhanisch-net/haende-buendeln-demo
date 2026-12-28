"""Teil A: das Matrixspiel von Waugh u. a. (Bild 1) in Brüchen.

Der Zeilenspieler spielt B mit Wahrscheinlichkeit p (sonst A). Der Gegner wählt den Zug (Spalte), der für den Zeilenspieler am schlechtesten ist; im kleinen Spiel
stehen ihm nur manche Züge zur Verfügung. Das Gleichgewicht des kleinen Spiels maximiert das Minimum über diese Züge; seine Ausnutzbarkeit misst das Minimum über
alle vier Züge gegen den Wert des vollen Spiels."""

from dataclasses import dataclass
from fractions import Fraction as Fr
from itertools import combinations

import hbd_constants as C

ALL_MOVES = "abcd"


def line(move, p):
    """Auszahlung an den Zeilenspieler, wenn er B mit p spielt und der Gegner `move` wählt."""
    a, b = C.MATRIX[move]
    return a * (1 - p) + b * p


def worst(p, moves):
    """Schlechtester Fall des Zeilenspielers über die Züge `moves`."""
    return min(line(m, p) for m in moves)


def breakpoints(moves):
    """0, 1 und alle Schnittpunkte zweier Geraden in [0, 1] (nur dort kann das Minimum seine Steigung ändern)."""
    pts = {Fr(0), Fr(1)}
    for m, n in combinations(moves, 2):
        (a, b), (c, d) = C.MATRIX[m], C.MATRIX[n]
        den = (b - a) - (d - c)
        if den:
            p = Fr(c - a, den)
            if 0 <= p <= 1:
                pts.add(p)
    return sorted(pts)


def solve(moves):
    """(Wert, kleinstes, größtes optimales p). Das Minimum von Geraden ist konkav, die Optimalstellen sind deshalb ein Intervall mit Knickpunkten als Rändern."""
    pts = breakpoints(moves)
    value = max(worst(p, moves) for p in pts)
    best = [p for p in pts if worst(p, moves) == value]
    return value, best[0], best[-1]


def full_value():
    return solve(ALL_MOVES)[0]


def loss(p):
    """Ausnutzbarkeit von p im vollen Spiel (der Gegner hat alle vier Züge)."""
    return full_value() - worst(p, ALL_MOVES)


@dataclass(frozen=True)
class MatrixResult:
    moves: str
    value: Fr          # Wert des kleinen Spiels
    p_low: Fr          # alle p in [p_low, p_high] sind optimal im kleinen Spiel
    p_high: Fr
    loss_min: Fr       # kleinste und größte Ausnutzbarkeit unter diesen Lösungen
    loss_max: Fr

    @property
    def unique(self):
        return self.p_low == self.p_high


def analyse(moves):
    value, lo, hi = solve(moves)
    # Die Ausnutzbarkeit ist konvex in p: das Maximum liegt an einem Rand, das Minimum an einem Rand oder einem Knickpunkt des vollen Spiels im Intervall.
    candidates = [lo, hi] + [p for p in breakpoints(ALL_MOVES) if lo < p < hi]
    losses = [loss(p) for p in candidates]
    return MatrixResult(moves, value, lo, hi, min(losses), max(losses))
