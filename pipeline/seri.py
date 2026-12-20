"""Seri bersambung (pemilik 20 Des 2026 02:17: format baru, jelajah di luar template).

Dasar: reel berseri ("part 1/part 2") memberi alasan menonton reel berikutnya dan mengikuti akun; riset format 2026
(Buffer, Head of Content) menyebut seri sebagai pendorong follow karena penonton menunggu lanjutan. Mekanisme di sini:
- SERI: rantai topik yang saling menyambung (bagian 1 -> bagian 2 -> ...). Hanya topik yang faktanya sudah bersumber.
- tandai(): bagian 1 ditutup dengan teaser lanjutan (tanpa angka baru); bagian 2 dibuka dengan rujukan ke bagian 1.
- berikutnya(): bila bagian n terbit 1-3 hari lalu dan bagian n+1 belum, produksi memilih bagian n+1 di slot non harga wajar.
- belajar: views bagian 2 dibanding bagian 1 dicatat aturan.belajar lewat kolom riwayat "seri" (keputusan memperluas seri dari data).
"""
import datetime as dt

SERI = {
    "aturan_bursa": ["gocap_hilang", "fraksi_harga", "trading_halt"],
    "kasta": ["kasta_instrumen", "kasta_emiten"],
}
JUDUL = {  # tanpa angka: judul bagian lain masuk naskah, angkanya tidak ada di FAKTA bagian ini
   "gocap_hilang": "harga saham termurah", "fraksi_harga": "langkah harga saham", "trading_halt": "kapan bursa dikunci",
         "kasta_instrumen": "kasta tempat uang", "kasta_emiten": "kasta saham di bursa"}


def posisi(nama):
    for s, rantai in SERI.items():
        if nama in rantai:
            return s, rantai.index(nama), rantai
    return None


def tandai(nama, b):
    p = posisi(nama)
    if not p:
        return b
    s, i, rantai = p
    b["seri"] = {"nama": s, "bagian": i + 1, "total": len(rantai)}
    # nomor bagian masuk FAKTA supaya lolos cek angka naskah (angka hanya dari fakta)
    b.setdefault("fakta", {})["seri_bagian_ini"] = f"bagian {i + 1}"
    if i + 1 < len(rantai):
        b["fakta"]["seri_bagian_berikutnya"] = f"bagian {i + 2}"
    if i > 0:
        b["adegan"][0]["arah"] = (f"Buka dengan menyebut ini bagian {i + 1}, lanjutan dari soal {JUDUL[rantai[i - 1]]}, "
                                  "dalam setengah kalimat, lalu langsung ke hook. ") + b["adegan"][0]["arah"]
    if i + 1 < len(rantai):
        b["adegan"][-1]["arah"] += (f" Setelah ajakan komentar, tambahkan setengah kalimat: bagian {i + 2} membahas "
                                    f"{JUDUL[rantai[i + 1]]}, tanpa angka baru.")
    return b


def berikutnya(riw, tgl):
    """Topik bagian berikutnya yang jatuh tempo (bagian sebelumnya terbit 1-3 hari lalu), atau None."""
    terbit = {}
    for r in riw:
        if str(r.get("status", "")).startswith("terbit") and r.get("topik_dasar"):
            terbit[r["topik_dasar"]] = max(terbit.get(r["topik_dasar"], ""), str(r.get("tanggal", "")))
    for rantai in SERI.values():
        for i in range(len(rantai) - 1):
            a, b = rantai[i], rantai[i + 1]
            if a in terbit and terbit.get(b, "") < terbit[a]:
                try:
                    selisih = (tgl - dt.date.fromisoformat(terbit[a][:10])).days
                except ValueError:
                    continue
                if 1 <= selisih <= 3:
                    return b
    return None
