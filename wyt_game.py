"""Das Wythoff-Spiel selbst und seine Wahrheit: Rückwärtsinduktion mit expliziter Optionenliste.

Regel (Normalspiel): zwei Haufen (a, b); ein Zug nimmt beliebig viele (mindestens 1) Steine aus EINEM Haufen oder gleich viele
(mindestens 1, höchstens min(a, b)) aus BEIDEN Haufen. Wer nicht ziehen kann, verliert. Unparteiisch und endlich.

`p_set` ist die Wahrheit: P (der Zug-Nachfolger gewinnt, der Ziehende verliert) genau dann, wenn keine Option P ist.
Weder mex noch XOR noch die Beatty-Formel kommen darin vor. `p_set_flags` ist dieselbe Definition mit Zeilen-, Spalten- und
Diagonalmarken statt Optionenliste (schnell); die Tests halten beide gegeneinander."""

from __future__ import annotations


def options(a: int, b: int):
    """Alle Zielstellungen eines Zugs aus (a, b), explizit nach der Regel: erst Haufen a, dann Haufen b, dann beide gleich viel."""
    for k in range(1, a + 1):
        yield (a - k, b)
    for k in range(1, b + 1):
        yield (a, b - k)
    for k in range(1, min(a, b) + 1):
        yield (a - k, b - k)


def canon(a: int, b: int) -> tuple[int, int]:
    """Kanonische Form (a <= b): die Stellung ist symmetrisch, (a, b) und (b, a) haben denselben Ausgang."""
    return (a, b) if a <= b else (b, a)


def p_set(n: int, opts=options) -> set[tuple[int, int]]:
    """Alle P-Stellungen mit Haufen <= n durch Rückwärtsinduktion. Die lexikografische Reihenfolge stellt sicher, dass jede Option
    vor ihrer Ausgangsstellung entschieden ist (jede Option hat einen kleineren Haufen)."""
    p: set[tuple[int, int]] = set()
    for a in range(n + 1):
        for b in range(n + 1):
            if not any(o in p for o in opts(a, b)):
                p.add((a, b))
    return p


def p_set_flags(n: int) -> set[tuple[int, int]]:
    """Dieselbe Definition mit Marken: eine P-Stellung sperrt ihre Zeile, ihre Spalte und ihre Diagonale für später (jede dieser
    Stellungen hätte sie als Option)."""
    p: set[tuple[int, int]] = set()
    row = [False] * (n + 1)
    col = [False] * (n + 1)
    diag = [False] * (2 * n + 1)
    for a in range(n + 1):
        for b in range(n + 1):
            if not (row[a] or col[b] or diag[b - a + n]):
                p.add((a, b))
                row[a] = col[b] = diag[b - a + n] = True
    return p


def winning_moves(a: int, b: int, p: set[tuple[int, int]]) -> list[tuple[int, int]]:
    """Optionen von (a, b), die P-Stellungen sind (in der Reihenfolge von `options`). Leer genau dann, wenn (a, b) selbst P ist."""
    return [o for o in options(a, b) if o in p]
