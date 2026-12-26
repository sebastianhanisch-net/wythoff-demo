"""Kennzahlen, Rechenfunktionen für die Experimente und die Verdikte der App.

Jedes Verdikt ist eine reine Funktion `verdict_*(...) -> (Art, Text)` (Art = Name einer `st.`-Methode); die App ruft `getattr(st, Art)(Text)`.
Jede Zahl im Text kommt aus den übergebenen Messwerten, nie aus einer Konstanten im Text. Zähleinheiten stehen im Satz (Zellen,
besuchte Stellungen, Spalten); „besuchte Stellungen“ und „Formelauswertungen“ stehen nie in einer Spalte."""

from __future__ import annotations

from dataclasses import dataclass

import wyt_beatty as B
import wyt_constants as C
import wyt_frozen as F
import wyt_game as G
import wyt_grundy as GR
import wyt_rows as R
import wyt_search as S
import wyt_variants as V


# ---------------------------------------------------------------- Formatierung (deutsch)
def de(x: float, digits: int = 1) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.{digits}f}".replace(".", ",")


def zahl(n: int) -> str:
    """Ganze Zahl mit Leerzeichen als Tausendertrenner (1 681)."""
    return f"{n:,}".replace(",", " ")


# ---------------------------------------------------------------- Experiment 1: Ausgang ohne Rechnen
@dataclass(frozen=True)
class GridResult:
    n: int
    p: frozenset          # P-Stellungen mit Haufen <= n (beide Ordnungen)
    pairs: int            # Zahl der Beatty-Paare (a_k, b_k) mit b_k <= n
    equal: bool           # P-Menge gleich Beatty-Vorhersage


def grid_result(n: int) -> GridResult:
    """Wahrheit (Rückwärtsinduktion, Marken-Fassung) für Haufen <= n und Vergleich mit der Beatty-Vorhersage."""
    p = G.p_set_flags(n)
    return GridResult(n, frozenset(p), B.pair_count(n), p == B.beatty_set(n))


def move_text(a: int, b: int, target: tuple[int, int]) -> str:
    """Der Zug von (a, b) nach target in Worten."""
    x, y = target
    if y == b:
        return f"Haufen 1: nimm {a - x}"
    if x == a:
        return f"Haufen 2: nimm {b - y}"
    return f"beide Haufen: nimm je {a - x}"


def option_rows(a: int, b: int, p) -> list[dict]:
    """Alle Optionen der Stellung mit Ausgang der Zielstellung (P = der Ziehende dort verliert)."""
    return [{"Zug": move_text(a, b, o), "Ziel": f"({o[0]}, {o[1]})", "Ausgang des Ziels": "P" if o in p else "N"} for o in G.options(a, b)]


def verdict_outcome(n: int, a: int, b: int, n_options: int, wins: list, n_p: int, pairs: int, equal: bool):
    """Verdikt Experiment 1: Ausgang der gewählten Stellung und Vergleich der P-Menge mit den Beatty-Paaren (Haufen <= n)."""
    if wins:
        ziele = " oder ".join(f"({x}, {y})" for x, y in wins)
        first = f"({a}, {b}) ist N: Gewinnzug nach {ziele} (P); {len(wins)} von {n_options} Optionen sind P."
    elif n_options == 0:
        first = f"({a}, {b}) ist P: es gibt keinen Zug, der Ziehende verliert."
    else:
        first = f"({a}, {b}) ist P: keine der {n_options} Optionen ist P."
    if equal and n_p == 1 + 2 * pairs:
        second = (
            f" Haufen ≤ {n}: {zahl(n_p)} P-Stellungen = 1 + 2·{pairs} Beatty-Paare (⌊kφ⌋, ⌊kφ⌋ + k) mit Spiegelungen, "
            "alle gleich der Formel (der Satz von Wythoff steht in der Literatur; hier nur gemessen)."
        )
        return "success", first + second
    return "error", first + f" Haufen ≤ {n}: {zahl(n_p)} P-Stellungen weichen von 1 + 2·{pairs} Beatty-Paaren ab (die Formel gilt hier nicht)."


def phi_rows() -> list[dict]:
    """Tabelle „φ auf d Stellen abgeschnitten“ aus der eingefrorenen Messung (Suche bis k = 3 000 000)."""
    first = F.load()["phi"]["first"]
    rows = []
    for d in range(C.PHI_D_MIN, C.PHI_D_MAX + 1):
        k = first[str(d)]
        rows.append({"Stellen d": d, "φ_d": f"{B.truncated_phi(d) / 10**d:.{d}f}".replace(".", ","), "erstes abweichendes k": k, "Fibonacci-Zahl": "ja" if k and B.is_fibonacci(k) else "nein"})
    return rows


