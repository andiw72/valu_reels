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
    "pelabuhan": r"rupiah|kurs|dolar|valas|impor|ekspor|asing|global|dagang|neraca|kapal|pelabuhan|kontainer|tarif impor|devisa",
    "ruang": r"\bkamu\b|rumah|belanja|dapur|warung|sehari|keluarga|dompet|teman|misal|bayangkan",
}
URUT_WAKTU = r"tahun|bulan|awal|akhir|naik|turun|setelah|sesudah|sebelum|lalu|kini|sekarang|modal|20\d\d"
TURUN = r"turun|rugi|hilang|jatuh|anjlok|berkurang|minus|tekor|potong|jebak|pajak|susut|lemah|merosot"
NAIK = r"naik|untung|tumbuh|laba|melonjak|rekor|menguat|cuan"
PENUH = {"menara", "potong", "garis", "timbangan", "kereta", "undakan"}
LANGKAH = r"hari|minggu ke|bulan ke|tahap|langkah|putaran"  # baris berurutan per langkah: anak tangga (undakan, 25 Des 2026)


def _teks(ks):
    return " ".join(ks).replace("**", "").lower()


def _suasana(i, narasi, judul, lalu, awal_lalu, rng, pakai=()):
    a = _teks(narasi[i]); nilai = {}
    for s, pola in SUASANA.items():
        nilai[s] = 2.0 * len(re.findall(pola, a)) + 1.0 * len(re.findall(pola, judul)) + rng.random() * 0.6
        cocok = nilai[s] >= 1
        if not cocok:
            nilai[s] -= {"kilang": 10, "pilar": 3, "pelabuhan": 6}.get(s, 0)  # ruang khusus hanya bila naskahnya menyebut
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
    out, sudah, lalu = [], [], None; kam = rng.randrange(4)
    for i, a in enumerate(bahan["adegan"][:len(narasi)]):
        d = a.get("data") or {}; t = _teks(narasi[i]); s = _suasana(i, narasi, judul, lalu, awal, rng, [q["suasana"] for q in out]); lalu = s
        x = {"suasana": s, "bentuk": "panel", "bahan": _bahan(s, d, t + " " + judul), "kamera": (kam + i) % 4}
        if a["tpl"] == "banding":
            rows = [r for r in d.get("rows") or [] if r.get("teks") is not None]; n = len(rows); calon = []
            label = " ".join(str(r.get("label", "")) for r in rows).lower()
            if _potong(rows):
                calon = ["potong"]
            elif n == 2:
                calon = ["timbangan", "menara"]
            elif 3 <= n <= 5 and sum(bool(re.search(LANGKAH, str(r.get("label", "")).lower())) for r in rows) >= n - 1:
                calon = ["undakan", "garis", "menara"]
            elif 3 <= n <= 4:
                calon = (["garis"] if sum(bool(re.search(URUT_WAKTU, str(r.get("label", "")).lower())) for r in rows) >= n - 1 and "cara" not in label else []) + ["menara"]
            baru = [c for c in calon if c not in sudah and c not in terakhir] or [c for c in calon if c not in sudah] or calon
            x["bentuk"] = segar.terlama(baru, pakai) if baru else "panel"  # yang paling lama tidak tayang
        elif a["tpl"] == "daftar":
            x["bentuk"] = "lempeng"
        elif a["tpl"] == "hook":
            isi = t + " " + _teks([str(d.get(k) or "") for k in ("kicker", "big", "sub")]); tu, na = len(re.findall(TURUN, isi)), len(re.findall(NAIK, isi))
            x["arah"] = -1 if tu >= na else 1
            x["bentuk"] = "runtuh" if ("panah" in sudah or ("panah" in terakhir and tu)) and tu >= na else "panah"
            if x["bentuk"] in sudah:
                x["bentuk"] = "panel"  # ruang saja, papan yang bicara
        arahan = dict(a.get("s3d") or {})
        if segar.khusus_dilarang(arahan.get("bentuk"), bahan.get("topik"), riwayat):
            arahan.pop("bentuk")  # adegan khusus cerita lain: jangan jadi template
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
        c = timing[i]["caps"]; n = len(((bahan["adegan"][i].get("data") or {}).get("rows")) or [])
        if x["bentuk"] == "potong":
            t1 = _buka(c, 1, n); out += [(i, 0.35, "dum"), (i, t1 + 0.05, "retak"), (i, t1 + 1.58, "dum")]
        elif x["bentuk"] == "timbangan":
            out += [(i, _buka(c, q, n) + 0.34, "dum") for q in range(n)]
        elif x["bentuk"] == "menara":
            out += [(i, _buka(c, q, n) + 0.3, "tuk") for q in range(n)]
        elif x["bentuk"] == "kereta" and len(c) > 2:
            out += [(i, c[1]["at"] + 0.5 + q * 0.26, "tuk") for q in range(5)] + [(i, c[2]["at"] + 1.55, "dum"), (i, c[2]["at"] + 1.7, "retak")]
        elif x["bentuk"] == "undakan":
            out += [(i, _buka(c, q, n) + 0.62, "tuk") for q in range(n)]
        elif x["bentuk"] == "dua_arah" and len(c) > 1:
            out += [(i, c[1]["at"] + 0.68, "dum")]
        elif x["bentuk"] == "runtuh":
            t = (c[1]["at"] if len(c) > 1 else timing[i]["dur"] * 0.5) + 0.1; out += [(i, t + 0.55, "dum"), (i, t + 0.75, "tuk")]
    return out
