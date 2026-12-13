"""Beatty-Paare des Goldenen Schnitts: a_k = floor(k * phi), b_k = a_k + k = floor(k * phi^2).

Der Satz von Wythoff (P-Stellungen sind genau diese Paare und ihre Spiegelungen) ist ein Satz der Literatur; hier wird er nur
gemessen. Alles exakt in ganzen Zahlen: floor((k + sqrt(5 k^2)) / 2) mit ganzzahliger Wurzel. Ein double-phi weicht bis
k = 3 000 000 nie ab (Messung), ein auf wenige Stellen abgeschnittenes phi dagegen früh."""

from __future__ import annotations

from math import isqrt


def floor_phi(k: int) -> int:
    """floor(k * phi), exakt: (k + isqrt(5 k^2)) // 2. Für k = 0 ist das 0."""
    return (k + isqrt(5 * k * k)) // 2


def beatty_pairs(kmax: int) -> list[tuple[int, int]]:
    """Die Paare (a_k, b_k) für k = 1..kmax."""
    return [(floor_phi(k), floor_phi(k) + k) for k in range(1, kmax + 1)]


def beatty_set(n: int) -> set[tuple[int, int]]:
    """Vorhersage der P-Stellungen mit Haufen <= n: (0, 0), alle Paare mit b_k <= n und ihre Spiegelungen."""
    s = {(0, 0)}
    k = 1
    while floor_phi(k) + k <= n:
        a, b = floor_phi(k), floor_phi(k) + k
        s.add((a, b))
        s.add((b, a))
        k += 1
    return s


def pair_count(n: int) -> int:
    """Zahl der Paare (a_k, b_k) mit b_k <= n."""
    k = 0
    while floor_phi(k + 1) + k + 1 <= n:
        k += 1
    return k


def mex_pairs(kmax: int) -> list[tuple[int, int]]:
    """Wythoffs eigene Beschreibung: a_k = kleinste noch nicht benutzte positive Zahl, b_k = a_k + k."""
    used: set[int] = set()
    out = []
    for k in range(1, kmax + 1):
        a = 1
        while a in used:
            a += 1
        out.append((a, a + k))
        used.add(a)
        used.add(a + k)
    return out


def formula_outcome(a: int, b: int) -> str:
    """Ausgang nach der Formel: eine ganzzahlige Wurzel je Frage. Für a <= b ist k = b - a und (a, b) genau dann P, wenn a = floor(k phi)."""
    a, b = (a, b) if a <= b else (b, a)
    return "P" if a == floor_phi(b - a) else "N"


def truncated_phi(d: int) -> int:
    """floor(phi * 10^d): phi auf d Nachkommastellen abgeschnitten, als ganze Zahl (Zähler über 10^d)."""
    return (10**d + isqrt(5 * 10 ** (2 * d))) // 2


def first_deviation(d: int, kmax: int) -> int | None:
    """Kleinstes k <= kmax mit floor(k * phi_d) != floor(k * phi), phi_d = phi auf d Stellen abgeschnitten; None, wenn keines gefunden."""
    m = truncated_phi(d)
    scale = 10**d
    for k in range(1, kmax + 1):
        if (k * m) // scale != floor_phi(k):
            return k
    return None


def is_fibonacci(k: int) -> bool:
    """Ist k eine Fibonacci-Zahl (1, 2, 3, 5, 8, ...)? Prüfung über die Folge selbst."""
    a, b = 1, 2
    while b < k:
        a, b = b, a + b
    return k in (1, 2) or b == k
