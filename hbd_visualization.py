"""Plotly-Abbildungen und die Kartenreihe. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

from fractions import Fraction as Fr

import plotly.graph_objects as go

import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)",
                      separators=",.")
    return lock_axes(fig)


def build_matrix(result):
    """Je Zug des Gegners eine Gerade (im kleinen Spiel vorhanden: durchgezogen, sonst gestrichelt), dazu das Minimum über alle Züge (volles Spiel)
    und die Lösungen des kleinen Spiels."""
    xs = [float(p) for p in M.breakpoints(M.ALL_MOVES)]
    fig = go.Figure()
    for move in M.ALL_MOVES:
        inside = move in result.moves
        fig.add_trace(go.Scatter(
            x=[0.0, 1.0], y=[float(M.line(move, Fr(0))), float(M.line(move, Fr(1)))], mode="lines",
            line=dict(color=C.COLOR_MOVES[move], width=3 if inside else 1.5, dash="solid" if inside else "dot"),
            name=f"Zug {move}" + ("" if inside else " (fehlt im kleinen Spiel)"), hoverinfo="skip"))
    full = [float(M.worst(p, M.ALL_MOVES)) for p in M.breakpoints(M.ALL_MOVES)]
    fig.add_trace(go.Scatter(x=xs, y=full, mode="lines", line=dict(color="rgba(128,128,128,0.45)", width=9), name="schlechtester Fall im vollen Spiel",
                             hovertemplate="B = %{x:.2f}: %{y:.2f}<extra></extra>"))
    lo, hi = float(result.p_low), float(result.p_high)
    y = float(result.value)
    fig.add_trace(go.Scatter(x=[lo, hi], y=[y, y], mode="markers+lines" if not result.unique else "markers",
                             marker=dict(size=12, color=C.COLOR_CHOSEN, symbol="diamond"), line=dict(color=C.COLOR_CHOSEN, width=6),
                             name="Lösung(en) des kleinen Spiels", hovertemplate="B = %{x:.3f}: Wert %{y:.2f}<extra></extra>"))
    fig.add_vline(x=float(M.solve(M.ALL_MOVES)[1]), line=dict(color="rgba(128,128,128,0.7)", width=1, dash="dash"),
                  annotation_text="Gleichgewicht voll (8/9)", annotation_position="top left")
    fig.update_xaxes(title_text="Anteil, mit dem die Zeile B gespielt wird", range=[0, 1])
    fig.update_yaxes(title_text="Auszahlung an die Zeile", range=[0, 10.5])
    return _base(fig, 380)


def build_bars(tables, solver, group):
    """Ausnutzbarkeit im vollen Spiel je Zusammenfassung (beide Sitze zusammen), dazu das volle Spiel mit 0."""
    labels = [f"{C.GROUP_SHORT[g]}" for g in C.GROUPS] + ["volles Spiel"]
    values = [ev.total(tables, g, solver) for g in C.GROUPS] + [0.0]
    colors = [C.COLOR_CHOSEN if g == group else (C.COLOR_FINE if g == C.FINE else C.COLOR_OTHER) for g in C.GROUPS] + [C.COLOR_OTHER]
    fig = go.Figure(go.Bar(x=labels, y=values, marker_color=colors, text=[ev.num(v) for v in values[:-1]] + ["0"], textposition="outside",
                           hovertemplate="%{x}: %{y:.2f} Chips je Hand<extra></extra>"))
    fig.update_yaxes(title_text="Ausnutzbarkeit (Chips je Hand)", range=[0, max(values) * 1.2])
    fig.update_xaxes(type="category")
    return _base(fig, 360)


RANKS = ("Bube", "Dame", "König")


def cards_html(group):
    """Kartenreihe: je Rang zwei Karten; ein Rahmen um jede Gruppe, die der Spieler nicht unterscheidet."""
    from_key = {"fein": ((0,), (1,), (2,)), "jq": ((0, 1), (2,)), "qk": ((0,), (1, 2)), "jqk": ((0, 1, 2),)}[group]
    card = ("<span style=\"display:inline-block;border:1px solid currentColor;border-radius:6px;padding:10px 8px;margin:0 3px;"
            "min-width:2.6rem;text-align:center;font-weight:600\">{}</span>")
    boxes = []
    for i, block in enumerate(from_key):
        cards = "".join(card.format(RANKS[r]) + card.format(RANKS[r]) for r in block)
        boxes.append(f"<span style=\"display:inline-block;border:3px solid {C.COLOR_GROUPS[i]};border-radius:10px;padding:8px 6px;margin:4px 6px\">{cards}</span>")
    return "<div style=\"margin:0 0 0.5rem 0\">" + "".join(boxes) + "</div>"


def seen_text(group):
    """Was der Spieler noch unterscheidet, als Satz."""
    words = {
        "fein": "Bube, Dame und König sind getrennt",
        "jq": "Bube und Dame sind eins; getrennt ist nur der König",
        "qk": "Dame und König sind eins; getrennt ist nur der Bube",
        "jqk": "alle drei Ränge sind eins: Der Spieler weiß von seiner Karte vor der öffentlichen Karte nichts",
    }
    return words[group]
