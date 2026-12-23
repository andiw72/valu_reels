"""Standar sinematik untuk SEMUA reel (pemilik 12 Des 2026 20:09: "semua aspek menggunakan standar seperti ini",
acuan draf uji-sinema andai_nabung).

rencana(bahan) mengubah bahan topik apa pun menjadi reel sinematik:
- tiap adegan punya satu gambar realistis (prompt dibuat Gemini teks dari arah adegan, gaya SINEMA_GAYA, tanpa tulisan di gambar);
- adegan pembuka/cerita (hook, cerita, mitos) jadi adegan `sinema`: gambar penuh + label kecil pada benda;
- adegan data (angka, banding, daftar, harga wajar, cta) tetap template datanya, tampil di panel di atas gambar;
- penanda angka di kiri atas (ticker): nilainya HARUS persis salah satu nilai di fakta (dicek kode), kalau tidak dibuang.
Label tidak boleh memuat angka kecuali teksnya persis ada di fakta. Gemini hanya menulis deskripsi gambar dan label.
Topik yang sudah punya rencana sendiri (`bahan["sinema"]`, mis. andai_nabung) dipakai apa adanya.
"""
import json
import re

import gemini

SINEMA_GAYA = ("Cinematic photograph, vertical 9:16, Indonesian setting, warm golden film color grade, soft natural light, shallow depth of field, "
               "35mm film grain, realistic, no text, no letters, no numbers, no logos, no watermark, no real famous people. ")
JADI_SINEMA = {"hook", "cerita", "mitos"}
GERAK = ["masuk", "kanan", "keluar", "kiri"]


def _gerak(pilih, i, plan):
    """Arah kamera dari Gemini (dengan alasan isi adegan, referensi 'arahkan sebelum frame pertama' 20 Des 2026); tidak sama berurutan."""
    g = pilih if pilih in GERAK else GERAK[i % len(GERAK)]
    if plan and plan[-1].get("gerak") == g:
        g = GERAK[(GERAK.index(g) + 1) % len(GERAK)]
    return g
SET3D = ["meja", "kota", "grafik", "celengan", "pasar", "rumah"]  # dunia 3D clay (remotion/src/clay.tsx)


def _nilai_fakta(fakta):
    out = set()
    for v in fakta.values():
        if isinstance(v, (list, tuple)):
            out |= {str(x).strip() for x in v}
        else:
            out.add(str(v).strip())
            out |= {p.strip() for p in re.split(r"[;,]", str(v)) if p.strip()}
    return out


def _bersih_label(lbl, nf):
    t = str(lbl.get("t", "")).strip()[:28]
    if not t or (re.search(r"\d", t) and t not in nf):
        return None
    try:
        return {"t": t, "x": min(0.85, max(0.15, float(lbl.get("x", 0.5)))), "y": min(0.55, max(0.2, float(lbl.get("y", 0.4))))}
    except (TypeError, ValueError):
        return None


