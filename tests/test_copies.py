"""Kopier-Test: `modul_frisch.py` ist eine unveränderte Kopie aus der Demo-Sammlung (DEMO-PLAYBOOK §3, „Hilfsmodule nach einem Update neu laden“).

Eine Änderung an der Kopie bricht diesen Test (gespeicherter Hash über den Quelltext, Zeilenenden normalisiert); wer die Datei ändern will, ändert die
Quelle und zieht alle Kopien in einer Welle nach. Liegt die Quelle (`taktik-muster-demo`) im Projektordner, wird zusätzlich Byte für Byte verglichen;
in der CI fehlt sie, dort gilt nur der Hash."""

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HASH_MODUL_FRISCH = "68af7784ee3c1774c48837c5764a4981691c04bd89dad833c2528fae61f68b2f"


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def test_modul_frisch_ist_unveraendert():
    assert _hash(ROOT / "modul_frisch.py") == HASH_MODUL_FRISCH


def test_modul_frisch_stimmt_mit_der_quelle_ueberein_falls_vorhanden():
    quelle = ROOT.parent / "taktik-muster-demo" / "modul_frisch.py"
    if not quelle.is_file():
        return
    assert _hash(quelle) == _hash(ROOT / "modul_frisch.py")


def test_der_hash_findet_eine_veraenderte_kopie(tmp_path):
    """Eingebauter Fehler: ein einziges geändertes Zeichen ändert den Hash."""
    kopie = tmp_path / "modul_frisch.py"
    kopie.write_bytes((ROOT / "modul_frisch.py").read_bytes() + b"# x\n")
    assert _hash(kopie) != HASH_MODUL_FRISCH
