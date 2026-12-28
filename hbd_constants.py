"""Konstanten: Regler, Matrixspiel, Zusammenfassungen, Rechenschritte, Farben und Presets."""

# --- Teil A: Matrixspiel (Waugh u. a. 2009, Bild 1, S. 7). Auszahlung an den Zeilenspieler je Zug des Gegners: (Zeile A, Zeile B). ------------------
MATRIX = {"a": (7, 7), "b": (2, 10), "c": (8, 5), "d": (0, 6)}
MOVE_SETS = ("ab", "abc", "abcd")          # Züge, die der Gegner im kleinen Spiel hat
MOVE_LABELS = {"ab": "a, b", "abc": "a, b, c", "abcd": "alle (a, b, c, d)"}
DEFAULT_MOVES = "abc"

# --- Teil B: Leduc --------------------------------------------------------------------------------------------------------------------------------
GROUPS = ("fein", "jq", "qk", "jqk")       # Schlüssel wie hbd_abstraktion.GRUPPEN
GROUP_SHORT = {"fein": "J.Q.K", "jq": "JQ.K", "qk": "J.QK", "jqk": "JQK"}
GROUP_WORDS = {
    "fein": "Bube, Dame, König getrennt",
    "jq": "Bube und Dame zusammen",
    "qk": "Dame und König zusammen",
    "jqk": "alle drei zusammen",
}
FINE = "fein"
DEFAULT_GROUP = "jq"
SOLVERS = ("cfr", "best")
CFR_STEPS = 3000
CFR_CHECKPOINTS = (100, 1000)
SOLVER_LABELS = {"cfr": "CFR+ (3 000 Schritte)", "best": "bestes Gleichgewicht"}
DEFAULT_SOLVER = "cfr"
NOISE_AMPLITUDE = 1e-12                    # Störung der Auszahlungen für die Rundungsprobe
NOISE_SEEDS = (1, 2, 3, 4, 5)              # Zufalls-Seeds der Rundungsprobe
TIE_TOLERANCE = 0.01                       # Chips je Hand: Unterschiede darunter gelten in den Verdikten als „gleich“

COLOR_CHOSEN = "#2F6B65"
COLOR_OTHER = "rgba(150,150,150,0.55)"
COLOR_FINE = "#4c78a8"
COLOR_MOVES = {"a": "#4c78a8", "b": "#f58518", "c": "#54a24b", "d": "#b279a2"}
COLOR_GROUPS = ("#2F6B65", "#f58518", "#4c78a8")

PRESETS = {
    "Feiner ist schlechter (Matrix)": {"moves": "abc", "group": "jq", "solver": "cfr"},
    "Leduc: das Gegenbeispiel": {"moves": "abc", "group": "jq", "solver": "best"},
    "Leduc: wie erwartet": {"moves": "abc", "group": "qk", "solver": "cfr"},
}
PRESET_HELP = {
    "Feiner ist schlechter (Matrix)": "Teil A mit den Zügen a, b, c: Ausnutzbarkeit 68/33 (2,06), mehr als bei jeder Lösung mit nur a, b (höchstens 19/12 = 1,58). Teil B: JQ.K mit CFR+.",
    "Leduc: das Gegenbeispiel": "JQ.K gegen J.Q.K mit dem besten Gleichgewicht: 0,98 gegen 1,28 Chips je Hand. Auch die beste Wahl ändert die Richtung nicht.",
    "Leduc: wie erwartet": "Dame und König zusammen (J.QK) mit CFR+: 1,49 gegen 1,29 bei J.Q.K, gröber ist hier ausnutzbarer.",
}
