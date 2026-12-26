# Wythoff: der Goldene Schnitt im Spiel – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-wythoff-demo.streamlit.app/)**

Stück der Reihe **Kombinatorische Spiele** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Kante zur Nim-Demo der Reihe (`nim-summe-demo`): *Kontrast*, das Spiel ist Nim mit zwei Haufen plus ein Diagonalzug, und der Ausgang folgt nicht mehr der Nim-Summe. Die Spiele selbst sind das Vehikel (keine Logistikkulisse); es gibt keine Zufallsdaten und keinen Zufalls-Seed, weil alle Stellungen aufgezählt werden. Keine Beratung.

Repo: `github.com/sebastianhanisch-net/wythoff-demo`. App-Adresse: `sebastianhanisch-wythoff-demo`.

## Kernfrage

Beim **Wythoff-Spiel** (Normalspiel, zwei Haufen, Zug aus einem Haufen oder gleich viele Steine aus beiden) sind die Stellungen, in denen der Ziehende verliert (P), die Paare (⌊kφ⌋, ⌊kφ⌋ + k) des Goldenen Schnitts und ihre Spiegelungen, so besagt es der Satz von Wythoff (1907, hier nach Nivasch 2009, Satz 1.1). Die Demo **misst**, wie weit das reicht und was daneben schiefgeht: Die Stellung zerfällt nicht in zwei Nim-Haufen (die Nim-Summe versagt), die Grundy-Werte wachsen mit der Haufengröße, und die Zeilen der Grundy-Tabelle sind im Fenster additiv periodisch.

## Befunde und Korrekturen gegenüber dem Plan

Alle Zahlen wurden im Bau neu gemessen (Plan: Vormessung). Gleich geblieben sind die Kernzahlen; abweichend oder neu:

* **Mediane bei gerader Startzahl:** Der Plan nannte bei n = 40 für P-Starts („große Züge zuerst“) den Median 185 und bei n = 60 den Wert 417 (oberer mittlerer Wert). Hier gilt der übliche Median (Mittel der beiden mittleren Werte): 167,0 und 382,0. Mittelwerte und Maxima sind unverändert.
* **Zeilen 13 bis 28:** Der Plan hatte sie nur aus der Vormessung (nicht von Leser B nachgerechnet). Der Bau rechnet alle 29 Zeilen im Fenster 300 000 neu (gleiche Paare) und findet die Zeilen 13 bis 28 zusätzlich mit demselben Code in einem anderen Fenster (6 000) wieder (Test; keine unabhängige Implementierung).
* **Experiment 3 ist weiter live als geplant:** Alle Zeilen 0 bis 28 mit Fenstern bis 4 000 werden live gerechnet (Zeile 28 mit Fenster 4 000: 0,4 s, ein Lauf, Messung dieser README, nicht im Test), eingefroren ist nur das Fenster 300 000. Grenze des Reglers: Für die Zeilen 21 bis 28 (Periode 768) ist im ganzen Reglerbereich (Fenster 100 bis 4 000) kein Fenster entschieden, weil 3·768 = 2 304 größer ist als die halbe Fensterlänge höchstens 2 000 (Test); dort ändert der Fensterregler am Verdikt nichts („nicht entschieden im Fenster“), nur die Kurve. Entschieden werden diese Zeilen erst im eingefrorenen Fenster 300 000.
* **Variante c, Nachbarn:** Der Plan führte c = 1 und c = 2 beide mit 201 P-Stellungen und 2 Beatty-Paaren. Hier sind die P-Mengen bei Haufen ≤ 300 **gleich**; alle anderen benachbarten c von 0 bis 21 unterscheiden sich. „Jede Variante weicht von der Nachbarvariante ab“ gilt also nicht für (1, 2).
* **Zählweise „Beatty-Paare“ in Experiment 5:** Gezählt werden Stellungen der Vorhersage ((0, 0) und die Paare); (0, 0) steht in der Zahl (c = 0: 1 von 301). Die Einschränkung wirkt erst bei sehr großem c nicht mehr: bei Haufen ≤ 60 ist die P-Menge erst ab c = 59 gleich der klassischen.
* **Regler:** Gitter n ≥ 40 und Stellung höchstens 40 (damit jede Stellung im Gitter liegt; der Plan sah n ab 10 vor).

