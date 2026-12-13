"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Rechenaufwand am Reglermaximum (Budget: Standardansicht in wenigen Sekunden, alles Längere vorgerechnet und eingefroren):
* Experiment 1: Marken-Fassung, O(n^2) Zellen; n = 400 sind 160 801 Zellen (rund 0,3 s). n = 600 steht in `data/wyt_frozen.json`.
* Experiment 2: mex-Tabelle O(n^2) mit Bitmasken; n = 300 sind 90 601 Zellen (einige Sekunden, Spinner). Größere n eingefroren.
* Experiment 3: Streifen Zeilen 0..Zeile x Spalten 0..Fenster-1, O(Zeile^2 * Fenster); Zeile 28 mit Fenster 4000 ist das Maximum.
* Experiment 4: alle Starts a <= b <= n mit beiden Zugreihenfolgen; Aufwand wächst mit n^4 grob; n bis SEARCH_LIVE_MAX live, darüber eingefroren.
* Experiment 5: Variante c mit Marken O(n^2 * c) (n = 300), Fraenkel-Variante bis Haufen 100."""

# --- Experiment 1: Wer gewinnt, ohne zu rechnen? --------------------------------------------------------------------------------------------
E1_N_MIN, E1_N_MAX, E1_N_DEFAULT = 40, 400, 40        # n >= 40, damit jede Stellung (a, b <= 40) im Gitter liegt
HEAP_MIN, HEAP_MAX = 0, 40                            # Stellungsregler (a, b): immer innerhalb des kleinsten Gitters
E1_A_DEFAULT, E1_B_DEFAULT = 3, 5
PHI_D_MIN, PHI_D_MAX, PHI_D_DEFAULT = 1, 12, 6
PHI_KMAX = 3_000_000                                  # so weit wurde die erste Abweichung des abgeschnittenen phi gesucht (eingefroren)

# --- Experiment 2: Falle Nim-Summe -----------------------------------------------------------------------------------------------------------
E2_N_MIN, E2_N_MAX, E2_N_DEFAULT = 10, 300, 40
GRUNDY_FROZEN_N = (20, 40, 80, 160, 260, 400, 600)    # Zeilen der Tabelle „Anteil G = a XOR b“ (eingefroren, im Test live nachgerechnet bis 260)
NIM_CONTROL_N = 60                                    # Gegenfall „ohne Diagonalzug“: Haufen <= 60
GRUNDY_MAP_MAX = 60                                   # die Karte der Grundy-Werte zeigt höchstens Haufen <= 60 (die Figur bleibt klein)

# --- Experiment 3: Zeilenperioden ------------------------------------------------------------------------------------------------------------
ROW_MIN, ROW_MAX, ROW_DEFAULT = 0, 28, 12
WINDOW_MIN, WINDOW_MAX, WINDOW_DEFAULT = 100, 4000, 4000
ROW_FROZEN_WINDOW = 300_000                           # Fenster der eingefrorenen Messung (Zeilen 0..28)
ROW_HEAD_FROZEN_FROM = 13                             # ab dieser Zeile steht die Kurve (Kopf der Folge) im eingefrorenen Datensatz

# --- Experiment 4: Suche ---------------------------------------------------------------------------------------------------------------------
SEARCH_N_OPTIONS = (10, 20, 30, 40, 60)
SEARCH_N_DEFAULT = 20
SEARCH_LIVE_MAX = 40                                  # bis hierher live (n = 40: rund 2 s lokal), n = 60 eingefroren
SEARCH_ORDERS = ("gross", "klein")
SEARCH_STARTS = ("nn", "halb", "paar")                # (n, n), (n/2, n), größtes Beatty-Paar mit b <= n
START_LABEL = {"nn": "(n, n)", "halb": "(n ÷ 2, n)", "paar": "größtes Beatty-Paar mit Haufen ≤ n (P-Stellung)"}

# --- Experiment 5: Regeln verändern ----------------------------------------------------------------------------------------------------------
C_MIN, C_MAX, C_DEFAULT = 0, 20, 10
E5_N_MIN, E5_N_MAX, E5_N_DEFAULT = 60, 300, 300
ALPHA_MIN, ALPHA_MAX, ALPHA_DEFAULT = 1, 5, 2
ALPHA_N = 100                                         # Haufen <= 100 in der Fraenkel-Variante (fest)

DEFAULTS = {
    "e1_n": E1_N_DEFAULT, "e1_a": E1_A_DEFAULT, "e1_b": E1_B_DEFAULT, "phi_d": PHI_D_DEFAULT,
    "e2_n": E2_N_DEFAULT,
    "row": ROW_DEFAULT, "window": WINDOW_DEFAULT,
    "e4_n": SEARCH_N_DEFAULT, "order": "gross", "start": "nn",
    "c": C_DEFAULT, "e5_n": E5_N_DEFAULT, "alpha": ALPHA_DEFAULT,
}

COLOR_P = "#2F6B65"          # P-Stellungen (der Ziehende verliert)
COLOR_BEATTY = "#d97b29"     # Vorhersage der Beatty-Formel
COLOR_LINE = "#4c78a8"
COLOR_BAD = "#b3412f"
COLOR_OTHER = "rgba(150,150,150,0.55)"

PRESETS = {
    "Standardfall: (3, 5) bei n = 40": dict(DEFAULTS),
    "Nim-Summe bei n = 260": {**DEFAULTS, "e2_n": 260},
    "Fenster zu kurz: Zeile 12, Fenster 260": {**DEFAULTS, "row": 12, "window": 260},
    "Zeile 0 (ohne Effekt: G(0, y) = y)": {**DEFAULTS, "row": 0, "window": 1000},
    "Suche mit kleinen Zügen zuerst": {**DEFAULTS, "e4_n": 20, "order": "klein"},
    "Diagonalzug nur bis c = 1": {**DEFAULTS, "c": 1},
    "Fraenkel mit α = 1 (ohne Effekt: klassisch)": {**DEFAULTS, "alpha": 1},
}
PRESET_HELP = {
    "Standardfall: (3, 5) bei n = 40": "Stellung (3, 5) im Gitter mit Haufen ≤ 40; Nim-Summe bis Haufen ≤ 40; Zeile 12 im Fenster 4 000; Suche bei Haufen ≤ 20; Diagonalzug bis c = 10.",
    "Nim-Summe bei n = 260": "Experiment 2 mit Haufen ≤ 260: nur ein kleiner Anteil der Zellen folgt der XOR-Regel (Live-Rechnung, dauert einige Sekunden).",
    "Fenster zu kurz: Zeile 12, Fenster 260": "Zeile 12 mit nur 260 Spalten: die Periode lässt sich im Fenster nicht entscheiden, obwohl sie im Fenster 300 000 gefunden wurde.",
    "Zeile 0 (ohne Effekt: G(0, y) = y)": "Zeile 0 ist ein einzelner Nim-Haufen: Periode 1, keine Vorperiode, nichts Besonderes an der Diagonale.",
    "Suche mit kleinen Zügen zuerst": "Experiment 4 mit der Zugreihenfolge „kleine Züge zuerst“ statt „große Züge zuerst“: die Einzelstart-Anzeige und die Kennzahl der gewählten Reihenfolge wechseln.",
    "Diagonalzug nur bis c = 1": "Experiment 5 (a) mit c = 1: die P-Stellungen sind nicht mehr die Beatty-Paare.",
    "Fraenkel mit α = 1 (ohne Effekt: klassisch)": "Experiment 5 (b) mit α = 1: dieselbe Regel wie im klassischen Spiel, also dieselben P-Stellungen.",
}
