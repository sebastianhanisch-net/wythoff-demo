# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
"""Wythoff: der Goldene Schnitt im Spiel - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import wyt_beatty as B
import wyt_constants as C
import wyt_evaluation as ev
import wyt_frozen as F
import wyt_game as G
import wyt_grundy as GR
import wyt_rows as R
import wyt_search as S
import wyt_visualization as viz
from wyt_layout import dunkles_design, kopf_css
from wyt_presets import (
    bounds,
    choices,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Wythoff – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _grid(n):
    return ev.grid_result(n)


@st.cache_data(show_spinner=False)
def _grundy(n):
    return GR.grundy_table(n)


@st.cache_data(show_spinner=False)
def _nim_control():
    return ev.nim_control()


@st.cache_data(show_spinner=False)
def _row(row, window):
    return ev.row_live(row, window)


@st.cache_data(show_spinner=False)
def _search(n):
    return ev.search_tables(n)


@st.cache_data(show_spinner=False)
def _single(a, b):
    return ev.single_search(a, b)


@st.cache_data(show_spinner=False)
def _variant_c(n, c):
    return ev.variant_c(n, c)


@st.cache_data(show_spinner=False)
def _variant_alpha(alpha):
    return ev.variant_alpha(alpha)


def _frame(rows):
    st.dataframe(rows, hide_index=True, width="stretch")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in wyt_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Wythoff: der Goldene Schnitt im Spiel")
st.markdown(
    """
Beim **Wythoff-Spiel** gibt es zwei Haufen. Wer am Zug ist, nimmt beliebig viele Steine aus **einem** Haufen **oder** gleich viele aus **beiden**; wer nicht mehr ziehen kann, verliert (Normalspiel).
Welche Stellungen für den Ziehenden verloren sind (**P-Stellungen**), folgt dem **Goldenen Schnitt** (Satz der Literatur, hier nur gemessen), aber die **Nim-Summe** versagt, und die Grundy-Werte wachsen mit der Haufengröße.
Unten stehen **fünf Experimente** mit je einem Verdikt, danach **🚧 Wo die Annahmen enden** und die **📐 Mathematische Formulierung**.