## Modell

Zwei Haufen (a, b). Zug: beliebig viele (mindestens 1) Steine aus **einem** Haufen oder gleich viele (mindestens 1, höchstens min(a, b)) aus **beiden**. Normalspiel: Wer nicht ziehen kann, verliert. Unparteiisch und endlich, also gilt Sprague–Grundy (jede Stellung ist gleichwertig zu einem Nim-Haufen). Misère-Wythoff ist nicht Teil der Demo und nicht gemessen. Formeln: Expander „📐 Mathematische Formulierung“.

## Methodik

* **Wahrheit (Orakel gegen die Definition):** Der Ausgang jeder Stellung kommt aus der Rückwärtsinduktion mit **expliziter Optionenliste** (`wyt_game.p_set`), ohne mex, XOR und Formel. Die schnelle Fassung derselben Definition mit Zeilen-, Spalten- und Diagonalmarken (`p_set_flags`) rechnet das Gitter bis Haufen ≤ 600; sie ist nur bis Haufen ≤ 60 im Test gleich der Optionenliste, darüber nur gegen die Beatty-Vorhersage verglichen.
* **Grundy-Werte:** mex über Zeile, Spalte und Diagonale (Bitmasken) gegen die Wahrheit **ohne mex**: G(a, b) ist das eine h, für das (a, b, h) im Produktspiel mit einem Nim-Haufen h eine P-Stellung ist (im Test für alle 441 Zellen mit Haufen ≤ 20).
* **Beatty-Paare:** exakt mit ganzzahliger Wurzel, ⌊kφ⌋ = (k + isqrt(5k²)) // 2; Gegenprobe mit `decimal` (60 Stellen) und mit der mex-Konstruktion (a_k = kleinste noch nicht benutzte Zahl, b_k = a_k + k).
* **Zeilenperioden (Regel für „beobachtet“):** Die zweite Hälfte des Fensters hat von D(y) = G(x, y) − y eine kleinste Periode p (Randfunktion); „beobachtet“ nur, wenn 3p höchstens so groß ist wie die Länge dieser Hälfte; die Vorperiode ist der Anfang des längsten p-periodischen Rests im ganzen Fenster. Sonst „nicht entschieden im Fenster“, nie „nicht periodisch“. Die frühere Regel „Rest mindestens drei Perioden“ lieferte falsche Paare (Zeile 6, Fenster 76: (73, 1) statt (37, 12)); ein Test findet diesen eingebauten Fehler.
* **Suche:** Abbruch beim ersten Gewinnzug, Zwischenspeicher je Anfrage, Symmetrie (a ≤ b); Zähleinheit **besuchte Stellungen**. Zwei Zugreihenfolgen (große Züge zuerst, kleine Züge zuerst); beide sind eine Wahl, keine Fairness. Die Formel ist eine andere Einheit (eine ganzzahlige Wurzel je Frage, „Formelauswertung“) und steht nie in derselben Spalte.
* **Regelvarianten:** Diagonalzug nur bis c; Fraenkel-Variante (aus beiden Haufen k bzw. l mit |k − l| < α), jeweils eine schnelle und eine streng definitionsgemäße Fassung.
* **Eingefroren** (`data/wyt_frozen.json`, Erzeuger `tools/wyt_make_tables.py`, `--check` rechnet neu und vergleicht): Haufen ≤ 600, Grundy-Kennzahlen bis 600, Zeilen 0 bis 28 im Fenster 300 000, Suche für n = 10 bis 60 (live nur bis 40), erste Abweichung des abgeschnittenen φ bis k = 3 000 000.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen der Tabelle wurden in diesem Stand neu gemessen und stehen in `tests/test_claims.py` (Zahl → Test: siehe die Tests `test_befund_*`); die Laufzeiten unter „Ehrliche Grenzen“ und die Vergleiche mit dem Plan stehen nicht darin. Normalspiel, klassische Zugregel, wenn nichts anderes steht.

