"""Sutradara sinema 3D dari data naskah (pemilik 24 Des 2026 10:55: animasi yang disukai = contoh_reel_rata-rata_semu; panggung ikon 2D = downgrade).

Isi 3D bukan set umum: bendanya SELALU angka adegan itu (menara setinggi nilainya, dipotong sebesar potongannya, timbangan, garis nilai).
Ruangnya dipilih dari kata-kata di narasi dan topik. Semua aturan tetap di kode, tanpa Gemini, jadi mutunya sama saat model besar sibuk.
Komponen: remotion/src/data3d.tsx. Pembuka memakai cuplikan sinematik yang cocok bila ada (video_ai), selain itu benda 3D pembuka.
"""
import random
import re
import zlib

SUASANA = {
    "pilar": r"pajak|pemerintah|negara|aturan|undang|\buu\b|\bbi\b|bank indonesia|kebijakan|ojk|anggaran|apbn|subsidi|menteri|presiden|dpr|kongres|setor|tarif",
    "brankas": r"\bbank|simpan|tabung|deposito|\bemas\b|\bkas\b|modal|dividen|dana|cadangan|kredit|bunga|uangmu|uang",
    "bursa": r"saham|bursa|ihsg|investor|trader|transaksi|indeks|emiten|harga wajar|laba per|lembar|kripto|bitcoin|pasar|return|yield|rata-rata",
    "kilang": r"minyak|bbm|solar|pertalite|batu ?bara|tambang|energi|listrik|nikel|tembaga|\bgas\b|pabrik|produksi|komoditas|sawit|\bhba\b|\bicp\b",
    "kota": r"ekonomi|perusahaan|properti|gaji|obligasi|inflasi|pertumbuhan|suku bunga|karyawan|bisnis",
    # dermaga malam (26 Des 2026): uang dan barang lintas negara
    "pelabuhan": r"rupiah melemah|rupiah menguat|\bkurs\b|dolar|valas|\bimpor|ekspor|\basing\b|global|dagang|neraca|kapal|pelabuhan|kontainer|tarif impor|devisa",
    # 26 Des 2026 (pemilik: variasi lebih banyak)
    "arsip": r"undang|peraturan|dokumen|laporan|sejarah|\bdulu\b|catatan|riwayat|\bdata\b|surat|kontrak|\bpasal|syarat",
    "gudang": r"barang|stok|beras|pangan|toko|umkm|grosir|bulog|panen|persediaan|distribusi|minyak goreng|sembako|kemasan",
    "langit": r"target|masa depan|jangka panjang|tahun lagi|impian|rencana|harapan|proyeksi|prediksi|pensiun|\b20(?:2[7-9]|[3-9]\d)\b",
    "ruang": r"\bkamu\b|rumah|belanja|dapur|warung|sehari|keluarga|dompet|teman|misal|bayangkan",
}
URUT_WAKTU = r"tahun|bulan|awal|akhir|naik|turun|setelah|sesudah|sebelum|lalu|kini|sekarang|modal|20\d\d"
TURUN = r"turun|rugi|hilang|jatuh|anjlok|berkurang|minus|tekor|potong|jebak|pajak|susut|lemah|merosot"
NAIK = r"naik|untung|tumbuh|laba|melonjak|rekor|menguat|cuan"
PENUH = {"menara", "iris", "bagi", "pasir", "potong", "garis", "timbangan", "kereta", "undakan", "rebah", "tabung", "gunung", "seratus"}
# Pembuka: kata di naskah menentukan bentuk yang MASUK AKAL, riwayat tayang menentukan mana yang dipakai (26 Des 2026; dulu panah di 5 dari 6 reel).
PEMBUKA = {
    "panah": TURUN + "|" + NAIK,
    "runtuh": r"runtuh|jatuh|anjlok|rugi|hilang|bangkrut|ambruk|krisis|tekor|merosot|amblas|gagal",
    "jam_pasir": r"tahun|bulan|hari|waktu|lama|tenggat|sebelum|mulai|batas|tunggu|jatuh tempo|berakhir|telat",
    "retakan": r"ternyata|padahal|salah|keliru|jebak|mitos|bohong|anggapan|kira|aman|bukan|risiko|malah",
    "gerbang": r"ternyata|rahasia|sebenarnya|baru|resmi|dibuka|aturan|siapa|jarang|tersembunyi|di balik|mulai",
    "domino": r"karena|akibat|gara-gara|dampak|efek|menyeret|merembet|imbas|sebab|ikut|pemicu|beruntun",
    "pusaran": r"\buang|\bdana\b|triliun|miliar|modal|\basing\b|\bkas\b|mengalir|tersedot|masuk|keluar|potongan|biaya",
    "pendulum": r"atau|antara|tebak|pilih|bolak-balik|volatil|kadang|naik turun|beda|sementara|lawan",
    "lensa": r"harga|pantas|wajar|hitung|cek|kenapa|kok bisa|selisih|berapa|jawabannya|angka",
    "gelembung": r"mahal|tinggi|rekor|melonjak|ramai|viral|fomo|spekulasi|gorengan|terbaik|\bnaik\b",
}
LANGKAH = r"hari|minggu ke|bulan ke|tahap|langkah|putaran"  # baris berurutan per langkah: anak tangga (undakan, 25 Des 2026)


