"""Zeilen der Grundy-Tabelle und ihre additive Periodizität (im Fenster beobachtet, nicht bewiesen).

Eine Zeile x der Tabelle G(x, y) heißt additiv periodisch mit (Vorperiode y0, Periode p), wenn G(x, y + p) = G(x, y) + p für alle
y >= y0 gilt (y0 = Zahl der Anfangswerte davor, gezählt ab y = 0). Der Beweis, dass jede Zeile so endet, steht in der Literatur
(Dress, Flammenkamp, Pink 1999); hier wird nur ein Fenster von Spalten angesehen.

Regel für „beobachtet“ (nach dem Gegenlesen): Mit D(y) = G(x, y) - y hat die ZWEITE Hälfte des Fensters eine kleinste Periode p
(Randfunktion/KMP). „Beobachtet“ heißt: 3 p <= Länge dieser Hälfte; die Vorperiode y0 ist dann der Anfang des längsten
p-periodischen Rests im GANZEN Fenster. Sonst „nicht entschieden im Fenster“ (nie „nicht periodisch“)."""

from __future__ import annotations

from array import array


def strip(rows: int, window: int) -> list[array]:
    """Die Zeilen 0..rows der Tabelle, Spalten 0..window-1. Zeile x hängt nur von den Zeilen < x (Spalte, Diagonale) und von sich selbst ab,
    deshalb genügt ein Streifen. G(x, y) = kleinste Zahl, die in Zeile x links von y, in Spalte y über x und auf der Diagonale vorkommt."""
    out: list[array] = []
    for x in range(rows + 1):
        used: set[int] = set()
        low = 0
        g_row = array("i", bytes(4 * window))
        for y in range(window):
            extra = {out[xp][y] for xp in range(x)}
            for d in range(1, min(x, y) + 1):
                extra.add(out[x - d][y - d])
            while low in used:
                low += 1
            v = low
            while v in used or v in extra:
                v += 1
            g_row[y] = v
            used.add(v)
        out.append(g_row)
    return out


def additive_periodic(g, y0: int, p: int) -> bool:
    """Gilt G(y + p) = G(y) + p für alle y >= y0 im Fenster? (Beobachtung im Fenster, kein Beweis.)"""
    return all(g[y + p] == g[y] + p for y in range(y0, len(g) - p))


def row_period(g) -> tuple[int, int] | None:
    """(Vorperiode y0, Periode p) nach der Regel oben, oder None = „nicht entschieden im Fenster“."""
    window = len(g)
    d = [g[y] - y for y in range(window)]
    tail = d[window // 2:]
    length = len(tail)
    if length == 0:
        return None
    border = [0] * length
    k = 0
    for i in range(1, length):
        while k and tail[i] != tail[k]:
            k = border[k - 1]
        if tail[i] == tail[k]:
            k += 1
        border[i] = k
    p = length - border[-1]
    if 3 * p > length:
        return None
    last_bad = -1
    for y in range(window - p):
        if d[y] != d[y + p]:
            last_bad = y
    return last_bad + 1, p


def deviation_range(g) -> tuple[int, int]:
    """(kleinstes, größtes) G(x, y) - y im Fenster."""
    d = [g[y] - y for y in range(len(g))]
    return min(d), max(d)
