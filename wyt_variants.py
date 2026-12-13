"""Regelvarianten des Wythoff-Spiels: wann bleiben die P-Stellungen die Beatty-Paare des klassischen Spiels?

* Variante c: der Diagonalzug (gleich viele aus beiden Haufen) ist nur für k <= c erlaubt. c = 0 ist reines Nim mit zwei Haufen (P = Diagonale).
* Variante alpha (Fraenkel): aus beiden Haufen darf man k bzw. l >= 1 nehmen, wenn |k - l| < alpha. alpha = 1 ist das klassische Spiel.
  Die Vorhersage (A_m, A_m + alpha m) mit A_m = kleinste noch nicht benutzte Zahl stammt aus der Literatur (Fraenkel; aus dem Gedächtnis,
  vor Veröffentlichung am Original prüfen); hier wird sie nur gemessen.

Jede Variante hat zwei Fassungen: `*_slow` rechnet streng nach der Definition (Orakel, nur kleine n), die schnelle Fassung nutzt Marken."""

from __future__ import annotations

PairSet = set[tuple[int, int]]


def p_set_c_slow(n: int, c: int) -> PairSet:
    """Variante c nach der Definition: keine Option aus einem Haufen oder aus beiden mit k <= c darf P sein."""
    p: PairSet = set()
    for a in range(n + 1):
        for b in range(n + 1):
            if any((a - k, b) in p for k in range(1, a + 1)) or any((a, b - k) in p for k in range(1, b + 1)):
                continue
            if any((a - k, b - k) in p for k in range(1, min(a, b, c) + 1)):
                continue
            p.add((a, b))
    return p


def p_set_c(n: int, c: int) -> PairSet:
    """Variante c mit Zeilen- und Spaltenmarken (schnell); die Diagonale wird nur bis c zurückgeschaut."""
    p: PairSet = set()
    row = [False] * (n + 1)
    col = [False] * (n + 1)
    for a in range(n + 1):
        for b in range(n + 1):
            if row[a] or col[b]:
                continue
            if any((a - k, b - k) in p for k in range(1, min(a, b, c) + 1)):
                continue
            p.add((a, b))
            row[a] = col[b] = True
    return p


def p_set_alpha_slow(n: int, alpha: int) -> PairSet:
    """Fraenkel-Variante nach der Definition (alle Zugpaare k, l mit |k - l| < alpha einzeln geprüft)."""
    p: PairSet = set()
    for a in range(n + 1):
        for b in range(n + 1):
            dead = any((a - k, b) in p for k in range(1, a + 1)) or any((a, b - k) in p for k in range(1, b + 1))
            if not dead:
                for k in range(1, a + 1):
                    for el in range(max(1, k - alpha + 1), min(b, k + alpha - 1) + 1):
                        if (a - k, b - el) in p:
                            dead = True
                            break
                    if dead:
                        break
            if not dead:
                p.add((a, b))
    return p


def p_set_alpha(n: int, alpha: int) -> PairSet:
    """Fraenkel-Variante, schnell: Einzelzüge über Marken, Doppelzüge über die bisher gefundenen P-Stellungen."""
    p: PairSet = set()
    row = [False] * (n + 1)
    col = [False] * (n + 1)
    for a in range(n + 1):
        for b in range(n + 1):
            if row[a] or col[b]:
                continue
            if any(0 < a - x and 0 < b - y and abs((a - x) - (b - y)) < alpha for x, y in p if x < a and y < b):
                continue
            p.add((a, b))
            row[a] = col[b] = True
    return p


def predicted_alpha(n: int, alpha: int) -> PairSet:
    """Vorhersage (A_m, A_m + alpha m) und Spiegelungen, A_m = kleinste noch nicht benutzte Zahl (Literatur, hier nur gemessen)."""
    used = {0}
    s: PairSet = {(0, 0)}
    m = 0
    while True:
        m += 1
        first = 1
        while first in used:
            first += 1
        second = first + alpha * m
        if second > n:
            break
        used.update((first, second))
        s.add((first, second))
        s.add((second, first))
    return s


def half(p: PairSet) -> PairSet:
    """Nur die Stellungen mit a <= b (jede Spiegelung einmal)."""
    return {q for q in p if q[0] <= q[1]}