| Frage | Befund (Zähleinheit, Bedingung) |
|---|---|
| P-Stellungen gleich Beatty-Paaren? | Haufen ≤ 600: 361 201 Zellen, 459 P-Stellungen = 1 + 2·229 Beatty-Paare mit Spiegelungen, Vorhersage gleich Wahrheit (Marken-Fassung); Haufen ≤ 60: 47 P-Stellungen, Optionenliste und Marken gleich; Haufen ≤ 120: 46 Paare. |
| Wo kippt kurz gerundetes φ? | Auf d Stellen abgeschnitten weicht φ erstmals bei k = 13 (d = 1, 2), 233 (3, 4), 610 (5), 1 597 (6), 4 181 (7), 10 946 (8), 28 657 (9), 196 418 (10), 514 229 (11), 1 346 269 (12) ab; alle Fibonacci-Zahlen (Beobachtung, die Deutung ist nicht geprüft). Ein double-φ weicht bis k = 3 000 000 bei ⌊kφ⌋ nie ab. |
| Folgt G der Nim-Summe? | Anteil der Zellen mit G = a XOR b (Haufen ≤ n): n = 20: 65 von 441 (14,74 %); 40: 153 von 1 681 (9,10 %); 80: 347 von 6 561 (5,29 %); 160: 717 von 25 921 (2,77 %); 260: 1 259 von 68 121 (1,85 %); 400: 2 037 von 160 801 (1,27 %); 600: 3 131 von 361 201 (0,87 %). In diesen n sinkt der Anteil. Ohne Diagonalzug sind es 100 % (Haufen ≤ 60). |
| Wie wächst G? | Größter Grundy-Wert bei Haufen ≤ n: 31 (n = 20), 62 (40), 123 (80), 240 (160), 401 (260), 609 (400), 910 (600), also 1,500 bis 1,550 mal n (kein fester Wert); G > a + b in 0 Zellen (so muss es sein: G ≤ a + b ist ein Satz, Landman 2002, Lemma 1); G = 0 genau auf den P-Stellungen in 361 201 von 361 201 Zellen. |
| Zeilen additiv periodisch? | Fenster 300 000 Spalten, Zeilen 0 bis 28: (Vorperiode, Periode) = (0, 1), (0, 3), (0, 3), (8, 6), (9, 12), (27, 24), (37, 12), (92, 24), (102, 24), (127, 24), (224, 24), (277, 48), (347, 48), (382, 96), (613, 96), (693, 96), (771, 192), (865, 192), (919, 384), (1 032, 384), (1 165, 384), (1 252, 768), (1 293, 768), (1 373, 768), (1 732, 768), (2 208, 768), (2 314, 768), (2 608, 768), (2 889, 768). Diese Paare sind im Fenster beobachtet; dass jede Zeile schließlich additiv periodisch wird, haben Dress, Flammenkamp und Pink (1999) und Landman (2002) bewiesen. Die Perioden der Zeilen 1 bis 28 haben die Form 3·2^j; größtes G − y ist die Zeilennummer. Zeile 12 im Fenster 260: nicht entschieden. |
| Was kostet die Suche? | Mittel besuchter Stellungen (a ≤ b), alle Starts mit Haufen ≤ n; n = 20: N-Starts 28,6 (große Züge zuerst) gegen 84,6 (kleine Züge zuerst), alle erreichbaren 84,7; P-Starts 69,2 gegen 74,7 (alle erreichbaren 74,7). n = 40: N 100,3 gegen 302,0 (302,1), P 226,6 gegen 244,1 (244,1). n = 60: N 215,7 gegen 652,1 (652,3), P 514,5 gegen 552,0 (552,0). Bei P-Starts spart der Abbruch kaum etwas (alle erreichbaren ÷ große Züge zuerst: 1,07 bis 1,08 bei n = 20 bis 60); bei N-Starts hängt es an der Reihenfolge (rund 3,0 gegen 1,00). Einzelstart (20, 20): 2 gegen 231 besuchte Stellungen, ein Einzelfall. |
| Regel verändern: Diagonalzug nur bis c | Haufen ≤ 300, P-Stellungen (a ≤ b) / davon in der Beatty-Vorhersage: c = 0: 301 / 1 (P = Diagonale); c = 1: 201 / 2; c = 2: 201 / 2 (dieselbe Menge wie c = 1); c = 3: 188 / 3; c = 4: 180 / 4; c = 5: 172 / 4; c = 10: 163 / 7; c = 20: 156 / 13; klassisch: 115 / 115. |
| Regel verändern: Fraenkel-α | Haufen ≤ 100, P-Stellungen (a ≤ b): α = 1: 39 (klassisch); α = 2: 30; α = 3: 24; α = 4: 20; α = 5: 17; jeweils gleich (A_m, A_m + α·m), A_m = kleinste noch nicht benutzte Zahl. Die Formel ist von Fraenkel (1982, hier nach Duchêne u. a. 2017, Abschnitt 4), hier nur gemessen. |

