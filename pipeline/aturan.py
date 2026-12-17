"""Aturan per segmen reel (kategori -> subjenis) yang belajar sendiri dari data (pemilik 17 Des 2026 18:50).

Arahan pemilik: autopilot harus ramai hari ke hari; aturan lebih bersegmen per kategori dan per jenis yang lebih bercabang; Claude boleh
langsung mengubah aturan dari hasil riset/data tanpa persetujuan. File ini memegang:
1. SEGMEN: tiap topik -> (kategori, subjenis).
2. ATURAN: bawaan per subjenis (panjang naskah, letak jawaban, pola pembuka, ajakan komentar, penutup), disusun dari riset 17 Des 2026:
   - data akun (PostHog, 9-16 Des): non-harga-wajar 29-45 dtk 1.200-1.470 views / ditonton 37-42%, 50-78 dtk 93-435 views / 10-28%;
     harga wajar ~60 dtk stabil 1.400-2.400 (BUVA 14 rb);
   - Head of Content (423 reel terlaris 2026): median keuangan pribadi 39 dtk, sains 56 dtk; reel lebih panjang dapat like/share per view lebih tinggi;
   - CreatorHouse 2026: penonton reel 30 dtk jatuh di detik ~18, jadi jawaban/kejutan harus sebelum detik 15; ambang 50% ditonton antara 25-30 dtk;
   - Viterno 2026 (116 video viral): bentuk menang = satu ketukan < 30 dtk atau cerita/penjelasan ahli > 60 dtk; "pertanyaan dengan jawaban
     bertahap" (tiap jawaban alasan menunggu berikutnya) paling tinggi;
   - referensi pemilik: ajakan komentar SATU kata kunci (frayabaru 9,5 rb komentar), papan angka besar per babak + "part 2" (ceritaunikmu 57 rb like),
     simulasi merge dengan pertanyaan "berapa yang kamu lihat?" (578 rb like).
3. BELAJAR: `python3 pipeline/aturan.py belajar` (dijalankan workflow diagnosa) membaca data/snapshot.jsonl + riwayat, menghitung per subjenis
   views median dan rasio tonton, lalu menggeser panjang naskah (+/- 1 kalimat, dalam batas) ke arah durasi reel yang lebih ramai.
   Hasil di data/aturan_belajar.json (menimpa bawaan) dan data/aturan.md (laporan). Tidak pernah mengubah fakta/angka.
"""
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, "data")
BELAJAR = os.path.join(DATA, "aturan_belajar.json")

DAGING_MAT = {"volatility_drag", "rata_rata_semu", "urutan_return", "biaya_kecil"}
DAGING_REG = {"pajak_dividen", "pinjol_setahun", "deposito_riil", "jebakan_dividen"}
UTANG = {"cicilan_flat", "kpr_tenor", "kartu_kredit"}


def segmen(nama):
    """(kategori, subjenis) untuk nama topik."""
    if nama in ("harga_wajar",):
        return "harga_wajar", "bedah_tunggal"
    if nama == "bedah_kilat":
        return "harga_wajar", "bedah_kilat"
    if nama.startswith("kasta_"):
        return "selingan", "kasta"
    if nama.startswith("inst_"):
        x = nama[5:]
        return "instrumen", {"crypto": "instrumen_volatil", "komoditas": "instrumen_volatil", "emas": "instrumen_lindung",
                             "rdpu": "instrumen_pendapatan", "obligasi": "instrumen_pendapatan"}.get(x, "instrumen_lain")
    if nama in ("berita_makro", "rupiah_2027", "simpanan_timpang", "rapikan_2027", "berita_prabowo"):
        return "makro", "makro_dampak"
    if nama in ("berita_aksi", "berita_insider"):
        return "aksi", "aksi_korporasi"
    if nama in ("berita_tokoh", "wapres_lhkpn"):
        return "tokoh", "tokoh_publik"
    if nama == "tren":
        return "tren", "tren_harian"
    if nama in DAGING_MAT:
        return "simulasi", "daging_matematika"
    if nama in DAGING_REG:
        return "simulasi", "daging_aturan"
    if nama == "desember_ihsg":
        return "simulasi", "daging_data_pasar"
    if nama == "trading_ai":
        return "simulasi", "kenyataan_pahit"
    if nama in UTANG:
        return "simulasi", "simulasi_utang"
    return "simulasi", "pemula"


