"""Grundy-Werte (Nim-Werte) des Wythoff-Spiels.

Zwei Wege:
* `grundy_table`: mex über Zeile, Spalte und Diagonale (Bitmasken). Mit `diag=False` entsteht absichtlich das Spiel OHNE Diagonalzug,
  dessen Grundy-Wert a XOR b ist (zwei Nim-Haufen): die Gegenprobe dafür, dass die Diagonale den Unterschied macht.
* `grundy_by_product`: die Wahrheit ohne mex. G(a, b) ist das eine h, für das (a, b, h) im Produktspiel Wythoff + Nim-Haufen h
  eine P-Stellung ist (Sprague-Grundy: Normalspiel, unparteiisch, endlich)."""

from __future__ import annotations

from wyt_game import options


def mex_mask(m: int) -> int:
    """Kleinste nichtnegative ganze Zahl, deren Bit in der Maske m nicht gesetzt ist."""
    return ((~m) & (m + 1)).bit_length() - 1


def grundy_table(n: int, diag: bool = True) -> list[list[int]]:
    """G[a][b] für Haufen <= n. Ohne Diagonale (diag=False) ist es die Nim-Tabelle a XOR b."""
    g = [[0] * (n + 1) for _ in range(n + 1)]
    col = [0] * (n + 1)
    dg = [0] * (2 * n + 1)
    for x in range(n + 1):
        rm = 0
        for y in range(n + 1):
            m = rm | col[y] | (dg[y - x + n] if diag else 0)
            v = mex_mask(m)
            g[x][y] = v
            bit = 1 << v
            rm |= bit
            col[y] |= bit
            dg[y - x + n] |= bit
    return g


def grundy_by_product(n: int) -> dict[tuple[int, int], int]:
    """Wahrheit für G ohne mex: je Stellung das eine h mit (a, b, h) als P-Stellung des Produkts Wythoff + Nim-Haufen h."""
    top = 2 * n + 2
    p3: set[tuple[int, int, int]] = set()
    out: dict[tuple[int, int], int] = {}
    for a in range(n + 1):
        for b in range(n + 1):
            opts = list(options(a, b))
            hits: list[int] = []
            for h in range(top + 1):
                if hits:
                    continue  # der Nim-Haufen-Zug h -> hits[0] führt in P: (a, b, h) ist N
                if not any((o[0], o[1], h) in p3 for o in opts):
                    p3.add((a, b, h))
                    hits.append(h)
            if len(hits) != 1:
                raise ValueError(f"kein h für {(a, b)}")
            out[(a, b)] = hits[0]
    return out


def nim_share(g: list[list[int]], n: int) -> dict:
    """Kennzahlen der Zellen mit Haufen <= n aus der Tabelle g: Zellen, größter G, G > a + b, Zellen mit G = a XOR b."""
    cells = (n + 1) ** 2
    biggest = max(max(g[a][: n + 1]) for a in range(n + 1))
    over = sum(1 for a in range(n + 1) for b in range(n + 1) if g[a][b] > a + b)
    xor = sum(1 for a in range(n + 1) for b in range(n + 1) if g[a][b] == (a ^ b))
    return {"n": n, "cells": cells, "max_g": biggest, "over_sum": over, "xor_cells": xor}