## Ehrliche Grenzen

* Der **Satz von Wythoff** ist ein Satz der Literatur; hier ist er nur für alle Zellen mit Haufen ≤ 600 gemessen.
* Die **Zeilenperioden** sind beobachtet (Zeilen 0 bis 28, Fenster 300 000). Dass jede Zeile schließlich additiv periodisch wird, ist bewiesen (Dress, Flammenkamp, Pink 1999; einfacher Landman 2002), mit der oberen Schranke 2^O(x²) für Vorperiode und Periode der Zeile x (nach Nivasch 2009). Die Paare selbst für Zeilen über 28, die Diagonale G(n, n) und ein genaues Gesetz für Vorperiode und Periode sind hier **nicht untersucht**; „nicht entschieden im Fenster“ heißt nie „aperiodisch“.
* **Misère-Wythoff** ist nicht gemessen. Die Fraenkel-Familie ist nur für α = 1 bis 5 und Haufen ≤ 100 gemessen.
* Die **Suche** zeigt zwei Zugreihenfolgen als Wahl, keine Fairness; Alpha-Beta und Zwischenspeicher über mehrere Anfragen sind nicht gemessen. Zeiten der Cloud sind nicht gemessen. Lokal gemessen (ein Lauf je Einstellung, Windows, Python 3.14, Messung dieser README, nicht im Test): die Suche bei n = 40 braucht 2,8 s, jede andere Einstellung am Reglerrand unter 0,5 s; die Suche ist nur bis n = 40 live, n = 60 steht eingefroren.
* Der Befund „kurz abgeschnittenes φ weicht bei Fibonacci-Zahlen ab“ ist eine Beobachtung für d = 1 bis 12; warum, ist nicht untersucht.
* Nicht mit echtem Mausklick im Browser geprüft (Angabe zum eigenen Vorgehen, aus dem Repo nicht nachprüfbar): Getestet wurde mit Streamlits AppTest; die Sichtprüfung der Diagramme steht aus.

## Verifikation