# kalimat: maksimal kalimat naskah (~3,7 dtk per kalimat). None = bentuk tetap (bedah saham memakai topik.perpanjang).
ATURAN = {
    "bedah_tunggal": {"kalimat": None, "jawab": 12,
                      "arah": "Pertanyaan 'pantasnya berapa?' di kalimat pertama, garis harga wajar terlihat sebelum detik 12."},
    "bedah_kilat": {"kalimat": None, "jawab": 8, "arah": "Tiga emiten, satu angka per emiten, ritme cepat; emiten pertama terjawab sebelum detik 8."},
    "kasta": {"kalimat": 12, "jawab": 5,
              "arah": ("Format pertanyaan dengan jawaban bertahap: tiap kasta jadi alasan menunggu kasta berikutnya. Kalimat pertama menyebut "
                       "jumlah kasta dan menantang penonton menebak puncaknya. Ajakan komentar satu kata/angka (nomor kasta).")},
    "instrumen_volatil": {"kalimat": 11, "jawab": 8,
                          "arah": ("Buka dengan pergerakan harga paling ekstrem dari FAKTA sebagai kejutan, jelaskan SATU penggerak di baliknya. "
                                   "Ajakan komentar: tebak arah (naik/turun) satu kata.")},
    "instrumen_lindung": {"kalimat": 11, "jawab": 10,
                          "arah": "Buka dengan anggapan umum yang ternyata keliru soal instrumen ini, lalu penggerak harganya. Ajakan komentar satu kata."},
    "instrumen_pendapatan": {"kalimat": 11, "jawab": 10,
                             "arah": "Buka dengan dari mana hasilnya sebenarnya datang (yang jarang disadari), lalu satu angka hasil. Ajakan komentar satu kata."},
    "instrumen_lain": {"kalimat": 11, "jawab": 10, "arah": "Satu kejutan, satu mekanisme, satu angka."},
    "makro_dampak": {"kalimat": 11, "jawab": 10,
                     "arah": ("Berita diterjemahkan ke dompet penonton di kalimat 1-2 (harga, cicilan, gaji). Jangan membacakan berita; "
                              "dampak dulu, sebab kemudian. Ajakan komentar: setuju/tidak satu kata.")},
    "aksi_korporasi": {"kalimat": 11, "jawab": 10,
                       "arah": "Aksi korporasi diterjemahkan ke 'apa artinya untuk pemegang saham kecil' sebelum detik 10. Netral, tanpa ajakan beli/jual."},
    "tokoh_publik": {"kalimat": 10, "jawab": 8, "arah": "Satu angka paling mengejutkan dari FAKTA di kalimat pertama, lalu konteksnya. Netral."},
    "tren_harian": {"kalimat": 9, "jawab": 6, "arah": "Satu ketukan: tren hari ini, satu fakta uang di baliknya, selesai. Pendek."},
    "daging_matematika": {"kalimat": 12, "jawab": 12,
                          "arah": ("Teka-teki angka di kalimat pertama (hasil yang terasa salah), jawaban mekanismenya sebelum detik 15, "
                                   "lalu satu implikasi yang layak disimpan. Ajakan komentar: tebak angkanya.")},
    "daging_aturan": {"kalimat": 12, "jawab": 12,
                      "arah": ("Buka dengan aturan yang jarang diketahui dan dampaknya ke uang penonton, sebut nama aturannya sekali. "
                               "Ajakan komentar: 'baru tahu' atau pengalaman satu kata.")},
    "daging_data_pasar": {"kalimat": 12, "jawab": 10, "arah": "Pola data historis sebagai pertanyaan, jawaban per tahun bertahap seperti hitung mundur."},
    "kenyataan_pahit": {"kalimat": 13, "jawab": 10,
                        "arah": ("Bongkar janji yang beredar dengan data, nada lugas tanpa menghakimi penonton. Tiap kalimat satu fakta keras. "
                                 "Ajakan komentar: pernah ditawari, satu kata.")},
    "simulasi_utang": {"kalimat": 11, "jawab": 10, "arah": "Angka total bayar yang mengejutkan di kalimat pertama, lalu dari mana selisihnya."},
    "pemula": {"kalimat": 10, "jawab": 8, "arah": "Pendek, satu kejutan, tanpa nasihat normatif."},
}
BATAS = (8, 16)


def _belajar():
    try:
        return json.load(open(BELAJAR))
    except (OSError, ValueError):
        return {}


def aturan(nama):
    k, s = segmen(nama)
    a = dict(ATURAN.get(s, ATURAN["pemula"])); b = _belajar().get(s, {})
    if a.get("kalimat") and b.get("kalimat"):
        a["kalimat"] = b["kalimat"]
    if b.get("catatan"):
        a["catatan"] = b["catatan"]
    a["kategori"], a["subjenis"] = k, s
    return a


def kalimat_maks(nama):
    return aturan(nama).get("kalimat")


