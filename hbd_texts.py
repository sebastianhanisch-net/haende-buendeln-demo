"""Texte der App: Einleitung, Erklärtexte, Annahmen und Formeln. Befundzahlen stehen in tests/test_claims.py."""

INTRO = """
**Stück der Reihe „Spiele mit verdeckter Information“.** Große Pokerspiele sind zu groß, um sie direkt zu rechnen. Ein Weg: **ähnliche Karten zusammenwerfen**, das kleine Spiel lösen und die Lösung im großen Spiel
spielen (man nennt das **Abstraktion**). Die naheliegende Erwartung: Je feiner man unterscheidet, desto besser. Die Demo prüft das an **Leduc-Poker** (sechs Karten) und an einem kleinen Matrixspiel zum Nachrechnen.
Gemessen wird die **Ausnutzbarkeit**: was die beste Antwort des Gegners über den Spielwert hinaus gewinnt, in Chips je Hand, beide Sitze zusammen. Ein Gleichgewicht des vollen Spiels hat 0.
Wie man ein Gleichgewicht bei verdeckten Karten überhaupt rechnet, zeigt die [verdeckte-information-demo](https://sebastianhanisch-verdeckte-information-demo.streamlit.app/).
Unten stehen die Ausklapper **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""

EXPLAINER = """
1. **Zusammenfassen:** Ein Spieler sieht von seiner Karte nur die **Gruppe** (etwa „Bube oder Dame“) und von der öffentlichen Karte nur **Paar oder kein Paar**. Damit hat das Spiel weniger Stellen zu entscheiden.
2. **Kleines Spiel lösen:** Beide Seiten sind zusammengefasst, das kleine Spiel wird zu Ende gerechnet.
3. **Zurück ins volle Spiel:** Jede Karte spielt die Strategie ihrer Gruppe. Dort wird gemessen, was die beste Antwort gewinnt, die alle Unterschiede sieht.
4. **Die Frage:** Ist eine feinere Zusammenfassung (J.Q.K, alle Ränge getrennt) im vollen Spiel immer weniger ausnutzbar als eine gröbere? Teil A zeigt im Kleinsten einen verwandten Mechanismus (dort fehlen nur dem Gegner Züge), Teil B zeigt in Leduc, dass die Antwort nein sein kann.
"""

LEDUC_RULES = """
**Leduc-Poker** (Regeln nach Waugh u. a. 2009, S. 4): sechs Karten, je zwei Buben, Damen und Könige. Jeder zahlt 1 Chip ein und bekommt eine private Karte; nach der ersten Setzrunde (Einsatz 2) wird eine
öffentliche Karte aufgedeckt, dann folgt die zweite Runde (Einsatz 4), je Runde höchstens zwei Erhöhungen. Ein Paar mit der öffentlichen Karte schlägt alles, sonst gewinnt der höhere Rang, bei gleichem Rang wird geteilt.
"""

PART_A_TEXT = """
**Ein verwandter Mechanismus im Kleinsten, mit einer anderen Art zu vereinfachen:** Hier werden nicht Karten zusammengeworfen, sondern **dem Gegner fehlen im kleinen Spiel Züge**. „Feiner“ heißt: Er bekommt einen davon zurück.
Das Spiel: Die Zeile wählt A oder B, der Gegner gleichzeitig a, b, c oder d; die Zahl geht an die Zeile, der Gegner will sie klein halten (Waugh u. a. 2009, Bild 1, S. 7).
"""

NOT_IN_THIS_DEMO = """
Pokerprogramme bündeln Hände automatisch (zum Beispiel nach ihrer Gewinnwahrscheinlichkeit) und vereinfachen auch die Einsatzhöhen. Beides rechnet diese Demo nicht. Waugh u. a. 2009 beschreiben beide Wege
(S. 5) und zeigen ähnliche Umkehrungen auch beim Weglassen von Einsatzhöhen (No-Limit Leduc, S. 5–6).
"""

ASSUMPTIONS_MARKDOWN = """
**Annahmen**
- Zwei Spieler, Nullsumme: Was der eine gewinnt, verliert der andere.
- Leduc-Poker mit drei Rängen je zwei Karten, Einsatzgrößen 2 und 4, höchstens zwei Erhöhungen je Runde.
- Eine Zusammenfassung wirft Ränge zusammen und zeigt von der öffentlichen Karte nur „Paar oder kein Paar“. Beide Spieler fassen gleich zusammen (außer in der Spalte „Gegner nicht zusammengefasst“).

