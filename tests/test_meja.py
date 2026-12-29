import os
import sys

import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
import adu  # noqa: E402
import meja  # noqa: E402
import naskah  # noqa: E402


def _siap(monkeypatch, skor):
    it = iter(skor)
    monkeypatch.setattr(naskah, "tulis", lambda *a, **k: {"adegan": [["x"]]})
    monkeypatch.setattr(adu, "hook", lambda b, nk, s: nk)
    monkeypatch.setattr(meja, "_arena", lambda s: None)
    monkeypatch.setattr(meja, "_cetak", lambda *a: None)
    monkeypatch.setattr(meja, "nilai", lambda *a, **k: (lambda n: {"nilai": n, "lulus": n >= 7, "catatan": [], "arena": None, "juri": []})(next(it)))


def test_wajib_memakai_nilai_tertinggi(monkeypatch):
    _siap(monkeypatch, [3, 5, 4, 2, 2, 2, 2])
    h = meja.pilih({"topik": "harga_wajar"}, "g", "", 1, wajib=True)["meja"]
    assert h["nilai"] == 5 and not h["lulus"]


def test_tanpa_wajib_tetap_ditolak(monkeypatch):
    _siap(monkeypatch, [3, 5, 4, 2, 2, 2, 2])
    with pytest.raises(meja.Tolak):
        meja.pilih({"topik": "harga_wajar"}, "g", "", 1)
