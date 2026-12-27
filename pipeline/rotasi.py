"""Rotasi mingguan 14 slot (2 reel/hari), arahan pemilik 11 Des 2026; berlaku mulai Senin 14 Des 2026.

Kuota per kategori per minggu (Senin 00:00 sampai Minggu 23:59 WIB). Status "terpakai minggu ini" dihitung langsung dari
data/riwayat.jsonl (field `kategori`, atau dipetakan dari `topik_dasar` untuk reel lama), jadi tidak ada file state terpisah
yang bisa tidak sinkron. Aturan "gugur setelah tayang": topik, emiten, atau instrumen yang sudah tayang minggu ini tidak dipilih
lagi sampai Senin berikutnya.

Kategori yang pembuatnya belum ada di topik.py dilewati (tercatat di status). Slot yang tidak bisa diisi kategori
berkuota diisi simulasi hitungan sebagai pengisi (ditandai `pengisi: true` di riwayat).

Susunan 12 Des 2026 (pemilik setuju "pasang"): harga wajar 4 (format terkuat: BUVA 14 ribu views), makro dan kebijakan 3
(pidato Presiden masuk sini sebagai kebijakan), aksi korporasi 2 (dividen, buyback, rights issue, IPO, transaksi orang dalam),
instrumen 2, tren 1, tokoh 1, simulasi 1. Kongres AS, insider terpisah, cerita karakter, dan kategori pidato Presiden dikeluarkan.

python3 pipeline/rotasi.py [YYYY-MM-DD]   # cetak status minggu itu
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

MULAI = dt.date(2026, 12, 14)
KUOTA_BARU = {  # satu reel per hari (pemilik 27 Des 2026): hanya kategori yang dibangun dari satu temuan. Berita menjadi bahan topik antrean.
    "harga_wajar": 3,   # Senin, Rabu, Jumat (keputusan pemilik 9 Des 2026)
    "simulasi": 2,      # topik daging tulisan tangan
    "aturan_main": 1,
    "data_publik": 1,
    "tren": 0,
}
KUOTA_LAMA = {  # kategori: kali per minggu
    # 20 Des 2026 22:39 (pemilik: porsi kategori emiten dikurangi sedikit). Data 37 reel: harga wajar median 1.553 views (n=8, tertinggi),
    # aksi 208 (n=1), tokoh 177 (n=1), simulasi/daging 445 (n=19). Jadi yang dipangkas porsi emiten yang lemah: slot bebas harga wajar
    # (4 -> 3, Senin/Rabu/Jumat tetap) dan aksi (2 -> 1); slotnya pindah ke simulasi/daging (dunia gerak) dan aturan_main. Emiten 7 -> 5 dari 17.
    "harga_wajar": 3,   # Senin, Rabu, Jumat slot a (keputusan pemilik 9 Des 2026); permintaan komentar tetap lewat slot ini / bedah kilat
    "makro": 3,         # berita makro global/nasional dan kebijakan pemerintah (termasuk pernyataan Presiden soal ekonomi)
    "aksi": 1,          # aksi korporasi emiten BEI: dividen, buyback, rights issue, stock split, IPO, transaksi orang dalam
    "instrumen": 2,     # rotasi instrumen, satu instrumen sekali per minggu
    "tren": 1,          # tren non-finansial yang berdampak ke perilaku uang
    "tokoh": 1,         # tokoh politik/pengusaha dan dampaknya ke emiten
    "simulasi": 3,      # hitungan/simulasi tanpa tokoh (pengganti cerita karakter, 12 Des 2026); 2 -> 3 riset harian 23 Des 2026
    # selingan kasta (simulasi gabung-naik-tingkat), pemilik 17 Des 2026 17:01: "minimal 1x 2x". Riset harian 23 Des 2026: 2 -> 1
    # (batas bawah arahan pemilik) karena kedua reel kasta (kasta_instrumen 19 Des, kasta_emiten 20 Des) diarsip pemilik 21 Des 2026;
    # slotnya ke simulasi/daging (pajak_dividen 21 rb views = reel terbaik pekan ini).
    "selingan": 1,
    "aturan_main": 2,   # aturan main bursa (gocap Rp1, trading halt, fraksi harga), 20 Des 2026
}
import mode  # noqa: E402
KUOTA = KUOTA_BARU if mode.boom() else KUOTA_LAMA
INSTRUMEN = ["crypto", "emas", "rdpu", "komoditas", "obligasi"]  # obligasi: kupon, yield, harga (tambahan pemilik 11 Des 2026)
BERITA_KATEGORI = {"rupiah_2027": "makro", "wapres_lhkpn": "tokoh", "berita_makro": "makro", "berita_tokoh": "tokoh", "berita_prabowo": "makro",
                   "berita_insider": "aksi", "berita_aksi": "aksi", "berita_kongres": "kongres"}


def kategori_dari(r):
    if r.get("kategori"):
        return r["kategori"]
    t = r.get("topik_dasar") or r.get("topik")
    if t in ("harga_wajar", "tren"):
        return t
    return BERITA_KATEGORI.get(t, "simulasi")


def senin(tgl):
    return tgl - dt.timedelta(days=tgl.weekday())


def minggu_ini(riw, tgl):
    a = senin(tgl); b = a + dt.timedelta(days=7)
    return [r for r in riw if r.get("tanggal") and a <= dt.date.fromisoformat(r["tanggal"]) < b]


def pembuat():
    """Kategori yang sudah punya pembuat topik: {kategori: [nama topik]}."""
    import topik
    ada = {"harga_wajar": ["harga_wajar"], "tren": ["tren"],
           "simulasi": [t for t in topik.TOPIK if t not in ("harga_wajar", "tren", "bedah_kilat") and t not in getattr(topik, "KATEGORI_BARU", {})
                        and not t.startswith("berita_") and t not in BERITA_KATEGORI and t not in getattr(topik, "PEMULA", set())]}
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
    return hari + 1 if mode.boom() else hari * 2 + (2 if slot == "a" else 1)


def skor(kat, st, tgl, slot, riw, b=None):
    """Skor 0-100: urgensi kuota 40, bobot performa 30, variasi format 20, kesegaran 10."""
    s = st[kat]
    urg = min(1.0, s["sisa"] / max(1, slot_tersisa(tgl, slot) / 2))
    perf = (b or {}).get(kat, {}).get("rata", 50.0) / 100
    akhir = kategori_dari(riw[-1]) if riw else None
    var = 0.0 if kat == akhir else 1.0
    segar = 1.0 if kat in ("tren", "makro", "tokoh", "aksi") else 0.5
    return round(40 * urg + 30 * perf + 20 * var + 10 * segar, 1)


def pilih_kategori(tgl, slot, riw, ada_tren=False):
    """(kategori, skor, pengisi). Harga wajar tetap terkunci di Senin/Rabu/Jumat slot a (diatur produksi.pilih)."""
    st = status(riw, tgl)
    import belajar
    b = belajar.bobot().get("kategori", {})
    calon = [k for k, s in st.items() if s["sisa"] > 0 and s["pembuat"] and k != "harga_wajar" and (k != "tren" or ada_tren)]
    # slot harga wajar bebas = kuota - terpakai - slot terkunci (Senin/Rabu/Jumat a) yang belum lewat minggu ini
    a = senin(tgl); kunci = sum(1 for i in (0, 2, 4) if a + dt.timedelta(days=i) > tgl)
    if st["harga_wajar"]["sisa"] - kunci > 0:
        calon.append("harga_wajar")
    if not calon:
        return "simulasi", 0.0, True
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
