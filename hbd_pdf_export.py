"""PDF mit den angezeigten Ergebnissen (fpdf2). Nur Latin-1-Zeichen: keine Gedankenstriche, kein hochgestelltes Plus."""

from fpdf import FPDF

import hbd_constants as C
import hbd_evaluation as ev
import hbd_matrix as M


def _text(s):
    return s.replace("⁺", "+").replace("–", "-").replace("**", "").replace("„", '"').replace("“", '"').replace("⁻", "^-").replace("¹", "1").replace("²", "2")


def build_pdf(settings, tables):
    r = M.analyse(settings.moves)
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    def line(txt, size=11, style="", gap=6):
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(0, gap, _text(txt), new_x="LMARGIN", new_y="NEXT")

    line("Ähnliche Hände zusammenfassen: ist feiner immer besser?", 15, "B", 8)
    line(f"Einstellungen: Züge im kleinen Spiel {C.MOVE_LABELS[settings.moves]}, Zusammenfassung {C.GROUP_SHORT[settings.group]} ({C.GROUP_WORDS[settings.group]}), "
         f"Lösungsweg {C.SOLVER_LABELS[settings.solver]}.")
    pdf.ln(2)
    line("Teil A: Matrixspiel", 12, "B")
    rng = f"{r.p_low}" if r.unique else f"{r.p_low} bis {r.p_high}"
    loss = f"{r.loss_max}" if r.loss_min == r.loss_max else f"{r.loss_min} bis {r.loss_max}"
    line(f"Lösung: B-Anteil {rng}, Wert des kleinen Spiels {r.value}. Ausnutzbarkeit im vollen Spiel: {loss}.")
    line(ev.verdict_matrix(r)[1])
    pdf.ln(2)
    line("Teil B: Leduc (Ausnutzbarkeit in Chips je Hand, beide Sitze zusammen)", 12, "B")
    for row in ev.table_rows(tables, settings.solver):
        line(f"{row['Zusammenfassung']}: erster Sitz {row['erster Sitz']}, zweiter Sitz {row['zweiter Sitz']}, zusammen {row['zusammen']}; "
             f"Gegner nicht zusammengefasst {row['Gegner nicht zusammengefasst']}.")
    line("Volles Spiel, exakt gelöst: 0.")
    chosen, fine = ev.total(tables, settings.group, settings.solver), ev.total(tables, C.FINE, settings.solver)
    line(ev.verdict_group(settings.group, chosen, fine, settings.solver)[1])
    pdf.ln(4)
    line("Quelle: Waugh, Schnizlein, Bowling, Szafron, Abstraction Pathologies in Extensive Games, AAMAS 2009. Portfolio-Demo, sebastianhanisch.net.", 9)
    return bytes(pdf.output())