**Grenzen**
- Vier Zusammenfassungen in einem Spiel mit sechs Karten. Wie häufig feiner schlechter ist, sagt die Demo nicht, auch nicht für große Pokerspiele.
- Ausnutzbarkeit heißt schlechtester Fall gegen einen Gegner, der die Strategie kennt. Gegen einen bestimmten anderen Spieler kann die Rangfolge anders sein.
- Teil A ist ein Matrixspiel, in dem Züge fehlen, nicht Karten; er zeigt einen verwandten Mechanismus im Kleinsten, nicht das Zusammenfassen von Händen.
- Automatisches Bündeln und das Vereinfachen von Einsatzhöhen sind nicht gerechnet.

**Bekannte Probleme und Unsicherheiten**
- „Bestes Gleichgewicht“ (die im vollen Spiel am wenigsten ausnutzbare Lösung des kleinen Spiels) kann man nur rechnen, wenn man das volle Spiel kennt. Selbst die beste Lösung von J.Q.K ist ausnutzbarer als die beste von JQ.K; welche Lösung ein Löser im groben Spiel trifft, kann trotzdem zählen (bei JQK liegt CFR⁺ mit 2,41 über der besten Lösung mit 2,28). Ein Verfahren für große Spiele ist es nicht.
- CFR+ ist ein Näherungsverfahren. Stört man die Auszahlungen um höchstens 10⁻¹², ändert sich die Summe nach 3 000 Schritten um höchstens 0,0004 Chips (fünf Störläufe je Zusammenfassung); die Richtung der Vergleiche blieb in allen Läufen gleich.
- Die Oberfläche ist nicht auf allen Geräten geprüft.
"""

MATH_MARKDOWN = r"""
**Lesehilfe.** Gegeben ist ein Zwei-Personen-Nullsummenspiel mit verdeckten Karten und eine Zusammenfassung α, die je Sitz sagt, welche Stellen der Spieler nicht unterscheidet. Gesucht ist, wie ausnutzbar die
im kleinen Spiel gerechnete Strategie im vollen Spiel ist.

| Symbol | Bedeutung |
|---|---|
| *σ*₀, *σ*₁ | Strategie des ersten und zweiten Sitzes (Wahrscheinlichkeit je Entscheidung) |
| *u*(*σ*₀, *σ*₁) | erwartete Auszahlung an den ersten Sitz, der zweite bekommt das Negative |
| *v* | Spielwert: was der erste Sitz im Gleichgewicht erhält |
| *ε* | Ausnutzbarkeit |
| α | Zusammenfassung; α′ verfeinert α, wenn jede Gruppe von α′ in einer Gruppe von α liegt |

**Ausnutzbarkeit** (beide Sitze zusammen, Chips je Hand):

$$\varepsilon(\sigma_0,\sigma_1)=\Big(\max_{\sigma_0'}u(\sigma_0',\sigma_1)-v\Big)+\Big(\max_{\sigma_1'}\big(-u(\sigma_0,\sigma_1')\big)+v\Big)$$

**Zurückheben:** Im vollen Spiel wählt Sitz *i* bei der Karte *c* die Wahrscheinlichkeiten der Gruppe von *c* (und, nach der öffentlichen Karte, des Falls Paar oder kein Paar).

**Bestes Gleichgewicht** eines Sitzes (hier Sitz 0) in der Sequenzform (Realisierungsplan *x*, *Ex* = *e*; *A* Auszahlungsmatrix, *F* Nebenbedingungen des Gegners; Index G: Gegner voll, Index a: Gegner zusammengefasst;
*M* ordnet die Sequenzen dem kleinen Spiel zu, *t* ist der Wert des kleinen Spiels):

$$\max_{x,q,r}\ q_0\quad\text{s.\,t.}\quad F_G^{\top}q\le A_G^{\top}x,\qquad F_a^{\top}r\le A_a^{\top}Mx,\qquad r_0\ge t,\qquad Ex=e,\ x\ge 0$$

Unter allen Lösungen des kleinen Spiels (Bedingungen mit *r*) wird die genommen, die gegen den vollen Gegner am meisten sichert (Waugh u. a. 2009, Gleichung 15 und Satz 4, S. 6).

**Das Gesetz** (Satz 3, S. 4): Ist der Gegner nicht zusammengefasst und verfeinert man nur die eigene Zusammenfassung, kann die Ausnutzbarkeit bei genau gelösten kleinen Spielen nicht steigen. Der Grund: Die
feinere Fassung erlaubt jede Strategie der gröberen, also ist der Wert des kleinen Spiels mindestens so groß. Fasst auch der Gegner zusammen, gilt das nicht mehr.

**Literatur.** Waugh, Schnizlein, Bowling und Szafron, *Abstraction Pathologies in Extensive Games*, AAMAS 2009.
"""