def _teks(ks):
    return " ".join(ks).replace("**", "").lower()


def _suasana(i, narasi, judul, lalu, awal_lalu, rng, pakai=()):
    a = _teks(narasi[i]); nilai = {}
    for s, pola in SUASANA.items():
        nilai[s] = 2.0 * len(re.findall(pola, a)) + 1.0 * len(re.findall(pola, judul)) + rng.random() * 0.6
        cocok = nilai[s] >= 1
        if not cocok:
            nilai[s] -= {"kilang": 10, "pilar": 3, "pelabuhan": 6, "arsip": 3, "gudang": 6, "langit": 3}.get(s, 0)  # ruang khusus hanya bila naskahnya menyebut
        if s == lalu:
            nilai[s] -= 50     # adegan berurutan berganti ruang
        nilai[s] -= 1.6 * list(pakai).count(s)  # satu reel sebaiknya melewati beberapa ruang
        if i == 0 and s in awal_lalu:
            nilai[s] -= 3      # pembuka reel berurutan tidak kembar
    return max(nilai, key=nilai.get)


def _bahan(suasana, d, teks):
    r = " ".join(str(x.get("teks", "")) for x in d.get("rows") or []) + " " + str(d.get("big", ""))
    if re.search(r"\bemas\b", teks):
        return "emas"
    if re.search(r"minyak|bbm|solar|pertalite|barel", teks):
        return "drum"
    if re.search(r"Rp[\d.,]+ ?(jt|juta|miliar|triliun|rb)|Rp\d{2,3}\.\d{3}\.\d{3}", r) and suasana != "bursa":
        return "uang"
    return "kaca" if suasana in ("bursa", "kota") else "balok"


def _pembuka(isi, sudah, pakai, rng):
    """Bentuk pembuka yang cocok dengan isi dan paling lama tidak tayang."""
    import segar
    cocok = [b for b, pola in PEMBUKA.items() if re.search(pola, isi) and b not in sudah]
    calon = cocok or [b for b in ("gerbang", "lensa", "pusaran", "pendulum") if b not in sudah]
    if not calon:
        return "panel"
    rng.shuffle(calon)
    return segar.terlama(calon, pakai)


def _potong(rows):
    if len(rows) != 3:
        return False
    a, b, c = (abs(float(r.get("nilai") or 0)) for r in rows)
    return a > 0 and b > 0 and c > 0 and abs(a - b - c) <= 0.03 * a


