"""Faire Suche nach dem Ausgang einer Wythoff-Stellung und ihre Kosten in besuchten Stellungen.

Die Suche bricht beim ersten Gewinnzug ab, speichert Zwischenergebnisse je Anfrage und nutzt die Symmetrie (kanonisch a <= b). Zähleinheit:
besuchte Stellungen = Einträge im Zwischenspeicher (Multimengen a <= b). Die Zugreihenfolge ist eine WAHL, keine Fairness-Eigenschaft:
„groß“ probiert zuerst den Zug mit der kleinsten Restsumme, „klein“ den mit der größten. Gleiche Restsummen behalten die Reihenfolge
Haufen a, Haufen b, beide (stabile Sortierung).

Die Formel ist eine andere Einheit (Formelauswertungen mit einer ganzzahligen Wurzel) und steht nie in derselben Spalte wie besuchte Stellungen."""

from __future__ import annotations

from statistics import median

from wyt_game import canon

ORDERS = ("gross", "klein")
ORDER_LABEL = {"gross": "große Züge zuerst", "klein": "kleine Züge zuerst"}


def search(a: int, b: int, order: str) -> tuple[str, int]:
    """(Ausgang "P"/"N", besuchte Stellungen). order: "gross" oder "klein"."""
    if order not in ORDERS:
        raise ValueError(f"unbekannte Zugreihenfolge {order!r}")
    memo: dict[tuple[int, int], bool] = {}
    sign = 1 if order == "gross" else -1

    def wins(x: int, y: int) -> bool:
        key = canon(x, y)
        if key in memo:
            return memo[key]
        x, y = key
        cand = [(x - k, y) for k in range(1, x + 1)] + [(x, y - k) for k in range(1, y + 1)] + [(x - k, y - k) for k in range(1, x + 1)]
        cand.sort(key=lambda t: sign * (t[0] + t[1]))
        res = False
        for c in cand:
            if not wins(*c):
                res = True
                break
        memo[key] = res
        return res

    w = wins(a, b)
    return ("N" if w else "P"), len(memo)


def reachable(a: int, b: int) -> int:
    """Zahl der erreichbaren kanonischen Stellungen (x <= y, x <= min(a, b), y <= max(a, b)) = alles, was die rohe Rückwärtsinduktion anfasst."""
    a, b = canon(a, b)
    return (a + 1) * (b + 1) - a * (a + 1) // 2


def search_all(n: int, p: set[tuple[int, int]]) -> dict:
    """Alle Starts a <= b <= n mit beiden Zugreihenfolgen. Prüft den Ausgang gegen die Wahrheit p (Fehler, wenn er abweicht).
    Rückgabe je Ausgangsklasse ("P"/"N") und Reihenfolge: die Listen der besuchten Stellungen; dazu die Listen der erreichbaren."""
    visited = {c: {o: [] for o in ORDERS} for c in ("P", "N")}
    reach = {"P": [], "N": []}
    for a in range(n + 1):
        for b in range(a, n + 1):
            truth = "P" if (a, b) in p else "N"
            for o in ORDERS:
                res, v = search(a, b, o)
                if res != truth:
                    raise ValueError(f"Suche irrt bei {(a, b)} ({o}): {res} statt {truth}")
                visited[truth][o].append(v)
            reach[truth].append(reachable(a, b))
    return {"visited": visited, "reach": reach}


def summarize(values: list[int]) -> dict:
    """Starts, Mittel, Median, Maximum einer Liste besuchter Stellungen."""
    return {"starts": len(values), "mean": sum(values) / len(values), "median": median(values), "max": max(values)}