def rencana(bahan):
    if bahan.get("sinema"):
        return bahan
    nf = _nilai_fakta(bahan.get("fakta", {}))
    ad = bahan["adegan"]
    daftar = [{"adegan": i + 1, "template": a["tpl"], "arahan": a.get("arah", "")[:400]} for i, a in enumerate(ad)]
    p = f"""Kamu sutradara reel Instagram edukasi keuangan Indonesia bergaya sinematik (gambar realistis, suasana hangat, seperti film).
Topik: {bahan.get('judul')}
Fakta (satu-satunya sumber angka): {json.dumps(bahan.get('fakta', {}), ensure_ascii=False)}
Adegan: {json.dumps(daftar, ensure_ascii=False)}

Untuk SETIAP adegan buat satu deskripsi gambar dalam bahasa Inggris (1-2 kalimat): suasana sehari-hari Indonesia yang paling
membantu penonton MERASAKAN isi adegan itu (orang biasa, tempat, benda: pasar, warung, rumah, kantor, SPBU, sawah, pelabuhan,
dompet, celengan, struk belanja, layar ponsel tanpa tulisan). Tanpa tulisan/angka di gambar, tanpa tokoh terkenal/nyata, tanpa logo merek.
Adegan pembuka harus paling kuat secara visual. Gambar berurutan seperti cerita satu orang atau satu tempat bila cocok.
Untuk tiap adegan tulis juga "cari": 2-4 kata kunci bahasa Inggris untuk mencari foto stok yang mirip (cadangan bila gambar AI gagal),
mis. "coal mine trucks", "traditional market vendor".
Untuk tiap adegan pilih juga "set3d" (dunia 3D clay bila dipakai): salah satu dari meja (uang di meja, koin), celengan (menabung),
grafik (naik-turun, investasi, harga), kota (banyak orang, ekonomi, belanja umum), pasar (harga barang, pedagang), rumah (KPR, keluarga,
tempat tinggal); dan "waktu": pagi, sore, atau malam (sesuai suasana). Adegan berurutan sebaiknya tidak memakai set yang sama.
Untuk tiap adegan tentukan juga "tokoh": 0-2 tokoh clay yang berperan sesuai cerita adegan itu (tokoh fiktif, bukan orang nyata), tiap
tokoh {{"aksi": diam|lambai|tunjuk|senang|sedih|pikir, "baju": biru|merah|hijau|kuning|ungu|oranye|abu, "jilbab": true/false}}.
Tokoh yang sama di adegan berbeda memakai baju yang sama. Adegan pembuka minimal 1 tokoh.
Arahkan kamera tiap adegan ("kamera"), dengan alasan dari isi adegan, bukan acak: masuk (mendekat: angka/kejutan yang perlu fokus),
keluar (menjauh: menunjukkan skala atau dampak luas), kiri/kanan (geser: perbandingan atau lanjut ke hal berikutnya). Dua adegan
berurutan tidak memakai gerak yang sama.
Pilih satu penanda angka premis untuk pojok kiri atas: label pendek dan nilai yang PERSIS salah satu nilai di fakta (atau kosong).

Jawab JSON: {{"ticker": {{"label": "...", "nilai": "...", "sub": "..."}}, "adegan": [{{"gambar": "...", "cari": "...", "set3d": "kota", "waktu": "sore", "kamera": "masuk", "tokoh": [{{"aksi": "lambai", "baju": "biru", "jilbab": false}}]}}]}}"""
    _, teks = gemini.tanya(p, as_json=True, temperature=0.7)
    d = json.loads(teks)
    if isinstance(d, list):  # Gemini kadang menjawab daftar: [objek] atau langsung daftar adegan (gagal produksi 23 Des 2026)
        d = d[0] if len(d) == 1 and isinstance(d[0], dict) and "adegan" in d[0] else {"adegan": d}
    rows = [r for r in d.get("adegan") or [] if isinstance(r, dict)]
    if len(rows) < len(ad):
        rows += [{"gambar": rows[-1]["gambar"] if rows else "A quiet Indonesian street at golden hour"}] * (len(ad) - len(rows))
    tk = d.get("ticker") if isinstance(d.get("ticker"), dict) else {}
    tk = {"label": str(tk.get("label", ""))[:24], "nilai": str(tk.get("nilai", "")).strip(), "sub": str(tk.get("sub", ""))[:28]} \
        if str(tk.get("nilai", "")).strip() in nf and tk.get("label") else None
    if tk and re.search(r"\d", tk["sub"]) and tk["sub"] not in nf:
        tk["sub"] = ""
    plan = []
    for i, (a, r) in enumerate(zip(ad, rows)):
        lbl = []  # label teks pada benda dihapus (pemilik 16 Des 2026 23:13: terlihat seperti watermark)
        tokoh = []
        for tk in (r.get("tokoh") or [])[:2]:
            if isinstance(tk, dict):
                tokoh.append({"aksi": tk.get("aksi") if tk.get("aksi") in ("diam", "lambai", "tunjuk", "senang", "sedih", "pikir") else "diam",
                              "baju": tk.get("baju") if tk.get("baju") in ("biru", "merah", "hijau", "kuning", "ungu", "oranye", "abu") else None,
                              "jilbab": bool(tk.get("jilbab"))})
        if i == 0 and not tokoh:
            tokoh = [{"aksi": "lambai", "baju": "biru", "jilbab": False}]
        set3d = r.get("set3d") if r.get("set3d") in SET3D else SET3D[i % len(SET3D)]
        if plan and plan[-1].get("set3d") == set3d:  # adegan berurutan beda set
            set3d = SET3D[(SET3D.index(set3d) + 1) % len(SET3D)]
        plan.append({"prompt": SINEMA_GAYA + str(r.get("gambar", ""))[:500], "cari": str(r.get("cari", ""))[:60],
                     "gerak": _gerak(r.get("kamera"), i, plan), "set3d": set3d,
                     "waktu": r.get("waktu") if r.get("waktu") in ("pagi", "sore", "malam") else "sore", "tokoh": tokoh})
        if a["tpl"] in JADI_SINEMA:
            a["tpl"] = "sinema"; a["data"] = {"label": lbl}
    bahan["sinema"] = {"ticker": tk, "adegan": plan}
    return bahan