def rencana(bahan, narasi, seed, riwayat=None):
    """{"adegan": [{"suasana","bentuk","bahan","arah","kamera"}]} untuk spec.data3d. Data adegan bisa ikut dirapikan (hw_*, poin tak diucapkan)."""
    import panggung
    import segar
    for a in bahan["adegan"]:  # "angka" tanpa angka = kata kunci; penghitung akan menampilkan bilangan sisipan
        d = a.get("data") or {}
        if a["tpl"] == "angka" and not re.search(r"\d", str(d.get("teks") or "")):
            a.update(tpl="hook", data={"kicker": d.get("label"), "big": d.get("teks"), "sub": d.get("sub")})
    panggung.ubah_hw(bahan); panggung.saring_layar(bahan, narasi)
    judul = (str(bahan.get("judul") or "") + " " + str(bahan.get("topik") or "")).lower().replace("_", " ")
    rng = random.Random(seed * 17 + zlib.crc32(judul.encode()))
    lama = [r["sinema3d"] for r in (riwayat or []) if isinstance(r.get("sinema3d"), dict)][-3:]
    awal = {x.get("awal") for x in lama[-2:]}; terakhir = set((lama[-1].get("bentuk") if lama else None) or []); pakai = segar.bentuk_terpakai(riwayat)
    jenuh = segar.bentuk_jenuh(riwayat) | segar.bentuk_jenuh(riwayat, hanya_terbit=True)
    out, lalu = [], None; kam = rng.randrange(4)
    sudah = ["jam_pasir"] if any((a.get("data") or {}).get("satuan") == "menit" for a in bahan["adegan"]) else []  # jam pasir data sudah ada
    for i, a in enumerate(bahan["adegan"][:len(narasi)]):
        d = a.get("data") or {}; t = _teks(narasi[i]); s = _suasana(i, narasi, judul, lalu, awal, rng, [q["suasana"] for q in out]); lalu = s
        x = {"suasana": s, "bentuk": "panel", "bahan": _bahan(s, d, t + " " + judul), "kamera": (kam + i) % 4}
        if a["tpl"] == "banding":
            rows = [r for r in d.get("rows") or [] if r.get("teks") is not None]; n = len(rows); calon = []
            label = " ".join(str(r.get("label", "")) for r in rows).lower()
            if _potong(rows):
                calon = ["potong"]
            elif n == 2 and d.get("satuan") == "menit":
                calon = ["pasir"]  # menit kerja per harga, dua jam pasir (31 Des 2026)
            elif n == 2 and d.get("bagi"):
                calon = ["bagi"]  # satu jumlah dibagi ke beberapa orang, pecahan boleh (2 Jan 2027)
            elif n == 2 and d.get("utuh"):
                calon = ["iris"]  # dua potongan dari jumlah yang sama besar (30 Des 2026)
            elif n == 2:
                calon = ["timbangan", "menara", "tabung", "rebah"]
            elif 3 <= n <= 5 and sum(bool(re.search(LANGKAH, str(r.get("label", "")).lower())) for r in rows) >= n - 1:
                calon = ["undakan", "garis", "tabung", "menara"]
            elif 3 <= n <= 4:
                calon = (["garis"] if sum(bool(re.search(URUT_WAKTU, str(r.get("label", "")).lower())) for r in rows) >= n - 1 and "cara" not in label else []) + ["menara", "gunung", "tabung", "rebah"]
            rng.shuffle(calon); calon = [c for c in calon if c not in jenuh] or calon
            baru = [c for c in calon if c not in sudah and c not in terakhir] or [c for c in calon if c not in sudah] or calon
            x["bentuk"] = segar.terlama(baru, pakai) if baru else "panel"  # yang paling lama tidak tayang
        elif a["tpl"] == "daftar":
            x["bentuk"] = "lempeng"
        elif a["tpl"] == "hook":
            isi = t + " " + _teks([str(d.get(k) or "") for k in ("kicker", "big", "sub")]); tu, na = len(re.findall(TURUN, isi)), len(re.findall(NAIK, isi))
            x["arah"] = -1 if tu >= na else 1
            x["bentuk"] = _pembuka(isi, sudah + list(jenuh), pakai, rng)
        arahan = dict(a.get("s3d") or {})
        if arahan.get("bentuk") in jenuh or segar.khusus_dilarang(arahan.get("bentuk"), bahan.get("topik"), riwayat):
            arahan.pop("bentuk")  # jenuh, atau adegan khusus cerita lain: jangan jadi template
        x.update(arahan)  # arahan tulisan tangan dari topik (bentuk khusus cerita itu)
        lalu = x["suasana"]; sudah.append(x["bentuk"]); out.append(x)
    v = {"adegan": out}
    print("[sinema3d]", " | ".join(f"{x['suasana']}/{x['bentuk']}/{x['bahan']}" for x in out), flush=True)
    return v


def ringkas(v):
    return {"awal": v["adegan"][0]["suasana"], "bentuk": sorted({x["bentuk"] for x in v["adegan"]} - {"panel", "lempeng"})}