def verdict_phi(d: int, k: int | None, kmax: int):
    """Verdikt zum abgeschnittenen φ: erste Abweichung bei k, ob k eine Fibonacci-Zahl ist."""
    if k is None:
        return "info", f"φ auf {d} Stellen abgeschnitten: bis k = {zahl(kmax)} keine Abweichung gefunden."
    fib = "eine Fibonacci-Zahl" if B.is_fibonacci(k) else "keine Fibonacci-Zahl"
    return "info", (
        f"φ auf {d} Stellen abgeschnitten weicht erstmals bei k = {zahl(k)} von ⌊kφ⌋ ab (gesucht bis k = {zahl(kmax)}); {zahl(k)} ist {fib}. "
        "Das ist eine Beobachtung; warum Fibonacci-Zahlen auftreten, ist nicht untersucht."
    )


# ---------------------------------------------------------------- Experiment 2: Falle Nim-Summe
def nim_result(n: int, g: list[list[int]] | None = None) -> dict:
    """Kennzahlen der Grundy-Tabelle für Haufen <= n (mex) und die Probe G(0, y) = y; g darf eine schon gerechnete Tabelle sein."""
    g = GR.grundy_table(n) if g is None else g
    res = GR.nim_share(g, n)
    res["row0_ok"] = all(g[0][y] == y for y in range(n + 1))
    return res


def nim_control(n: int = C.NIM_CONTROL_N) -> dict:
    """Gegenfall: Tabelle ohne Diagonalzug (reines Nim mit zwei Haufen); Zellen mit G = a XOR b."""
    g = GR.grundy_table(n, diag=False)
    return {"n": n, "cells": (n + 1) ** 2, "xor_cells": sum(1 for a in range(n + 1) for b in range(n + 1) if g[a][b] == (a ^ b))}


def xor_series() -> list[dict]:
    """Eingefrorene Reihe: Anteil der Zellen mit G = a XOR b und größter Grundy-Wert ÷ n je Haufengrenze n."""
    out = []
    for e in F.load()["grundy"]:
        out.append({"n": e["n"], "cells": e["cells"], "xor_cells": e["xor_cells"], "share": 100 * e["xor_cells"] / e["cells"], "max_g": e["max_g"], "ratio": e["max_g"] / e["n"], "over_sum": e["over_sum"]})
    return out


def verdict_nim(res: dict, control: dict, series: list[dict]):
    """Verdikt Experiment 2: wie viele Zellen folgen G = a XOR b (Haufen <= n), Gegenfall ohne Diagonalzug, Reihe über n."""
    share = 100 * res["xor_cells"] / res["cells"]
    sinkt = all(series[i]["share"] > series[i + 1]["share"] for i in range(len(series) - 1))
    reihe = ", ".join(f"≤ {s['n']}: {de(s['share'], 2)} %" for s in series)
    reihe_satz = "nimmt in diesen n ab" if sinkt else "nimmt in diesen n nicht durchgehend ab"
    text = (
        f"Genau {zahl(res['xor_cells'])} von {zahl(res['cells'])} Zellen ({de(share, 2)} %, Haufen ≤ {res['n']}) haben G = a XOR b; ohne Diagonalzug "
        f"(reines Nim, Haufen ≤ {control['n']}) sind es {zahl(control['xor_cells'])} von {zahl(control['cells'])} (100 %). "
        "Ein Beispiel: (1, 2) ist P (G = 0), die Nim-Summe 1 XOR 2 ist 3. "
        f"Eingefrorene Messungen (Haufen ≤ n): {reihe}; der Anteil {reihe_satz}. "
        f"Größter Grundy-Wert ÷ n: {de(res['max_g'] / res['n'], 3)} bei Haufen ≤ {res['n']} (kein fester Wert; bei {', '.join(str(s['n']) for s in series)} zwischen "
        f"{de(min(s['ratio'] for s in series), 3)} und {de(max(s['ratio'] for s in series), 3)})."
    )
    kind = "info" if control["xor_cells"] == control["cells"] and res["xor_cells"] < res["cells"] else "warning"
    return kind, text


# ---------------------------------------------------------------- Experiment 3: Zeilenperioden
def row_live(row: int, window: int) -> dict:
    """Zeile `row` der Grundy-Tabelle in den Spalten 0..window-1 (Streifen) und ihre Periode nach der Regel von wyt_rows."""
    g = R.strip(row, window)[row]
    d = [g[y] - y for y in range(window)]
    return {"row": row, "window": window, "d": d, "period": R.row_period(g), "dmin": min(d), "dmax": max(d)}