def blok(nama):
    """Teks untuk prompt naskah."""
    a = aturan(nama)
    t = (f"ATURAN SEGMEN ({a['kategori']} / {a['subjenis']}): {a['arah']} Jawaban atau kejutan utama harus terucap sebelum detik "
         f"{a['jawab']} (sekitar {max(1, round(a['jawab'] / 3.7))} kalimat pertama).")
    if a.get("catatan"):
        t += " Dari data segmen ini: " + a["catatan"]
    return t


# ------------------------------------------------------------------ belajar dari data
def _baris():
    """Satu baris per reel terbit: snapshot terakhir umur >= 24 jam (atau terakhir yang ada) + topik dari riwayat."""
    snap = {}
    try:
        for x in open(os.path.join(DATA, "snapshot.jsonl")):
            if not x.strip():
                continue
            r = json.loads(x)
            if r.get("views") is None:
                continue
            p = snap.get(r["id"])
            if p is None or (p.get("umur", 0) < 24 and r.get("umur", 0) >= p.get("umur", 0)) or (r.get("umur", 0) >= 24 and r.get("umur", 0) <= 72):
                snap[r["id"]] = r
    except OSError:
        pass
    topik = {}
    for x in open(os.path.join(DATA, "riwayat.jsonl")):
        if x.strip():
            r = json.loads(x)
            if r.get("media_id"):
                topik[r["id"]] = r.get("topik_dasar") or r.get("topik")
    out = []
    for rid, r in snap.items():
        t = topik.get(rid) or r.get("topik")
        if not t or not r.get("durasi"):
            continue
        out.append({"id": rid, "topik": t, "subjenis": segmen(t)[1], "durasi": r["durasi"], "views": r.get("views") or 0,
                    "tonton": (r.get("avg_watch_ms") or 0) / 1000 / r["durasi"], "skip": r.get("skip_rate"), "umur": r.get("umur", 0)})
    return out


def belajar():
    rows = [r for r in _baris() if r["umur"] >= 12]
    lama = _belajar(); baru = {}; L = ["# Aturan segmen: belajar dari data", ""]
    if rows:
        med_all = statistics.median(r["views"] for r in rows)
        L.append(f"Reel dinilai: {len(rows)}, median views akun {med_all:.0f}.")
        L.append("")
    for s in sorted({r["subjenis"] for r in rows}):
        g = sorted([r for r in rows if r["subjenis"] == s], key=lambda r: -r["views"])
        a = ATURAN.get(s, ATURAN["pemula"]); k0 = (lama.get(s, {}).get("kalimat") or a.get("kalimat"))
        ent = {"n": len(g), "views_median": statistics.median(r["views"] for r in g),
               "tonton_median": round(statistics.median(r["tonton"] for r in g), 3), "durasi_median": round(statistics.median(r["durasi"] for r in g), 1)}
        catatan = []
        if k0 and len(g) >= 4:
            atas, bawah = g[:len(g) // 2], g[len(g) // 2:]
            da, db = statistics.mean(r["durasi"] for r in atas), statistics.mean(r["durasi"] for r in bawah)
            k = k0
            if da < db - 5:
                k = max(BATAS[0], k0 - 1); catatan.append(f"reel ramai lebih pendek ({da:.0f} vs {db:.0f} dtk)")
            elif da > db + 5:
                k = min(BATAS[1], k0 + 1); catatan.append(f"reel ramai lebih panjang ({da:.0f} vs {db:.0f} dtk)")
            if ent["tonton_median"] < 0.3 and k == k0:
                k = max(BATAS[0], k0 - 1); catatan.append(f"rata-rata ditonton cuma {ent['tonton_median']:.0%}")
            ent["kalimat"] = k
            best = g[0]
            catatan.append(f"terbaik {best['topik']} {best['views']} views pada {best['durasi']:.0f} dtk")
        elif k0:
            ent["kalimat"] = k0
        if catatan:
            ent["catatan"] = "; ".join(catatan) + "."
        baru[s] = ent
        L.append(f"- {s}: n {ent['n']}, views median {ent['views_median']:.0f}, ditonton {ent['tonton_median']:.0%}, durasi {ent['durasi_median']} dtk"
                 + (f", maks kalimat {k0} -> {ent['kalimat']}" if ent.get("kalimat") else "") + (f" ({ent['catatan']})" if catatan else ""))
    for s, v in lama.items():  # segmen tanpa data baru tetap dipakai
        baru.setdefault(s, v)
    json.dump(baru, open(BELAJAR, "w"), ensure_ascii=False, indent=1)
    open(os.path.join(DATA, "aturan.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:] == ["belajar"]:
        belajar()
    else:
        for n in sys.argv[1:]:
            print(n, json.dumps(aturan(n), ensure_ascii=False))