def _buka(caps, i, n):
    """Sama dengan revealAt di kit.tsx."""
    k = min(len(caps) - 1, (i * len(caps)) // max(1, n)); return caps[k]["at"] + ((i * len(caps) / n - k) * caps[k]["sp"] if n > len(caps) else 0)


def peristiwa(v, bahan, timing):
    """Bunyi yang jatuh tepat saat benda mendarat atau terpotong (waktu sama dengan data3d.tsx)."""
    out = []
    for i, x in enumerate(v["adegan"][:len(timing)]):
        if bahan["adegan"][i].get("nyata"):
            continue  # tertutup foto atau klip nyata
        c = timing[i]["caps"]; n = len(((bahan["adegan"][i].get("data") or {}).get("rows")) or [])
        if x["bentuk"] == "potong":
            t1 = _buka(c, 1, n); out += [(i, 0.35, "dum"), (i, t1 + 0.05, "retak"), (i, t1 + 1.58, "dum")]
        elif x["bentuk"] == "iris":
            out += [(i, _buka(c, q, n) + 0.2, "retak") for q in range(n)] + [(i, _buka(c, q, n) + 1.3, "tuk") for q in range(n)]
        elif x["bentuk"] == "bagi" and n == 2:  # pisau per batas, lalu potongan mendarat (sama dengan data3d.tsx)
            t1 = _buka(c, 1, n); k = float(((bahan["adegan"][i].get("data") or {}).get("bagi")) or 2); m = -int(-k // 1)
            out += [(i, t1 + 0.1 + 0.09 * j, "retak") for j in range(min(m - 1, 4))] + [(i, t1 + 1.0, "tuk"), (i, t1 + 1.0 + 0.07 * (m - 1), "tuk")]
        elif x["bentuk"] == "pasir":  # pasir mulai mengalir lalu habis (sama dengan data3d.tsx)
            out += [(i, _buka(c, q, n) + 0.4, "tuk") for q in range(n)]
        elif x["bentuk"] == "timbangan":
            out += [(i, _buka(c, q, n) + 0.34, "dum") for q in range(n)]
        elif x["bentuk"] in ("menara", "gunung", "rebah", "tabung"):
            out += [(i, _buka(c, q, n) + 0.3, "tuk") for q in range(n)]
        elif x["bentuk"] == "kereta" and len(c) > 2:
            out += [(i, c[1]["at"] + 0.5 + q * 0.26, "tuk") for q in range(5)] + [(i, c[2]["at"] + 1.55, "dum"), (i, c[2]["at"] + 1.7, "retak")]
        elif x["bentuk"] == "undakan":
            out += [(i, _buka(c, q, n) + 0.62, "tuk") for q in range(n)]
        elif x["bentuk"] in ("retakan", "gelembung"):
            t = c[1]["at"] if len(c) > 1 else timing[i]["dur"] * 0.5; out += [(i, t, "retak")] + ([(i, t + 0.6, "tuk")] if x["bentuk"] == "retakan" else [])
        elif x["bentuk"] == "gerbang":
            t = c[1]["at"] if len(c) > 1 else timing[i]["dur"] * 0.5; out += [(i, t - 0.3, "tuk"), (i, t + 0.95, "dum")]
        elif x["bentuk"] in ("domino", "truk"):  # truk memakai waktu kejadian yang sama
            t = c[1]["at"] if len(c) > 1 else timing[i]["dur"] * 0.5; out += [(i, t + q * 0.12 + 0.3, "tuk") for q in range(0, 7, 2)] + [(i, t + 1.2, "dum")]
        elif x["bentuk"] == "dua_arah" and len(c) > 1:
            out += [(i, c[1]["at"] + 0.68, "dum")]
        elif x["bentuk"] == "lingkaran":
            D = timing[i]["dur"]
            out += [(i, c[1]["at"] if len(c) > 1 else D * 0.5, "dum")] if not x.get("arah") else [(i, 1.2 + q * 0.2, "tuk") for q in range(1, 12, 2)] if x["arah"] > 0 else \
                [(i, 0.5 + (q + 0.9) * max(0.42, (D - 1.1) / 11), "tuk") for q in range(0, 11, 2)]
        elif x["bentuk"] == "runtuh":
            t = (c[1]["at"] if len(c) > 1 else timing[i]["dur"] * 0.5) + 0.1; out += [(i, t + 0.55, "dum"), (i, t + 0.75, "tuk")]
    return out