def verdict_rows(row: int, window: int, period: tuple[int, int] | None, frozen: dict):
    """Verdikt Experiment 3: (Vorperiode, Periode) im Fenster oder „nicht entschieden“; dazu die eingefrorene Messung im Fenster 300 000."""
    y0f, pf = frozen["y0"], frozen["p"]
    fenster = zahl(C.ROW_FROZEN_WINDOW)
    if period is None:
        return "warning", (
            f"Zeile {row}: nicht entschieden im Fenster {zahl(window)} (das heißt nicht: aperiodisch). Im Fenster {fenster} ist sie additiv "
            f"periodisch mit (Vorperiode {zahl(y0f)}, Periode {pf}); der periodische Teil beginnt erst bei y = {zahl(y0f)}."
        )
    y0, p = period
    if period == (y0f, pf):
        return "success", (
            f"Zeile {row}, Fenster {zahl(window)}: (Vorperiode {zahl(y0)}, Periode {p}), beobachtet im Fenster: G({row}, y + {p}) = G({row}, y) + {p} für alle y von {zahl(y0)} bis "
            f"{zahl(window - p - 1)}. Im Fenster {fenster} dasselbe Paar. Dass jede Zeile schließlich periodisch wird, ist bewiesen (Dress, Flammenkamp, Pink 1999; Landman 2002); dieses Paar ist hier beobachtet."
        )
    return "error", f"Zeile {row}, Fenster {zahl(window)}: ({zahl(y0)}, {p}) weicht vom Paar ({zahl(y0f)}, {pf}) im Fenster {fenster} ab."


# ---------------------------------------------------------------- Experiment 4: Suche
def search_tables(n: int) -> dict:
    """Suchkosten über alle Starts a <= b <= n: je Ausgangsklasse und Reihenfolge Starts, Mittel, Median, Maximum (besuchte Stellungen); dazu die erreichbaren.
    Bis SEARCH_LIVE_MAX live gerechnet, darüber aus der eingefrorenen Messung."""
    if n > C.SEARCH_LIVE_MAX:
        e = F.search_entry(n)
        return {cls: {**{o: F.summary(e[cls][o]) for o in S.ORDERS}, "reach": {"starts": e[cls]["reach"]["starts"], "mean": e[cls]["reach"]["sum"] / e[cls]["reach"]["starts"]}, "frozen": True} for cls in ("P", "N")}
    res = S.search_all(n, G.p_set_flags(n))
    out = {}
    for cls in ("P", "N"):
        reach = res["reach"][cls]
        out[cls] = {o: S.summarize(res["visited"][cls][o]) for o in S.ORDERS}
        out[cls]["reach"] = {"starts": len(reach), "mean": sum(reach) / len(reach)}
        out[cls]["frozen"] = False
    return out


def start_pair(n: int, key: str) -> tuple[int, int]:
    """Einzelstart: (n, n), (n ÷ 2, n) oder das größte Beatty-Paar mit b_k <= n."""
    if key == "nn":
        return n, n
    if key == "halb":
        return n // 2, n
    if key == "paar":
        k = B.pair_count(n)
        return B.floor_phi(k), B.floor_phi(k) + k
    raise ValueError(f"unbekannter Start {key!r}")


def single_search(a: int, b: int) -> dict:
    """Einzelstart: Ausgang, besuchte Stellungen je Zugreihenfolge, erreichbare Stellungen und der Ausgang nach der Formel (eine Formelauswertung)."""
    res = {o: S.search(a, b, o) for o in S.ORDERS}
    return {"outcome": res["gross"][0], "visited": {o: res[o][1] for o in S.ORDERS}, "reach": S.reachable(a, b), "formula": B.formula_outcome(a, b)}