Die Spiele selbst sind hier das Vehikel, es gibt keine Kulisse und keine Beratung. Es gibt keine Zufallsdaten: Alle Stellungen werden aufgezählt, also gibt es auch keinen Zufalls-Seed.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/nim-ohne-summe-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Zwei Haufen Steine, zwei Spieler. Wer am Zug ist, nimmt beliebig viele Steine aus einem Haufen oder gleich viele aus beiden. Wer nicht mehr ziehen kann, hat verloren. Der Zug aus beiden Haufen ist neu gegenüber Nim und macht dessen Trick wertlos: Zwei gleich große Haufen räumt man jetzt einfach ab. Die verlorenen Stellungen bilden trotzdem eine feste Folge von Paaren, die sich mit dem **Goldenen Schnitt** ausrechnen lassen. Das Programm rechnet alle Stellungen rückwärts vom leeren Tisch aus, vergleicht sie mit der Formel und zeigt, was sich bei geänderter Zugregel tut.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/nim-ohne-summe-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert Wythoff", expanded=True):
    st.markdown(
        """
1. **Zug:** In der Stellung (a, b) darf man k ≥ 1 Steine aus Haufen 1 **oder** aus Haufen 2 nehmen, oder k ≥ 1 aus **beiden** (höchstens min(a, b)). Wer nicht ziehen kann, verliert.
2. **Rückwärtsinduktion:** Eine Stellung ist **P** (der Ziehende verliert bei bestem Spiel), wenn keine ihrer Optionen P ist, sonst **N** (der Ziehende gewinnt). Das reicht, um alle Stellungen mit Haufen ≤ n aufzuzählen; die App rechnet mit einer schnellen Fassung dieser Definition (Zeilen-, Spalten- und Diagonalmarken, bis Haufen ≤ 60 im Test gleich der Optionenliste), ohne mex, ohne XOR und ohne Formel.
3. **Goldener Schnitt:** Die P-Stellungen sind (0, 0) und die Paare (⌊kφ⌋, ⌊kφ⌋ + k) samt Spiegelungen, φ = (1 + √5) / 2. Das ist der Satz von Wythoff aus der Literatur; die App prüft ihn für alle Zellen bis zu einer Haufengrenze.
4. **Grundy-Wert (Nim-Wert):** Nach Sprague–Grundy (Normalspiel, unparteiisch, endlich) ist jede Stellung gleichwertig zu einem Nim-Haufen der Größe G(a, b), dem mex (kleinste nicht vorkommende Zahl) der Grundy-Werte ihrer Optionen. Im Nim-Spiel mit zwei Haufen ist G(a, b) = a XOR b; **Wythoff hat einen Zug mehr, und die Diagonale macht den Unterschied**.
5. **Zeilen:** Fest gewählte Zeile x der Tabelle G(x, y) wird nach einer Vorperiode additiv periodisch (G(x, y + p) = G(x, y) + p). Das beobachtet die App in einem Fenster von Spalten; der Beweis steht in der Literatur.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**1 · Wer gewinnt?**")
    e1_n = st.slider("Gitter: Haufen ≤ n", *bounds("e1_n"), key="e1_n", help=f"Alle Stellungen mit beiden Haufen höchstens n werden durch Rückwärtsinduktion bestimmt (live bis {C.E1_N_MAX}).")
    e1_a = st.slider("Stellung: Haufen 1", *bounds("e1_a"), key="e1_a")
    e1_b = st.slider("Stellung: Haufen 2", *bounds("e1_b"), key="e1_b")
    phi_d = st.slider("φ auf d Stellen abgeschnitten", *bounds("phi_d"), key="phi_d", help=f"Experiment 1, Block „φ auf d Stellen“: eingefrorene Messung bis k = {ev.zahl(C.PHI_KMAX)}.")
    st.markdown("**2 · Nim-Summe**")
    e2_n = st.slider("Grundy-Tabelle: Haufen ≤ n", *bounds("e2_n"), key="e2_n", help=f"Live bis {C.E2_N_MAX} (mex-Tabelle); größere Grenzen stehen eingefroren in der Tabelle.")
    st.markdown("**3 · Zeilenperioden**")
    row = st.slider("Zeile x der Grundy-Tabelle", *bounds("row"), key="row")
    window = st.slider("Fenster (Spalten)", *bounds("window"), step=10, key="window", help=f"Wie viele Spalten y = 0 … Fenster − 1 angesehen werden (live bis {ev.zahl(C.WINDOW_MAX)}).")
    st.markdown("**4 · Suche**")
    e4_n = st.select_slider("Starts mit Haufen ≤ n", options=choices("e4_n"), key="e4_n", help=f"Alle Starts a ≤ b ≤ n; bis n = {C.SEARCH_LIVE_MAX} wird live gerechnet, größere n stehen eingefroren.")
    order = st.radio("Zugreihenfolge des Einzelstarts", choices("order"), format_func=lambda o: S.ORDER_LABEL[o], key="order")
    start = st.selectbox("Einzelstart", choices("start"), format_func=lambda s: C.START_LABEL[s], key="start")
    st.markdown("**5 · Regeln verändern**")
    c = st.slider("Diagonalzug nur bis c", *bounds("c"), key="c", help="c = 0 heißt: kein Zug aus beiden Haufen (reines Nim mit zwei Haufen).")
    e5_n = st.slider("Haufen ≤ n (Variante c)", *bounds("e5_n"), key="e5_n")
    alpha = st.slider("Fraenkel-α", *bounds("alpha"), key="alpha", help=f"Aus beiden Haufen k bzw. l nehmen, wenn |k − l| < α; α = 1 ist die klassische Regel. Haufen ≤ {C.ALPHA_N}.")

sync_query_params({"e1_n": int(e1_n), "e1_a": int(e1_a), "e1_b": int(e1_b), "phi_d": int(phi_d), "e2_n": int(e2_n), "row": int(row), "window": int(window),
                   "e4_n": int(e4_n), "order": order, "start": start, "c": int(c), "e5_n": int(e5_n), "alpha": int(alpha)})

# --- Experiment 1 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Wer gewinnt, ohne zu rechnen?")
st.caption(
    f"Live: Rückwärtsinduktion über alle Zellen mit Haufen ≤ n (n ≤ {C.E1_N_MAX}, Marken-Fassung). Gewählt: n = {e1_n}, Stellung ({e1_a}, {e1_b}). "
    "Gefüllt: P-Stellungen der Rückwärtsinduktion, offene Kreise: die Beatty-Vorhersage; sie sollten genau übereinander liegen."
)
grid = _grid(int(e1_n))
pos = (int(e1_a), int(e1_b))
wins = G.winning_moves(pos[0], pos[1], grid.p)
beatty_pts = B.beatty_set(int(e1_n))
col1, col2 = st.columns([3, 2])
with col1:
    st.plotly_chart(viz.build_outcome(int(e1_n), grid.p, beatty_pts, pos), width="stretch", key="outcome_chart")
with col2:
    st.markdown("**Optionen der Stellung**")
    _frame(ev.option_rows(pos[0], pos[1], grid.p))
kind, text = ev.verdict_outcome(int(e1_n), pos[0], pos[1], len(list(G.options(*pos))), wins, len(grid.p), grid.pairs, grid.equal)
getattr(st, kind)(text)
g600 = F.load()["grid600"]
st.caption(
    f"Eingefroren (Erzeuger `tools/wyt_make_tables.py`): Haufen ≤ {g600['n']}: {ev.zahl(g600['cells'])} Zellen, {g600['p_count']} P-Stellungen = 1 + 2·{g600['pairs']}, "
    f"Vorhersage gleich Wahrheit: {'ja' if g600['equals_beatty'] else 'nein'} (Marken-Fassung; die Optionenliste ist bis n = 60 in den Tests gleich)."
)
st.markdown("**φ auf d Stellen abgeschnitten (Falle: kurz gerundetes φ)**")
phi = F.load()["phi"]
kind, text = ev.verdict_phi(int(phi_d), phi["first"][str(int(phi_d))], phi["kmax"])
getattr(st, kind)(text)
with st.expander("Tabelle: erstes abweichendes k für d = 1 bis 12"):
    _frame(ev.phi_rows())
    st.caption("Gesucht bis k = 3 000 000 mit exakter Ganzzahlrechnung; ein double-φ weicht in diesem Bereich bei ⌊kφ⌋ nie ab (Test).")

st.markdown("---")

# --- Experiment 2 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Falle Nim-Summe auf Wythoff übertragen")
st.caption(
    f"Live: Grundy-Tabelle (mex über Zeile, Spalte und Diagonale) für Haufen ≤ {e2_n}. Dunkel: Zellen mit G(a, b) = a XOR b (die Nim-Regel stimmt), hell: verschieden. "
    "Eingefroren: die Tabelle darunter für n bis 600."
)
with st.spinner(f"Rechne die Grundy-Tabelle für Haufen ≤ {e2_n} (bis n = 300 wenige Sekunden) …"):
    gtab = _grundy(int(e2_n))
    nim_res, nim_ctl = ev.nim_result(int(e2_n), gtab), _nim_control()
mcol1, mcol2 = st.columns(2)
with mcol1:
    st.markdown("**Zellen mit G = a XOR b**")
    st.plotly_chart(viz.build_xor_map(int(e2_n), gtab), width="stretch", key="xor_chart")
with mcol2:
    nmap = min(int(e2_n), C.GRUNDY_MAP_MAX)
    st.markdown(f"**Grundy-Werte G(a, b), Haufen ≤ {nmap}**")
    st.plotly_chart(viz.build_grundy_map(nmap, gtab), width="stretch", key="grundy_chart")
series = ev.xor_series()
kind, text = ev.verdict_nim(nim_res, nim_ctl, series)
getattr(st, kind)(text)
st.caption(f"Gegenfall: Zeile 0 folgt der XOR-Regel (G(0, y) = y = 0 XOR y): {'ja' if nim_res['row0_ok'] else 'nein'}, Haufen ≤ {e2_n}.")
with st.expander("Tabelle: eingefrorene Messung für Haufen ≤ n"):
    _frame([
        {"Haufen ≤ n": s["n"], "Zellen": ev.zahl(s["cells"]), "größter G": s["max_g"], "größter G ÷ n": ev.de(s["ratio"], 3), "Zellen mit G > a + b": s["over_sum"],
         "Zellen mit G = a XOR b": ev.zahl(s["xor_cells"]), "Anteil G = a XOR b (%)": ev.de(s["share"], 2)}
        for s in series
    ])
    st.caption("Zellen mit G > a + b kann es nicht geben: G(a, b) ≤ a + b ist ein Satz (Landman 2002, Lemma 1).")

st.markdown("---")

# --- Experiment 3 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Zeilen additiv periodisch, im Fenster")
st.caption(
    f"Live: Zeile {row} der Grundy-Tabelle in den Spalten 0 bis {window - 1}; gezeigt wird G({row}, y) − y. „Beobachtet“ heißt: die zweite Hälfte des Fensters hat eine kleinste "
    "Periode p mit mindestens drei Wiederholungen; sonst steht „nicht entschieden im Fenster“, nie „nicht periodisch“. "
    f"Eingefroren: Zeilen 0 bis 28 im Fenster {ev.zahl(C.ROW_FROZEN_WINDOW)}. "
    "Für die Zeilen 21 bis 28 (Periode 768) ist im ganzen Reglerbereich kein Fenster entschieden; dort ändert der Fensterregler am Verdikt nichts, nur die Kurve."
)
with st.spinner(f"Rechne Zeile {row} im Fenster {window} (wenige Sekunden) …"):
    live = _row(int(row), int(window))
frozen = F.row_entry(int(row))
y0p = live["period"]
st.plotly_chart(viz.build_row(live["d"], y0p[0] if y0p else None, y0p[1] if y0p else None, int(row)), width="stretch", key="row_chart")
kind, text = ev.verdict_rows(int(row), int(window), y0p, frozen)
getattr(st, kind)(text)
head = F.row_head(int(row))
if head is not None:
    with st.expander(f"Eingefroren: Kurve der Zeile {row} aus dem Fenster {ev.zahl(C.ROW_FROZEN_WINDOW)} (bis Vorperiode + 2 Perioden)"):
        st.plotly_chart(viz.build_row(head, frozen["y0"], frozen["p"], int(row)), width="stretch", key="row_frozen_chart")
with st.expander(f"Tabelle: Zeilen 0 bis 28, eingefroren, Fenster {ev.zahl(C.ROW_FROZEN_WINDOW)}"):
    _frame([{"Zeile": e["row"], "Vorperiode": e["y0"], "Periode": e["p"], "kleinstes G − y": e["dmin"], "größtes G − y": e["dmax"]} for e in F.load()["rows"]["list"]])
    st.caption("Alles beobachtet im Fenster. Ob es ein Gesetz für Vorperiode und Periode gibt, ist hier nicht untersucht.")

st.markdown("---")

# --- Experiment 4 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Suche, Tabelle, Formel")
st.caption(
    "Die Suche bricht beim ersten Gewinnzug ab, speichert Zwischenergebnisse und nutzt die Symmetrie (a ≤ b); gezählt werden **besuchte Stellungen**. "
    "Die Formel braucht je Frage eine ganzzahlige Wurzel (Formelauswertung): eine andere Einheit, nie in einer Spalte mit Stellungen. "
    f"Live: n ≤ {C.SEARCH_LIVE_MAX}, n = 60 eingefroren."
)
with st.spinner(f"Suche für alle Starts mit Haufen ≤ {e4_n} (bis n = 40 wenige Sekunden) …"):
    tbl = _search(int(e4_n))
st_pair = ev.start_pair(int(e4_n), start)
single = _single(st_pair[0], st_pair[1])
st.plotly_chart(viz.build_search(tbl), width="stretch", key="search_chart")
_frame([
    {"Ausgang": f"{cls}-Starts", "Starts": tbl[cls]["gross"]["starts"],
     "groß: Mittel": ev.de(tbl[cls]["gross"]["mean"]), "groß: Median": ev.de(tbl[cls]["gross"]["median"]), "groß: Maximum": tbl[cls]["gross"]["max"],
     "klein: Mittel": ev.de(tbl[cls]["klein"]["mean"]), "klein: Median": ev.de(tbl[cls]["klein"]["median"]), "klein: Maximum": tbl[cls]["klein"]["max"],
     "alle erreichbaren: Mittel": ev.de(tbl[cls]["reach"]["mean"])}
    for cls in ("P", "N")
])
st.caption("Einheit: besuchte Stellungen (a ≤ b) je Start, Normalspiel; „groß“ = große Züge zuerst, „klein“ = kleine Züge zuerst.")
m1, m2, m3, m4 = st.columns(4)
other = "klein" if order == "gross" else "gross"
m1.metric(f"Besuchte Stellungen: {S.ORDER_LABEL[order]}", ev.zahl(single["visited"][order]))
m2.metric(f"Besuchte Stellungen: {S.ORDER_LABEL[other]}", ev.zahl(single["visited"][other]))
m3.metric("Alle erreichbaren Stellungen", ev.zahl(single["reach"]))
m4.metric("Formelauswertungen (andere Einheit)", "1", help=f"Ausgang nach der Formel: {single['formula']} (gleich der Suche: {'ja' if single['formula'] == single['outcome'] else 'nein'}).")
kind, text = ev.verdict_search(int(e4_n), tbl, single, st_pair)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 5 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Gegenfall, die Regel verändern")
st.markdown("**(a) Diagonalzug nur bis c**")
st.caption(f"Live (Marken-Fassung): Haufen ≤ {e5_n}. Grün: P-Stellung, die auch in der Beatty-Vorhersage des klassischen Spiels steht, rot: P-Stellung außerhalb der Vorhersage, offene Kreise: Stellungen der Vorhersage, die hier nicht P sind.")
vc = _variant_c(int(e5_n), int(c))
st.plotly_chart(viz.build_variant(int(e5_n), vc["p"], vc["classic"]), width="stretch", key="variant_c_chart")
kind, text = ev.verdict_variant_c(vc)
getattr(st, kind)(text)
st.markdown("**(b) Fraenkel-Variante: aus beiden Haufen k bzw. l, wenn |k − l| < α**")
st.caption(f"Live: Haufen ≤ {C.ALPHA_N} (fest), α = {alpha}.")
with st.spinner("Rechne die Fraenkel-Variante (wenige Sekunden) …"):
    va = _variant_alpha(int(alpha))
st.plotly_chart(viz.build_variant(va["n"], va["p"], va["classic"]), width="stretch", key="variant_alpha_chart")
kind, text = ev.verdict_variant_alpha(va)
getattr(st, kind)(text)

st.markdown("---")

# --- Grenzen ---------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist oder nicht untersucht wurde | Wer setzt an |
|---|---|---|
| **Klassische Zugregel** (Diagonalzug beliebig lang) | Experiment 5 (a): schon mit c = 10 sind die P-Stellungen nicht mehr die Beatty-Paare, bei c = 0 (reines Nim mit zwei Haufen) ist P die Diagonale. Die Fraenkel-Familie hat eine eigene Struktur, gemessen nur für α = 1 bis 5 und Haufen ≤ 100. | Die Nim-Demo der Reihe (`nim-summe-demo`) für den Fall ohne Diagonalzug |
| **Normalspiel** (wer nicht ziehen kann, verliert) | Misère-Wythoff ist nicht gemessen und nicht Teil dieser Demo. | Die Misère-Demo der Reihe (`misere-demo`) für Misère-Spiele im Allgemeinen |
| **Satz von Wythoff** | Gemessen für alle Zellen mit Haufen ≤ 600; der Beweis steht in der Literatur (Wythoff 1907), nicht hier. Darüber hinaus ist nichts nachgerechnet. | – |
| **Zeilen sind additiv periodisch** | Bewiesen für jede Zeile (Dress, Flammenkamp, Pink 1999; Landman 2002); beobachtet sind hier die Paare der Zeilen 0 bis 28 im Fenster von 300 000 Spalten. Die Diagonale ist nicht untersucht; „nicht entschieden im Fenster“ heißt nie „aperiodisch“. Ein Gesetz für Vorperiode und Periode ist nicht gemessen. | – |
| **Grundy-Wert wächst mit n** | Bewiesen ist G(a, b) ≤ a + b (Landman 2002, Lemma 1); wie der größte Wert mit n wächst, ist hier nur bis Haufen ≤ 600 gemessen. | – |
| **Suche mit Abbruch und Zwischenspeicher** | Die Kosten hängen an der Zugreihenfolge; beide gezeigten Reihenfolgen sind eine Wahl, keine Fairness. Alpha-Beta und Suche über mehrere Anfragen sind nicht gemessen. | Die Grundy-Demo der Reihe (`grundy-wert-demo`) zur fairen Suche gegen Zerlegung |
| **Daten** | Nichts ist erfunden oder zufällig: jede Zahl kommt aus einer vollständigen Aufzählung im angegebenen Bereich (Stellungen, Spalten des Fensters oder k bis 3 000 000). | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/nim-ohne-summe-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind zwei Haufen mit $a$ und $b$ Steinen. Gesucht sind der Ausgang jeder Stellung, ihr Grundy-Wert $G(a, b)$ und das Muster dieser Werte in der Tabelle.

| Symbol | Bedeutung |
|---|---|
| $(a, b)$ | Stellung: Größen der beiden Haufen |
| $\varphi$ | Goldener Schnitt $(1 + \sqrt{5})/2$ |
| $\mathcal{P}$ | Menge der verlorenen Stellungen (P-Stellungen) |
| $G(a, b)$ | Grundy-Wert (Nim-Wert) der Stellung |
| $\oplus$ | bitweises XOR (Nim-Summe) |
| $y_0$, $p$ | Vorperiode und Periode einer Zeile der Tabelle |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/nim-ohne-summe-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind zwei Haufen mit $a$ und $b$ Steinen; gesucht sind der Ausgang jeder Stellung (P oder N), der Grundy-Wert $G(a, b)$ und das Verhalten dieser Größen in der Tabelle.

| Symbol | Bedeutung |
|---|---|
| $(a, b)$ | Stellung: Größen der beiden Haufen |
| $\varphi$ | Goldener Schnitt $(1 + \sqrt{5})/2$ |
| $\mathcal{P}$ | Menge der P-Stellungen (der Ziehende verliert) |
| $G(a, b)$ | Grundy-Wert (Nim-Wert) der Stellung |
| $\oplus$ | bitweises XOR (Nim-Summe) |
| $y_0, p$ | Vorperiode und Periode einer Zeile |

**Zugregel.** Die Optionen von $(a, b)$ sind
$$\{(a - k, b) : 1 \le k \le a\} \cup \{(a, b - k) : 1 \le k \le b\} \cup \{(a - k, b - k) : 1 \le k \le \min(a, b)\}.$$

**Ausgang.** Rückwärtsinduktion: $(a, b) \in \mathcal{P}$ genau dann, wenn keine Option in $\mathcal{P}$ liegt; die Stellung $(0, 0)$ gehört dazu.

**Satz von Wythoff** (1907, hier nach Nivasch 2009, Satz 1.1; in der App nur gemessen): Mit $a_k = \lfloor k\varphi \rfloor$ und $b_k = \lfloor k\varphi^2 \rfloor = a_k + k$ gilt
$$\mathcal{P} = \{(0, 0)\} \cup \{(a_k, b_k), (b_k, a_k) : k \ge 1\}.$$
Exakt in ganzen Zahlen: $\lfloor k\varphi \rfloor = \left\lfloor \dfrac{k + \sqrt{5k^2}}{2} \right\rfloor$ mit ganzzahliger Wurzel.

**Grundy-Wert.** Mit $\operatorname{mex} M$ = kleinste nichtnegative ganze Zahl, die nicht in $M$ liegt:
$$G(a, b) = \operatorname{mex}\{G(o) : o \text{ Option von } (a, b)\}.$$
Das Produktspiel aus Wythoff und einem Nim-Haufen $h$ liefert die Wahrheit ohne mex: $G(a, b)$ ist das eine $h$, für das $(a, b, h)$ eine P-Stellung ist. Ohne den Diagonalzug wäre $G(a, b) = a \oplus b$.

**Additive Periodizität einer Zeile.** Die Zeile $x$ heißt additiv periodisch mit Vorperiode $y_0$ und Periode $p$, wenn
$$G(x, y + p) = G(x, y) + p \quad \text{für alle } y \ge y_0.$$
Im Fenster beobachtet wird: Die zweite Fensterhälfte von $D(y) = G(x, y) - y$ hat eine kleinste Periode $p$ mit $3p \le$ halbe Fensterlänge; $y_0$ ist der Anfang des längsten $p$-periodischen Rests im ganzen Fenster.

**Fraenkel-Variante** (Fraenkel 1982, hier nach Duchêne u. a. 2017; in der App nur gemessen): Aus beiden Haufen darf man $k$ bzw. $l$ Steine nehmen, wenn $|k - l| < \alpha$. Gemessen wurde für $\alpha = 1, \dots, 5$ und Haufen $\le 100$
$$\mathcal{P} = \{(0, 0)\} \cup \{(A_m, A_m + \alpha m), (A_m + \alpha m, A_m) : m \ge 1\}, \quad A_m = \operatorname{mex}\{A_i, A_i + \alpha i : i < m\}.$$

**Literatur.** Gelesen: Nivasch, *More on the Sprague–Grundy function for Wythoff's game*, Games of No Chance 3 (MSRI Publications 56, 2009; [PDF](https://library.slmath.org/books/Book56/files/43nivasch.pdf)), Einleitung; Landman, *A simple FSM-based proof of the additive periodicity of the Sprague–Grundy function of Wythoff's game*, More Games of No Chance (MSRI Publications 42, 2002; [PDF](https://library.slmath.org/books/Book42/files/landman.pdf)), ganz; Duchêne, Fraenkel u. a., *Wythoff visions*, Games of No Chance 5 (MSRI Publications 70, 2017; [PDF](https://library.slmath.org/books/Book70/files/1002.pdf)), Abschnitte 4 und 6. Nur zitiert nach diesen Arbeiten: Wythoff, *A modification of the game of Nim* (1907); Fraenkel, *How to beat your Wythoff games' opponent on three fronts*, American Mathematical Monthly 89 (1982) 353–361; Dress, Flammenkamp, Pink, *Advances in Applied Mathematics* 22 (1999) 249–270.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
