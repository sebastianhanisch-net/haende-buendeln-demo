"""Ähnliche Hände zusammenfassen: ist feiner immer besser? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück der Reihe „Spiele mit verdeckter Information“. Leduc-Poker: Ränge werden zusammengeworfen, das kleine Spiel gerechnet (bestes Gleichgewicht oder CFR⁺) und im vollen
Spiel gemessen (Ausnutzbarkeit); dazu das Matrixspiel von Waugh u. a. in Brüchen.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import pandas  # noqa: F401  (vor Plotly laden: beim Kaltstart sah Plotly sonst ein halb geladenes pandas)
import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M
import hbd_pdf_export as PDF
import hbd_texts as T
import hbd_visualization as Z
from hbd_layout import dunkles_design, kopf_css
from hbd_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    settings_from_state,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Ähnliche Hände zusammenfassen – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _tables():
    return ev.load_tables()


def show(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in hbd_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Ähnliche Hände zusammenfassen: ist feiner immer besser?")
st.markdown(T.INTRO)

with st.expander("So funktioniert das Zusammenfassen", expanded=True):
    st.markdown(T.EXPLAINER)
    st.markdown(T.LEDUC_RULES)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Teil A (Matrixspiel)**")
    st.radio("Züge des Gegners im kleinen Spiel", list(C.MOVE_SETS), key="moves_radio", format_func=C.MOVE_LABELS.get,
             help="Welche seiner vier Züge der Gegner im kleinen Spiel hat. Mit allen vieren ist es das volle Spiel.")
    st.markdown("**Teil B (Leduc)**")
    st.selectbox("Zusammenfassung", list(C.GROUPS), key="group_select", format_func=lambda g: f"{C.GROUP_SHORT[g]}: {C.GROUP_WORDS[g]}",
                 help="Welche Ränge der Spieler nicht unterscheidet. J.Q.K unterscheidet alle drei; der Punkt trennt die Gruppen.")
    st.radio("Lösungsweg", list(C.SOLVERS), key="solver_radio", format_func=C.SOLVER_LABELS.get,
             help="CFR+ nähert ein Gleichgewicht des kleinen Spiels Schritt für Schritt an. Das beste Gleichgewicht ist die am wenigsten ausnutzbare Lösung des kleinen Spiels; es setzt das volle Spiel voraus.")

settings = settings_from_state()
sync_query_params(settings)

tables = _tables()
if tables["hash"] != ev.tables_hash():
    st.warning("Die vorgerechneten Zahlen (data/tables.json) passen nicht mehr zum Rechenkern; sie müssen mit tools/make_grid.py neu gerechnet werden.")

# --- Kartenreihe ---------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🃏 Welche Karten werden zusammengeworfen?")
st.html(Z.cards_html(settings.group))
info = tables["groups"][settings.group]["info"][0]
st.markdown(
    f"**{C.GROUP_SHORT[settings.group]}:** {Z.seen_text(settings.group)}. Von der öffentlichen Karte sieht der Spieler nur **Paar oder kein Paar**. "
    f"Damit hat er **{ev.thousands(info)}** Informationsmengen (Stellen, an denen er entscheidet) statt **{ev.thousands(tables['info_full'][0])}** im vollen Spiel."
)

# --- Teil A --------------------------------------------------------------------------------------------------------------------------------------

st.markdown("## ✏️ Teil A: ein verwandter Mechanismus im Kleinsten, von Hand")
st.markdown(T.PART_A_TEXT)
r = M.analyse(settings.moves)

header = "| Zeile / Gegner | " + " | ".join(f"**{m}**" if m in settings.moves else f"~~{m}~~" for m in M.ALL_MOVES) + " |"
body = "".join(
    f"\n| **{row}** | " + " | ".join(str(C.MATRIX[m][i]) if m in settings.moves else f"~~{C.MATRIX[m][i]}~~" for m in M.ALL_MOVES) + " |"
    for i, row in enumerate(("A", "B"))
)
st.markdown(header + "\n|---|---|---|---|---|" + body)
st.caption("Durchgestrichen: dieser Zug fehlt dem Gegner im kleinen Spiel.")

c1, c2, c3 = st.columns(3)
c1.metric("B-Anteil im kleinen Spiel", f"{r.p_low}" if r.unique else f"{r.p_low} bis {r.p_high}")
c2.metric("Wert des kleinen Spiels", ev.num(r.value))
c3.metric("Ausnutzbarkeit im vollen Spiel", f"{r.loss_max}" if r.loss_min == r.loss_max else f"{r.loss_min} bis {r.loss_max}",
          help="Verlust der Zeile gegenüber dem Wert des vollen Spiels (16/3), wenn der Gegner alle vier Züge hat.")
st.plotly_chart(Z.build_matrix(r), width="stretch", key="matrix_chart")
show(ev.verdict_matrix(r))
st.caption("Hier gilt die Ausnutzbarkeit nur für die Zeile (ein Spieler). Von Hand: Die Linien b und c schneiden sich bei 2 + 8p = 8 − 3p, also p = 6/11.")

# --- Teil B --------------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎲 Teil B: Leduc-Poker")
st.markdown(
    f"Ausnutzbarkeit im **vollen** Spiel, Chips je Hand, beide Sitze zusammen, **{C.SOLVER_LABELS[settings.solver]}**. Jede Zusammenfassung sieht von der öffentlichen Karte "
    "nur Paar oder kein Paar; deshalb ist auch J.Q.K nicht das volle Spiel."
)
st.plotly_chart(Z.build_bars(tables, settings.solver, settings.group), width="stretch", key="bars_chart")
st.dataframe(ev.table_rows(tables, settings.solver), hide_index=True, width="stretch")
st.caption(
    "Spalte „Gegner nicht zusammengefasst“: nur die eigene Seite ist zusammengefasst, der Gegner sieht seine Karte und die öffentliche Karte ganz (Summe beider Sitze). "
    "Dort ist J.Q.K unter den vier Fassungen die am wenigsten ausnutzbare, wie Satz 3 (Waugh u. a.) es verlangt."
)

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Ist die feinere Zusammenfassung immer besser?")
chosen, fine = ev.total(tables, settings.group, settings.solver), ev.total(tables, C.FINE, settings.solver)
m1, m2 = st.columns(2)
if settings.group == C.FINE:
    m1.metric("J.Q.K (alle getrennt)", ev.num(chosen), delta=f"{ev.num(chosen)} gegen das volle Spiel", delta_color="inverse")
    m2.metric("volles Spiel, exakt gelöst", "0", delta="Referenz", delta_color="off")
else:
    diff = chosen - fine
    m1.metric(f"{C.GROUP_SHORT[settings.group]} (gewählt)", ev.num(chosen), delta=f"{'+' if diff > 0 else ''}{ev.num(diff)} gegen J.Q.K", delta_color="inverse")
    m2.metric("J.Q.K (feiner)", ev.num(fine), delta="Referenz", delta_color="off")
show(ev.verdict_group(settings.group, chosen, fine, settings.solver))

if st.button("📄 PDF erstellen", key="pdf_button"):
    st.session_state["pdf_bytes"] = (settings, PDF.build_pdf(settings, tables))
stored = st.session_state.get("pdf_bytes")
if stored and stored[0] == settings:
    st.download_button("PDF herunterladen", stored[1], file_name="haende-buendeln.pdf", mime="application/pdf", key="pdf_download")

st.markdown("---")

# --- Grenzen und Formeln -------------------------------------------------------------------------------------------------------------------------

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(T.ASSUMPTIONS_MARKDOWN)
    st.markdown(T.NOT_IN_THIS_DEMO)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.MATH_MARKDOWN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
