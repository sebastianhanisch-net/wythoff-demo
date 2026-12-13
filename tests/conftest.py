"""Gemeinsame Fixtures: die Mini-Instanzen, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(10000)  # die Suche rekursiert so tief wie ein Zugweg (bis a + b)

import wyt_game as G  # noqa: E402
import wyt_grundy as GR  # noqa: E402


@pytest.fixture(scope="session")
def p60():
    """P-Stellungen mit Haufen <= 60 nach der Optionenliste (die Wahrheit): 47 Stück."""
    return G.p_set(60)


@pytest.fixture(scope="session")
def grundy260():
    """Grundy-Tabelle (mex) für Haufen <= 260, einmal je Testlauf."""
    return GR.grundy_table(260)