* **Kern:** Handbeispiele (Optionen von (1, 2), P-Stellungen bis Haufen 5, Grundy-Werte G(1,1) = 2, G(1,3) = 4, G(2,2) = 1, G(2,3) = 5, G(3,3) = 6, Zeile 3 mit Vorperiode 8 und Periode 6) in `tests/test_algorithm.py`.
* **Orakel:** `tests/test_oracle_wythoff.py` (Optionenliste unabhängig aufgezählt, Marken gegen Optionenliste, Beatty gegen Wahrheit, `decimal` gegen ganzzahlige Wurzel, Produkt gegen mex, Suche und Formel gegen Wahrheit, Varianten schnell gegen Definition).
* **Zweig-Tests und Prüfer-Probe:** `tests/test_rows.py` (kein falsches Paar in 13 Zeilen × 411 Fenstern und in den Zeilen 0 bis 28 mit allen Reglerfenstern 100 bis 4 000 in Zehnerschritten; die alte Regel wird als eingebauter Fehler gefunden).
* **Eingefroren:** `tests/test_frozen.py` (Neuberechnung von Haufen ≤ 600, Grundy bis 600, Suche bis n = 40, φ bis d = 9); der volle Vergleich: `python tools/wyt_make_tables.py --check`.
* **Zahlen und Texte:** `tests/test_claims.py` und `tests/test_verdicts.py`; **Oberfläche:** AppTest für Standard, jedes Preset, jeden Regler an den Rändern und alle Regler an allen Rändern zugleich, Layout, Footer, Laufzeit-Importe, Kopier-Test von `modul_frisch.py`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: fünf Experimente, Grenzen, Formeln |
| `data/wyt_frozen.json` | Eingefrorene Messwerte (Erzeuger: `tools/wyt_make_tables.py`) |
| `modul_frisch.py` | Lädt geänderte Hilfsmodule nach einem Update neu (Kopie aus der Demo-Sammlung, Kopier-Test) |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tools/wyt_make_tables.py` | Erzeuger und Prüfer der eingefrorenen Werte (`--check`) |
| `wyt_beatty.py` | Beatty-Paare, Formelausgang, abgeschnittenes φ |
| `wyt_constants.py` | Regler-Grenzen, Farben, Presets |
| `wyt_evaluation.py` | Rechenfunktionen der Experimente, Verdikte als reine Funktionen |
| `wyt_frozen.py` | Lader der eingefrorenen Werte |
| `wyt_game.py` | Optionen, Rückwärtsinduktion (Wahrheit), Marken-Fassung |
| `wyt_grundy.py` | Grundy-Tabelle (mex) und Produkt mit einem Nim-Haufen |
| `wyt_layout.py` | Fester Kopf (Stylesheet) |
| `wyt_presets.py` | Permalink, Presets (Schnellstart oben in der Seitenleiste) |
| `wyt_rows.py` | Zeilenstreifen und Periodenregel |
| `wyt_search.py` | Suche mit Abbruch und Zwischenspeicher |
| `wyt_variants.py` | Regelvarianten c und Fraenkel-α |
| `wyt_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tests/` | Handbeispiele, Orakel, Zweig-Tests, Claims, Verdikte, eingefrorene Werte, Presets, Layout, AppTest, Footer, Laufzeit-Importe, Kopier-Test |

## Bewusst nicht umgesetzt

* Misère-Wythoff, die Diagonale der Grundy-Tabelle, Zeilen über 28 und ein Beweis der Periodizität.
* Eine eigene Alpha-Beta-Suche als Gegner (auf Zweiwertspielen kein eigener Gegner) und Zwischenspeicher über mehrere Anfragen.
* Ein PDF-Export (die Demo hat kein Ergebnis zum Mitnehmen).

## Literatur

Gelesen: Nivasch, *More on the Sprague–Grundy function for Wythoff's game*, Games of No Chance 3 (MSRI Publications 56, 2009; [PDF](https://library.slmath.org/books/Book56/files/43nivasch.pdf)), Einleitung; Landman, *A simple FSM-based proof of the additive periodicity of the Sprague–Grundy function of Wythoff's game*, More Games of No Chance (MSRI Publications 42, 2002; [PDF](https://library.slmath.org/books/Book42/files/landman.pdf)), ganz; Duchêne, Fraenkel u. a., *Wythoff visions*, Games of No Chance 5 (MSRI Publications 70, 2017; [PDF](https://library.slmath.org/books/Book70/files/1002.pdf)), Abschnitte 4 und 6. Nur zitiert nach diesen Arbeiten: Wythoff, *A modification of the game of Nim* (1907); Fraenkel, *How to beat your Wythoff games' opponent on three fronts*, American Mathematical Monthly 89 (1982) 353–361; Dress, Flammenkamp, Pink, *Advances in Applied Mathematics* 22 (1999) 249–270.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

209 Tests.

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
