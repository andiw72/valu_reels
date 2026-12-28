"""Uji penjadwal satu reel per hari: python3 -m pytest tests/test_detak.py"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pipeline"))
import detak as D  # noqa: E402

D.ANTREAN = [("x1", "topik1", {}), ("x2", "topik2", {"visual": "sinema3d"}), ("x3", "topik3", {})]
T = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=D.WIB)  # noqa: E731
SENIN, SELASA = "2026-12-28", "2026-12-29"
X1 = {"id": "2026-12-20-x1", "status": "terbit"}


def test_stok_lulus_tidak_tayang_sebelum_jamnya():
    riw = [X1, {"id": f"{SENIN}-a", "status": "draft"}, {"id": "2026-12-26-x2", "status": "draft"}, {"id": "2026-12-27-x3", "status": "draft"}]
    K = {f"{SENIN}-a": {"status": "lulus"}, "2026-12-26-x2": {"status": "lulus"}, "2026-12-27-x3": {"status": "lulus"}}
    a = D.putuskan(T(f"{SENIN}T09:00"), riw, K, 0)
    assert a is None or a[0] != "terbit-rilis.yml"
    assert D.putuskan(T(f"{SENIN}T11:46"), riw, K, 0) == ("terbit-rilis.yml", {"id": f"{SENIN}-a"})


def test_satu_per_hari():
    riw = [X1, {"id": "2026-12-26-x2", "status": "draft"}]
    a = D.putuskan(T(f"{SELASA}T19:00"), riw, {"2026-12-26-x2": {"status": "lulus"}}, 1)
    assert a is None or a[0] != "terbit-rilis.yml"


def test_draf_baru_dinilai_dulu():
    riw = [X1, {"id": f"{SENIN}-a", "status": "draft"}]
    assert D.putuskan(T(f"{SENIN}T12:00"), riw, {}, 0) == ("kurasi.yml", {"id": f"{SENIN}-a"})
    assert D.putuskan(T(f"{SENIN}T12:00"), riw, {f"{SENIN}-a": {"status": "ulang"}}, 0)[0] == "kurasi.yml"


def test_belum_lulus_direvisi_bukan_tayang():
    riw = [X1, {"id": f"{SENIN}-a", "status": "draft"}]
    wf, i = D.putuskan(T(f"{SENIN}T12:00"), riw, {f"{SENIN}-a": {"status": "revisi", "bidang": ["naskah"]}}, 0)
    assert wf == "produksi.yml" and i["revisi"] == f"{SENIN}-a" and i["posting"] == "false" and i["tanggal"] == SENIN
    wf, i = D.putuskan(T(f"{SENIN}T12:00"), riw, {f"{SENIN}-a": {"status": "revisi", "bidang": ["visual"], "sinema3d": True}}, 0)
    assert wf == "render-ulang.yml"


def test_ditahan_diganti_stok():
    riw = [X1, {"id": f"{SENIN}-a", "status": "draft"}, {"id": "2026-12-26-x2", "status": "draft"}]
    K = {f"{SENIN}-a": {"status": "ditahan"}, "2026-12-26-x2": {"status": "lulus"}}
    assert D.putuskan(T(f"{SENIN}T11:50"), riw, K, 0) == ("terbit-rilis.yml", {"id": "2026-12-26-x2"})


def test_tidak_ada_yang_lulus_tidak_tayang():
    riw = [X1] + [{"id": f"2026-12-27-{q}", "status": "draft"} for q in ("x2", "x3")] + [{"id": f"{SELASA}-a", "status": "draft"}]
    K = {r["id"]: {"status": "ditahan"} for r in riw[1:]}
    for jam in ("12:00", "18:50", "21:00"):
        a = D.putuskan(T(f"{SELASA}T{jam}"), riw, K, 0)
        assert a is None or a[0] != "terbit-rilis.yml"


def test_stok_disiapkan_dari_hari_sebelumnya():
    # Minggu malam, sudah tayang hari ini: harga wajar Senin dibuat setelah 17:00, bukan sebelumnya
    wf, i = D.putuskan(T("2026-12-27T17:05"), [X1], {}, 1)
    assert wf == "produksi.yml" and i["slot"] == "a" and i["tanggal"] == SENIN
    wf, i = D.putuskan(T("2026-12-27T13:00"), [X1], {}, 1)
    assert wf == "produksi.yml" and i["slot"] == "x2" and i["visual"] == "sinema3d"


def test_di_luar_jam_tayang():
    riw = [X1, {"id": f"{SENIN}-a", "status": "draft"}]
    a = D.putuskan(T(f"{SENIN}T22:00"), riw, {f"{SENIN}-a": {"status": "lulus"}}, 0, boleh_tayang_sekarang=False)
    assert a is None or a[0] != "terbit-rilis.yml"


def test_terbit_permintaan_pemilik_jatuh_tempo():
    import datetime as dt
    import detak
    import detak_lama
    for m in (detak, detak_lama):
        f = lambda j, mn: [x[2] for x in m.jatuh_tempo(dt.datetime(2026, 12, 28, j, mn, tzinfo=m.WIB)) if x[0] == "terbit-rilis.yml"]
        assert f(18, 39) == [] and f(18, 41) == [{"id": "2026-12-27-c1", "paksa": "true"}]


def test_harga_wajar_ditolak_tidak_menghalangi_stok(monkeypatch):
    import datetime as dt
    import detak
    n = dt.datetime(2026, 12, 28, 15, 5, tzinfo=detak.WIB)
    monkeypatch.setattr(detak, "ANTREAN", [("x3", "lama", {}), ("x4", "bunga_lps", {})]); riw = [{"id": "2026-12-20-x3", "status": "terbit"}]
    assert detak.putuskan(n, riw, {}, 0)[1]["slot"] == "a"
    assert detak.putuskan(n, riw, {}, 0, rutin_gagal=True)[1]["slot"] == "x4"
    assert detak.putuskan(n, riw, {}, 1, rutin_gagal=True)[1]["slot"] == "x4"   # hari ini terisi: disiapkan untuk besok
