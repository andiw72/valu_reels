"""Rotasi mingguan 14 slot (2 reel/hari), arahan pemilik 11 Des 2026; berlaku mulai Senin 14 Des 2026.

Kuota per kategori per minggu (Senin 00:00 sampai Minggu 23:59 WIB). Status "terpakai minggu ini" dihitung langsung dari
data/riwayat.jsonl (field `kategori`, atau dipetakan dari `topik_dasar` untuk reel lama), jadi tidak ada file state terpisah
yang bisa tidak sinkron. Aturan "gugur setelah tayang": topik, emiten, atau instrumen yang sudah tayang minggu ini tidak dipilih
lagi sampai Senin berikutnya.

Kategori yang pembuatnya belum ada di topik.py dilewati (tercatat di status). Slot yang tidak bisa diisi kategori
berkuota diisi cerita karakter sebagai pengisi (ditandai `pengisi: true` di riwayat).

python3 pipeline/rotasi.py [YYYY-MM-DD]   # cetak status minggu itu
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

MULAI = dt.date(2026, 12, 14)
KUOTA = {  # kategori: kali per minggu
    "harga_wajar": 3,   # bedah harga wajar saham IHSG (Senin, Rabu, Jumat slot a: keputusan pemilik 9 Des 2026)
    "makro": 2,         # berita makroekonomi global dan nasional
    "tokoh": 1,         # tokoh politik/pengusaha dan dampaknya ke emiten
    "kongres": 1,       # saham AS dan transaksi anggota Kongres
    "insider": 1,       # transaksi orang dalam emiten IDX
    "cerita": 1,        # cerita naratif atau simulasi karakter
    "prabowo": 1,       # pidato Presiden terbaru: poin kunci (kutipan teks dan sumber saja, tanpa potongan video atau suara)
    "tren": 2,          # tren non-finansial yang berdampak ke perilaku uang
    "instrumen": 2,     # rotasi instrumen, satu instrumen sekali per minggu
}
INSTRUMEN = ["crypto", "emas", "rdpu", "komoditas", "obligasi"]  # obligasi: kupon, yield, harga (tambahan pemilik 11 Des 2026)
BERITA_KATEGORI = {"rupiah_2027": "makro", "wapres_lhkpn": "tokoh", "berita_makro": "makro", "berita_tokoh": "tokoh", "berita_prabowo": "prabowo", "berita_insider": "insider", "berita_kongres": "kongres"}


def kategori_dari(r):
    if r.get("kategori"):
        return r["kategori"]
    t = r.get("topik_dasar") or r.get("topik")
    if t in ("harga_wajar", "tren"):
        return t
    return BERITA_KATEGORI.get(t, "cerita")


def senin(tgl):
    return tgl - dt.timedelta(days=tgl.weekday())


def minggu_ini(riw, tgl):
    a = senin(tgl); b = a + dt.timedelta(days=7)
    return [r for r in riw if r.get("tanggal") and a <= dt.date.fromisoformat(r["tanggal"]) < b]


def pembuat():
    """Kategori yang sudah punya pembuat topik: {kategori: [nama topik]}."""
    import topik
    ada = {"harga_wajar": ["harga_wajar"], "tren": ["tren"],
           "cerita": [t for t in topik.TOPIK if t not in ("harga_wajar", "tren")]}
    for nama, kat in getattr(topik, "KATEGORI_BARU", {}).items():  # pembuat kategori baru mendaftar di sini (tahap 2)
        ada.setdefault(kat, []).append(nama)
    return ada


def status(riw, tgl):
    m = minggu_ini(riw, tgl); pakai = {}
    for r in m:
        if r.get("pengisi"):
            continue
        k = kategori_dari(r); pakai[k] = pakai.get(k, 0) + 1
    ada = pembuat()
    return {k: {"kuota": q, "terpakai": pakai.get(k, 0), "sisa": max(0, q - pakai.get(k, 0)), "pembuat": k in ada}
            for k, q in KUOTA.items()}


def gugur(riw, tgl):
    """Yang sudah tayang minggu ini: topik_dasar, kode emiten, instrumen, judul tren."""
    m = minggu_ini(riw, tgl)
    return {"topik": {r.get("topik_dasar") for r in m},
            "kode": {r.get("kode") for r in m if r.get("kode")} | {k for r in m for k in (r.get("kode_list") or [])},
            "instrumen": {r.get("instrumen") for r in m if r.get("instrumen")}}


def slot_tersisa(tgl, slot):
    """Jumlah slot rutin (termasuk slot ini) dari sekarang sampai Minggu."""
    hari = 6 - tgl.weekday()
    return hari * 2 + (2 if slot == "a" else 1)


def skor(kat, st, tgl, slot, riw, b=None):
    """Skor 0-100: urgensi kuota 40, bobot performa 30, variasi format 20, kesegaran 10."""
    s = st[kat]
    urg = min(1.0, s["sisa"] / max(1, slot_tersisa(tgl, slot) / 2))
    perf = (b or {}).get(kat, {}).get("rata", 50.0) / 100
    akhir = kategori_dari(riw[-1]) if riw else None
    var = 0.0 if kat == akhir else 1.0
    segar = 1.0 if kat in ("tren", "makro", "tokoh", "prabowo", "kongres", "insider") else 0.5
    return round(40 * urg + 30 * perf + 20 * var + 10 * segar, 1)


def pilih_kategori(tgl, slot, riw, ada_tren=False):
    """(kategori, skor, pengisi). Harga wajar tetap terkunci di Senin/Rabu/Jumat slot a (diatur produksi.pilih)."""
    st = status(riw, tgl)
    import belajar
    b = belajar.bobot().get("kategori", {})
    calon = [k for k, s in st.items() if s["sisa"] > 0 and s["pembuat"] and k != "harga_wajar" and (k != "tren" or ada_tren)]
    if not calon:
        return "cerita", 0.0, True
    sk = {k: skor(k, st, tgl, slot, riw, b) for k in calon}
    k = max(sk, key=sk.get)
    return k, sk[k], False


def aktif(tgl):
    return tgl >= MULAI


if __name__ == "__main__":
    import belajar
    tgl = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()
    riw = belajar.riwayat()
    print("minggu mulai", senin(tgl).isoformat())
    for k, s in status(riw, tgl).items():
        print(f"  {k:12} {s['terpakai']}/{s['kuota']}  sisa {s['sisa']}  {'' if s['pembuat'] else '(pembuat belum ada)'}")
    print("gugur:", json.dumps({k: sorted(x for x in v if x) for k, v in gugur(riw, tgl).items()}, ensure_ascii=False))