def verdict_search(n: int, tbl: dict, single: dict, start: tuple[int, int]):
    """Verdikt Experiment 4: Mittel der besuchten Stellungen je Reihenfolge, getrennt nach Ausgangsklasse (Zähleinheit: besuchte Stellungen, a ≤ b)."""
    nn, pp = tbl["N"], tbl["P"]
    g, k = S.ORDER_LABEL["gross"], S.ORDER_LABEL["klein"]
    text = (
        f"Mittel über alle {nn['gross']['starts']} N-Starts bis Haufen {n}: {de(nn['gross']['mean'])} besuchte Stellungen mit „{g}“, {de(nn['klein']['mean'])} mit „{k}“ "
        f"(alle erreichbaren: {de(nn['reach']['mean'])}); bei den {pp['gross']['starts']} P-Starts {de(pp['gross']['mean'])} gegen {de(pp['klein']['mean'])} "
        f"(alle erreichbaren: {de(pp['reach']['mean'])}). Die Reihenfolge ist eine Wahl, keine Fairness; Zähleinheit sind besuchte Stellungen (a ≤ b) mit Abbruch beim ersten Gewinnzug. "
        f"Der Einzelstart ({start[0]}, {start[1]}) ist ein Einzelfall, kein Mittelwert: {single['visited']['gross']} gegen {single['visited']['klein']} besuchte Stellungen "
        f"(erreichbar {single['reach']}; Ausgang {single['outcome']})."
    )
    return "info", text


# ---------------------------------------------------------------- Experiment 5: Regeln verändern
def variant_c(n: int, c: int) -> dict:
    """Diagonalzug nur bis c: P-Stellungen mit a <= b, davon Beatty-Paare des klassischen Spiels, und die Beatty-Paare des klassischen Spiels."""
    p = V.half(V.p_set_c(n, c))
    classic = V.half(B.beatty_set(n))
    return {"n": n, "c": c, "p": p, "classic": classic, "n_p": len(p), "both": len(p & classic), "equal": p == classic}


def verdict_variant_c(res: dict):
    """Verdikt Experiment 5 (a): wie viele P-Stellungen der eingeschränkten Regel sind Beatty-Paare (Stellungen a ≤ b, Haufen ≤ n)."""
    n, c = res["n"], res["c"]
    if res["equal"]:
        return "info", (
            f"Mit Diagonalzug nur bis c = {c} sind die {res['n_p']} P-Stellungen (a ≤ b, Haufen ≤ {n}) genau die Stellungen der Beatty-Vorhersage des klassischen Spiels "
            f"((0, 0) und die Beatty-Paare): die Einschränkung wirkt bei Haufen ≤ {n} nicht."
        )
    extra = "; c = 0 ist reines Nim (P = Diagonale)" if c == 0 else ""
    return "info", (
        f"Mit Diagonalzug nur bis c = {c} sind {res['both']} von {res['n_p']} P-Stellungen (a ≤ b, Haufen ≤ {n}) Stellungen der Beatty-Vorhersage des klassischen Spiels "
        f"((0, 0) und die Beatty-Paare; klassisch: {len(res['classic'])} Stellungen){extra}. Gilt nur für diese Regel und diesen Haufenbereich."
    )


def variant_alpha(alpha: int) -> dict:
    """Fraenkel-Variante (aus beiden Haufen k, l mit |k − l| < α) bei Haufen <= ALPHA_N: P-Stellungen, Vorhersage (A_m, A_m + α·m), Vergleich mit dem klassischen Spiel."""
    n = C.ALPHA_N
    p = V.p_set_alpha(n, alpha)
    pred = V.predicted_alpha(n, alpha)
    classic = B.beatty_set(n)
    return {"n": n, "alpha": alpha, "p": V.half(p), "n_p": len(V.half(p)), "pred_equal": p == pred, "classic_equal": p == classic, "both": len(V.half(p) & V.half(classic)), "classic": V.half(classic)}


def verdict_variant_alpha(res: dict):
    """Verdikt Experiment 5 (b): Vergleich der Fraenkel-Variante mit der Vorhersage (A_m, A_m + α·m) und mit dem klassischen Spiel."""
    a, n = res["alpha"], res["n"]
    pred = (
        f"alle gleich (A_m, A_m + {a}·m), A_m = kleinste noch nicht benutzte Zahl" if res["pred_equal"]
        else f"nicht gleich (A_m, A_m + {a}·m)"
    )
    if res["classic_equal"]:
        return "info", f"Fraenkel-Variante mit α = {a} (Haufen ≤ {n}): {res['n_p']} P-Stellungen (a ≤ b), dieselben wie im klassischen Spiel; {pred}. Bei α = 1 ist es die klassische Regel."
    return "info", (
        f"Fraenkel-Variante mit α = {a} (Haufen ≤ {n}): {res['n_p']} P-Stellungen (a ≤ b), davon {res['both']} auch im klassischen Spiel P ((0, 0) eingeschlossen; klassisch {len(res['classic'])} Stellungen); {pred}. "
        "Die Formel ist von Fraenkel (1982, hier nach Duchêne u. a. 2017); hier nur gemessen, und nur für α = 1 bis 5."
    )
