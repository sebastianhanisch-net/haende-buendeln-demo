# Ähnliche Hände zusammenfassen: ist feiner immer besser? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-haende-buendeln-demo.streamlit.app/)**

Stück der Reihe **„Spiele mit verdeckter Information“** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Ausgangspunkt ist die [`verdeckte-information-demo`](https://github.com/sebastian-hanisch/verdeckte-information-demo) (wie man ein Gleichgewicht bei verdeckten Karten rechnet). Zwei Nachbarstücke rechnen ein großes Spiel **in Teilen**: [„Den Rest neu lösen“](https://sebastianhanisch-teilspiel-demo.streamlit.app/) und [„Nicht bis zum Ende rechnen“](https://sebastianhanisch-tiefengrenze-demo.streamlit.app/). Dieses Stück rechnet das Spiel stattdessen **kleiner**: ähnliche Karten werden zusammengeworfen (**Abstraktion**).

## Warum dieses Problem

Große Pokerspiele sind zu groß, um sie direkt zu rechnen. Ein Weg: ähnliche Karten zusammenwerfen, das kleine Spiel rechnen und die Lösung im großen Spiel spielen. Waugh u. a. (2009, S. 1) nennen das den Standardweg und stellen die naheliegende Erwartung in Frage: Wer feiner unterscheidet, spielt im vollen Spiel besser.

## Kernfrage

*Ist eine feinere Zusammenfassung ähnlicher Hände immer besser?* Nein: Wird auch beim Gegner zusammengefasst, kann die feinere Fassung im vollen Spiel ausnutzbarer sein als die gröbere. In Leduc-Poker ist die gröbere Fassung **Bube und Dame zusammen (JQ.K)** im vollen Spiel mit **0,98** Chips je Hand ausnutzbar, die feinere **alle drei getrennt (J.Q.K)** mit **1,28** (jeweils bestes Gleichgewicht; mit CFR⁺ 1,29). Dies ist ein Gegenbeispiel, keine Aussage darüber, wie häufig so etwas vorkommt.

## Befunde und Korrekturen gegenüber dem Plan

Der Plan (`PLAN-04`, gegengelesen) hält in seiner Kernaussage; die Werte von Teil B (bestes Gleichgewicht und CFR⁺) und die Brüche von Teil A sind mit dem Code der Demo neu gerechnet und stimmen mit denen des Plans überein. Abweichungen:

- **Ergänzt:** die Spalte „Gegner nicht zusammengefasst“ (nur die eigene Seite vergröbert). Sie zeigt die Gegenprobe zum Gesetz von Waugh u. a. (Satz 3) direkt in der App. Im Plan stand sie nur als Test.
- **Ergänzt:** eine Abbildung zum Matrixspiel (die Geraden der vier Züge wie in Bild 2 der Arbeit).
- **Nicht übernommen:** die Zählung „0 von 2 838 Paaren“ aus der Vormessung. Sie stammt aus einer anderen Familie von Zusammenfassungen (öffentliche Karte mit Rang), die diese Demo nicht rechnet. Die Demo prüft Satz 3 an den fünf Zerlegungen der drei Ränge.
- **Rundungsprobe (vor dem Bau verlangt):** Fünf Läufe mit um höchstens 10⁻¹² gestörten Auszahlungen ändern die CFR⁺-Summen nach 3 000 Schritten um höchstens 0,0004 Chips; bei J.Q.K am meisten (1,2880 bis 1,2884). Die Richtung aller Vergleiche bleibt.

## Modell

**Leduc-Poker** (Regeln nach Waugh u. a. 2009, S. 4): sechs Karten, je zwei Buben, Damen und Könige; Anfangseinsatz 1; Runde 1 mit Einsatzgröße 2, dann eine öffentliche Karte und Runde 2 mit Einsatzgröße 4; je Runde höchstens zwei Erhöhungen; ein Paar mit der öffentlichen Karte schlägt alles, sonst der höhere Rang, bei gleichem Rang wird geteilt. Der volle Baum hat 1 939 Knoten und 144 Informationsmengen je Sitz; der Spielwert für den ersten Sitz ist −0,0856 Chips je Hand.

**Zusammenfassen:** Ein Spieler sieht von seiner Karte nur die Gruppe und von der öffentlichen Karte nur **Paar oder kein Paar**. Deshalb verliert auch J.Q.K etwas, obwohl alle drei Ränge getrennt sind.

**Verfahren in drei Schritten:** (1) beide Sitze zusammenfassen, (2) das kleine Spiel rechnen, (3) jede Karte im vollen Spiel die Strategie ihrer Gruppe spielen lassen und dort die beste Antwort messen.

**Ausnutzbarkeit** ist, was die beste Antwort des Gegners über den Spielwert hinaus gewinnt, in Chips je Hand, **beide Sitze zusammen**. Ein Gleichgewicht des vollen Spiels hat 0.

**Teil A** ist ein Matrixspiel (Waugh u. a., Bild 1, S. 7): Die Zeile wählt A oder B, der Gegner gleichzeitig a, b, c oder d.

| | a | b | c | d |
|---|---|---|---|---|
| A | 7 | 2 | 8 | 0 |
| B | 7 | 10 | 5 | 6 |

Hier wird mit einer anderen Art vereinfacht: **Im kleinen Spiel fehlen dem Gegner Züge**; „feiner“ heißt, er bekommt einen davon zurück. Das Teil-A-Beispiel zeigt einen verwandten Mechanismus, nicht das Zusammenfassen von Händen. Die Ausnutzbarkeit ist dort nur die der Zeile (ein Spieler), gemessen gegen den Wert 16/3 des vollen Spiels.

## Methodik

- **Kleines Spiel:** Sequenzform als lineares Programm (HiGHS) bzw. CFR⁺ (Regret Matching⁺, lineare Mittelung, 3 000 Schritte, abwechselnd) auf dem Baum mit den zusammengefassten Informationsmengen.
- **Bestes Gleichgewicht:** Unter allen Lösungen des kleinen Spiels die, die im vollen Spiel am wenigsten verliert; ein lineares Programm mit zwei Gegnern (voll und zusammengefasst, Waugh u. a. Gleichung 15 und Satz 4, S. 6). Man braucht dafür das volle Spiel. Selbst die beste Lösung von J.Q.K ist ausnutzbarer als die beste von JQ.K. Welche Lösung ein Löser im groben Spiel trifft, zählt trotzdem: Bei JQ.K gibt es auch Lösungen, die im vollen Spiel schlechter sind als die beste von J.Q.K.
- **Bewertung:** die gehobene Strategie beider Sitze im vollen Spiel; beste Antwort durch einen Durchlauf des Baums.
- **Gegner nicht zusammengefasst:** Spielwert des Sitzes minus Wert des Spiels, in dem nur dieser Sitz zusammengefasst ist.
- **Vorgerechnet:** `tools/make_grid.py` schreibt `data/tables.json` mit Erzeuger-Hash; Teil A rechnet die App selbst, in Brüchen.
- **Code:** Spielbaum, CFR, beste Antwort, Sequenzform und SplitMix64 sind wörtliche Kopien der Module der Wurzeldemo (`tests/test_copies.py`).

## Befunde (gemessen, keine Behauptungen)

Ausnutzbarkeit im vollen Spiel, Chips je Hand, beide Sitze zusammen (in der Tabelle je Sitz und als Summe; Tests `test_claims.py`).

| Zusammenfassung | Informationsmengen je Sitz | bestes Gleichgewicht (erster + zweiter) | CFR⁺ 3 000 (erster + zweiter) | Gegner nicht zusammengefasst |
|---|---|---|---|---|
| J.Q.K (alle getrennt) | 99 | **1,28** (0,72 + 0,56) | **1,29** (0,73 + 0,56) | 0,22 |
| JQ.K (Bube und Dame zusammen) | 66 | **0,98** (0,54 + 0,44) | **0,98** (0,54 + 0,43) | 0,34 |
| J.QK (Dame und König zusammen) | 66 | **1,48** (0,88 + 0,60) | **1,49** (0,88 + 0,61) | 0,44 |
| JQK (alle zusammen) | 33 | **2,28** (1,42 + 0,86) | **2,41** (1,49 + 0,92) | 0,80 |

- **Gegenbeispiel:** JQ.K ist gröber als J.Q.K und trotzdem weniger ausnutzbar, auf beiden Lösungswegen und für jeden der beiden Sitze einzeln. CFR⁺ zeigt die Richtung auch nach 100 Schritten (0,94 gegen 1,12) und nach 1 000 Schritten (0,97 gegen 1,28).
- **Wie erwartet:** J.QK und JQK sind ausnutzbarer als J.Q.K.
- **Gesetz (Waugh u. a., Satz 3, S. 4):** Ist der Gegner nicht zusammengefasst, ist feiner nie schlechter (bei genau gelöstem kleinem Spiel). Die Spalte „Gegner nicht zusammengefasst“ zeigt das für die vier Fassungen; der Test prüft alle sieben Paare feiner/gröber unter den fünf Zerlegungen der drei Ränge, für jeden Sitz.
- **Übereinstimmung mit der Literatur** (erster Sitz allein, 1 mb/h = 0,002 Chips): bestes Gleichgewicht 358,6 (J.Q.K), 272,2 (JQ.K), 440,6 (J.QK) und 710,2 mb/h (JQK), wie in Tabelle 3 der Arbeit (S. 7). Mit dem Gegner im vollen Spiel 55,2, 69,0, 126,3 und 219,3 mb/h, wie in Tabelle 1 (S. 5).
- **Volles Spiel:** exakt gelöst 0; CFR⁺ kommt dort nach 3 000 Schritten auf 0,0001.

**Teil A** (Brüche):

| Züge im kleinen Spiel | Anteil B | Wert des kleinen Spiels | Ausnutzbarkeit im vollen Spiel |
|---|---|---|---|
| a, b | jedes B von 5/8 bis 1 | 7 | 0 bis 19/12 (1,58) |
| a, b, c | 6/11 | 70/11 | 68/33 (2,06) |
| alle | 8/9 | 16/3 | 0 |

Mit a, b, c ist die Lösung eindeutig und schlechter als **jede** Lösung mit a, b (68/33 > 19/12). Unter den Lösungen mit a, b ist auch die richtige (B = 8/9); der zusätzliche Zug c nimmt sie heraus.

## Ehrliche Grenzen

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

## Literatur

Waugh, Schnizlein, Bowling, Szafron, [Abstraction Pathologies in Extensive Games](https://poker.cs.ualberta.ca/publications/AAMAS09-abstraction.pdf), AAMAS 2009 (Volltext gelesen; Leduc-Regeln S. 4, Satz 3 S. 4, Tabelle 1 S. 5, Satz 4 S. 6, Tabelle 3 und Bild 1 S. 7). Die Zahlen dieser Demo sind selbst gerechnet; die Werte oben werden mit der Arbeit verglichen.

## Tests

**156 Tests** (`pytest tests -q`), seriell rund 4 Minuten auf Windows mit Python 3.14.

- **Orakel (`test_oracle_haende_buendeln.py`, `oracle_leduc.py`):** ein zweites Leduc ohne Demo-Module (eigener Baum, eigene Sequenzform, eigene beste Antwort) für bestes Gleichgewicht und „Gegner nicht zusammengefasst“, die Bewertung gehobener Strategien, Satz 3 auf allen Paaren; das Matrixspiel gegen HiGHS und ein Raster.
- **Messreihen (`test_measurements.py`):** Erzeuger-Hash, lineare Programme neu gerechnet, CFR⁺ als Band, perfektes Erinnern in jedem zusammengefassten Baum.
- **Claims (`test_claims.py`):** jede Ergebniszahl dieser README und der App-Texte.
- **Verdikte, Presets, Randfälle** (`test_verdicts.py`, `test_presets.py`, `test_edge_cases.py`).
- **Oberfläche** (`test_app.py`, `test_layout.py`, `test_footer.py`, `test_modul_frisch.py`, `test_runtime_imports.py`, `test_copies.py`): alle Kombinationen der drei Auswahlen, Permalink, PDF, Presets, Footer, Kopietest.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `data/tables.json` | vorgerechnete Zahlen zu Teil B mit Erzeuger-Hash |
| `hbd_abstraktion.py` | Zusammenfassen, Zurückheben, bestes Gleichgewicht, CFR⁺, Rundungsprobe |
| `hbd_cfr.py`, `hbd_games.py`, `hbd_rng.py`, `hbd_seqform.py`, `hbd_strategy.py`, `hbd_tree.py` | wörtliche Kopien aus der Wurzeldemo |
| `hbd_constants.py` | Matrix, Zusammenfassungen, Presets, Konstanten |
| `hbd_evaluation.py` | Tabellen laden, Zeilenbauer, Verdikte |
| `hbd_layout.py` | fester Kopf |
| `hbd_matrix.py` | Teil A in Brüchen |
| `hbd_pdf_export.py` | PDF |
| `hbd_presets.py` | Permalink, Presets |
| `hbd_texts.py` | Texte der App |
| `hbd_visualization.py` | Abbildungen und Kartenreihe |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu |
| `tools/make_grid.py` | rechnet `data/tables.json` neu (ein Prozess) |
| `requirements.txt`, `requirements-dev.txt` | Bibliotheken |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

- **Automatisches Bündeln** (zum Beispiel nach Gewinnwahrscheinlichkeit) und das **Vereinfachen von Einsatzhöhen**: echte Pokerprogramme tun beides; Waugh u. a. beschreiben die Wege (S. 5) und zeigen ähnliche Umkehrungen beim Weglassen von Einsatzhöhen in No-Limit-Leduc (S. 5–6).
- **Bube und König zusammen:** eine fünfte Zerlegung, die keine benachbarten Ränge zusammenwirft; sie steht nur im Test zu Satz 3.
- **Häufigkeit** solcher Fälle: nicht gemessen.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die Linux-CI läuft mit Python 3.12. Die Zahlen zu Teil B rechnet `python tools/make_grid.py` neu (ein Prozess, etwa zehn Minuten auf dem Rechner der Messung).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy, SciPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
