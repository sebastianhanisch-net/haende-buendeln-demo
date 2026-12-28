"""Vorgerechnete Tabellen (Teil B), Zeilenbauer und Verdikte."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import hbd_constants as C
import hbd_matrix as M

ROOT = Path(__file__).resolve().parent
TABLES_FILE = ROOT / "data" / "tables.json"
# Quelldateien, aus denen die Tabellen entstehen: ändert sich eine, muss tools/make_grid.py neu laufen.
TABLE_SOURCES = ("hbd_abstraktion.py", "hbd_cfr.py", "hbd_games.py", "hbd_rng.py", "hbd_seqform.py", "hbd_strategy.py", "hbd_tree.py")


@dataclass(frozen=True)
class Settings:
    moves: str = C.DEFAULT_MOVES
    group: str = C.DEFAULT_GROUP
    solver: str = C.DEFAULT_SOLVER


def tables_hash():
    """Hash der Quelltexte (Zeilenenden vereinheitlicht) und der Rechenvorgaben."""
    h = hashlib.sha256()
    for name in TABLE_SOURCES:
        h.update((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
    h.update(repr((C.CFR_STEPS, C.CFR_CHECKPOINTS, C.NOISE_AMPLITUDE, C.NOISE_SEEDS)).encode())
    return h.hexdigest()[:16]


def load_tables():
    return json.loads(TABLES_FILE.read_text(encoding="utf-8"))


def num(x, digits=2):
    """Zahl mit Dezimalkomma; negative Null wird zu Null."""
    return f"{round(float(x), digits) + 0.0:.{digits}f}".replace(".", ",")


def thousands(n):
    return f"{n:,}".replace(",", " ")


def seats(tables, group, solver):
    """(Ausnutzbarkeit Sitz 0, Sitz 1) der gewählten Zusammenfassung im vollen Spiel."""
    row = tables["groups"][group]
    values = row["best"] if solver == "best" else row["cfr"][str(tables["steps"])]
    return float(values[0]), float(values[1])


def total(tables, group, solver):
    """Ausnutzbarkeit, beide Sitze zusammen (Chips je Hand)."""
    return sum(seats(tables, group, solver))


def one_sided_total(tables, group):
    return sum(tables["groups"][group]["einseitig"])


def noise_range(tables, group):
    """(kleinste, größte) Summe der CFR+-Werte über den ungestörten Lauf und die gestörten Läufe."""
    row = tables["groups"][group]
    sums = [sum(row["cfr"][str(tables["steps"])])] + [sum(v) for v in row["cfr_noise"]]
    return min(sums), max(sums)


def table_rows(tables, solver):
    """Zeilen der Tabelle zu Teil B für die App (Zahlen schon mit Komma)."""
    rows = []
    for g in C.GROUPS:
        s0, s1 = seats(tables, g, solver)
        rows.append({
            "Zusammenfassung": f"{C.GROUP_SHORT[g]}: {C.GROUP_WORDS[g]}",
            "erster Sitz": num(s0),
            "zweiter Sitz": num(s1),
            "zusammen": num(s0 + s1),
            "Gegner nicht zusammengefasst": num(one_sided_total(tables, g)),
            "Informationsmengen je Sitz": str(tables["groups"][g]["info"][0]),
        })
    return rows


# --- Verdikte (rein: Zahlen rein, (Art, Text) raus) -----------------------------------------------------------------------------------------------


def verdict_matrix(r):
    """Verdikt zu Teil A für die gewählten Züge."""
    coarse = M.analyse("ab")
    if r.moves == "abcd":
        return "success", (f"Mit allen vier Zügen ist das das volle Spiel: B mit {r.p_low} und Ausnutzbarkeit {r.loss_max}. Die Lösung ist genau die gesuchte.")
    if r.moves == "ab":
        return "info", (f"Mit a, b ist jeder B-Anteil von {r.p_low} bis {r.p_high} eine Lösung des kleinen Spiels. Im vollen Spiel liegt die Ausnutzbarkeit je nach Wahl "
                        f"zwischen {r.loss_min} und {r.loss_max} ({num(r.loss_max)}); das kleine Spiel entscheidet nicht, welche der Löser trifft.")
    return "warning", (f"Feiner ist hier schlechter: Mit a, b, c ist B = {r.p_low} eindeutig und die Ausnutzbarkeit {r.loss_max} ({num(r.loss_max)}). "
                       f"Mit nur a, b lag sie bei jeder Lösung höchstens bei {coarse.loss_max} ({num(coarse.loss_max)}).")


def compare(chosen, fine):
    """'weniger', 'gleich' oder 'mehr': wie ausnutzbar die gewählte Zusammenfassung gegenüber J.Q.K ist."""
    if chosen < fine - C.TIE_TOLERANCE:
        return "weniger"
    if chosen > fine + C.TIE_TOLERANCE:
        return "mehr"
    return "gleich"


def verdict_group(group, chosen, fine, solver):
    """Verdikt der Kernfrage: die gewählte Zusammenfassung gegen J.Q.K; bei J.Q.K selbst gegen das volle Spiel (Ausnutzbarkeit 0)."""
    label = C.SOLVER_LABELS[solver]
    short = C.GROUP_SHORT[group]
    if group == C.FINE:
        return "info", (f"Selbst J.Q.K ist mit {num(chosen)} Chips je Hand ausnutzbar ({label}), weil die öffentliche Karte nur als Paar oder kein Paar gesehen wird. "
                        "Das volle Spiel, exakt gelöst, hat 0.")
    kind = compare(chosen, fine)
    if kind == "weniger":
        return "warning", (f"**Feiner ist hier nicht besser.** {short} ist gröber als J.Q.K und trotzdem weniger ausnutzbar: {num(chosen)} gegen {num(fine)} "
                           f"Chips je Hand ({label}).")
    if kind == "mehr":
        return "info", (f"Wie erwartet: {short} ist gröber als J.Q.K und hier ausnutzbarer: {num(chosen)} gegen {num(fine)} Chips je Hand ({label}).")
    return "info", f"{short} und J.Q.K liegen hier gleichauf: {num(chosen)} gegen {num(fine)} Chips je Hand ({label})."
