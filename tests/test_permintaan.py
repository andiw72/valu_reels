import datetime as dt
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
import permintaan as P  # noqa: E402

RIW = [{"id": "2026-12-13-q1", "tanggal": "2026-12-13", "status": "terbit", "kode": "AADI"},
       {"id": "2026-12-22-a", "status": "terbit", "kode": "RATU", "kode_list": ["RATU", "RAJA"]},
       {"id": "2026-12-20-a", "status": "draft", "kode": "ANTM"}]


def test_sudah_tayang_90_hari():
    assert set(P.sudah_tayang(RIW, dt.date(2026, 12, 28))) == {"AADI", "RATU", "RAJA"}
    assert "AADI" not in P.sudah_tayang(RIW, dt.date(2027, 4, 1))


def test_antrean_melewati_yang_sudah_tayang(monkeypatch):
    rows = [{"kode": k, "username": u, "comment_id": u, "waktu": "2026-12-14T03:00:00+00:00", "status": "antre", "suka": s}
            for k, u, s in (("AADI", "x", 9), ("ANTM", "y", 0))]
    monkeypatch.setattr(P, "semua", lambda: rows)
    assert P.berikut({"AADI", "ANTM"}) == "AADI"
    assert P.berikut({"AADI", "ANTM"}, P.sudah_tayang(RIW, dt.date(2026, 12, 28))) == "ANTM"
