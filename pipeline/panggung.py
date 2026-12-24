"""Sutradara panggung 2D (pemilik 24 Des 2026 01:21): tidak ada latar polos, penyajian data berganti-ganti, tanpa 3D hiasan.

Dari naskah FINAL, untuk tiap kalimat dipilih ikon berwarna 2D (Fluent Emoji Flat, MIT, ~1.500 ikon) dan satu GERAK yang memperagakan kejadian di
kalimat itu; untuk tiap adegan data dipilih BENTUK penyajian. Komponennya di remotion/src/panggung.tsx.
Supaya tidak itu-itu lagi: tema latar tidak mengulang 4 reel terakhir, bentuk data tidak mengulang 2 reel terakhir dan tidak berulang di satu reel,
ikon pembuka 5 reel terakhir dilarang. Setelah rencana jadi, penilai terpisah memeriksa apakah ikon + gerak nyambung dengan kalimatnya.
Gagal memanggil model = rencana cadangan dari kata kunci, reel tetap jadi.
"""
import json
import os
import random
import re
import zlib

import gemini

HERE = os.path.dirname(os.path.abspath(__file__))
IKON = os.path.join(HERE, "..", "remotion", "node_modules", "@iconify-json", "fluent-emoji-flat", "icons.json")
TEMA = ["sinar", "kertas", "pita", "gelombang", "bauhaus", "kontur", "kolase"]  # sama dengan TEMA di panggung.tsx, masing-masing 3 palet
GERAK = {  # nama: (arti untuk sutradara, butuh ikon b)
    "jatuh": ("a jatuh dari atas lalu menghantam lantai: harga anjlok, beban datang, kejutan", False),
    "terbang": ("beberapa a terbang pergi ke atas: uang hilang, keluar, melayang", False),
    "pecah": ("a bergetar lalu pecah dua: rugi, gagal, janji patah, anggapan runtuh", False),
    "tumbuh": ("a membesar dari kecil: naik, bertambah", False),
    "susut": ("a mengecil, bekas ukurannya terlihat: berkurang, turun nilainya", False),
    "goyang": ("a bergetar: peringatan, ragu, alarm", False),
    "putar": ("a berputar: berulang, menghitung, tebak", False),
    "bocor": ("b menetes keluar dari a terus-menerus: biaya kecil, uang bocor", True),
    "hujan": ("banyak a dan b berjatuhan: banyak sekali, kebanjiran", True),
    "kejar": ("a berlari mengejar b yang lebih cepat atau hampir tertangkap: mengejar ketinggalan, membandingkan laju", True),
    "timbang": ("jungkat-jungkit, b LEBIH BERAT daripada a: membandingkan, yang satu lebih besar", True),
    "tukar": ("a berbalik menjadi b: berubah jadi, ternyata, dikira a padahal b", True),
    "tumpuk": ("a bertumpuk satu per satu: terkumpul, berulang, menumpuk", False),
    "dorong": ("a mendorong b sampai jatuh keluar: menggantikan, menyingkirkan, menekan", True),
    "bagi": ("dari a keluar banyak b ke segala arah: dibagi, dibagikan, disebar", True),
    "masuk": ("banyak b tersedot masuk ke a: disetor, dibeli, dipungut, dikumpulkan", True),
    "tutup": ("b jatuh menempel di a: dikunci, disahkan, dilabeli, diberi syarat", True),
    "pungut": ("a lewat palang berkali-kali, tiap lewat satu b terpotong jatuh ke tumpukan: dipotong tiap transaksi, makin sering makin banyak", True),
}
ANGKA = {
    "tegak": "batang tegak; bandingkan besar 2-4 angka", "lingkar": "lingkaran sesuai besarnya; angka yang jauh berbeda, 2-3 baris",
    "tumpukan": "tumpukan keping; jumlah uang", "tabung": "tabung berisi cairan; sisa, porsi, kecukupan",
    "jalur": "garis perjalanan; HANYA bila baris adalah urutan waktu dari satu nilai yang sama (3-4 baris)",
    "struk": "struk belanja tercetak; hitungan, potongan, pajak, biaya", "lomba": "lintasan lomba; membandingkan pelaku atau pilihan"}
DAFTAR = {"tempel": "catatan tempel; alasan yang berdiri sendiri", "tangga": "anak tangga; langkah berurutan", "obrolan": "gelembung obrolan; dua sisi atau perilaku orang",
          "jalan": "peta jalan; sebab lalu akibat"}
SATU = {"mesin": "angka berputar seperti mesin hitung", "label": "label harga bergantung; HANYA untuk harga atau nilai uang", "sorot": "angka besar di balok warna"}
HOOK = {"besar": "teks besar", "miring": "balok warna miring", "kata": "kata demi kata"}
BENTUK = {"banding": ANGKA, "daftar": DAFTAR, "angka": SATU, "hook": HOOK}
CADANGAN = [(r"rugi|hilang|berkurang|tekor|turun|jatuh|anjlok", ("susut", "money-bag", None)), (r"naik|tumbuh|untung|laba", ("tumbuh", "chart-increasing", None)),
            (r"pajak|potong|biaya", ("masuk", "classical-building", "coin")), (r"bank|kredit|bunga", ("bagi", "bank", "coin")),
            (r"kenapa|kok|berapa|tebak|\?", ("putar", "thinking-face", None)), (r"saham|bursa|pasar", ("goyang", "bar-chart", None)), (r"uang|rp|modal", ("tumpuk", "dollar-banknote", None))]


def _ikon():
    d = json.load(open(IKON))["icons"]
    return {k: v["body"] for k, v in d.items() if not re.search(r"-(light|medium|dark)(-|$)|^flag-|keycap|-oclock|-thirty|button$", k) or k == "flag-indonesia"}


def ubah_hw(bahan):
    """Grafik khusus harga wajar (hw_*) diubah ke data umum supaya bentuknya ikut berganti."""
    from angka import rp
    for a in bahan["adegan"]:
        d = a.get("data") or {}; t = a["tpl"]
        if t == "hw_hook":
            a.update(tpl="hook", data={"kicker": f"harga saham {d['kode']}", "big": d["teks"], "sub": d.get("sub")})
        elif t == "hw_roe":
            a.update(tpl="banding", data={"judul": "cara 1: dari modalnya", "rows": [
                {"label": "Modal bersih", "nilai": d["bvps"], "teks": rp(d["bvps"]), "warna": "biru"},
                {"label": f"Laba setahun {d['roe']:.0f}%", "nilai": d["bvps"] * d["roe"] / 100, "teks": rp(round(d["bvps"] * d["roe"] / 100)), "warna": "emas"},
                {"label": "Harga pantas", "nilai": d["hasil"], "teks": rp(d["hasil"]), "warna": "hijau", "sorot": True}]})
        elif t == "hw_per":
            a.update(tpl="banding", data={"judul": "cara 2: dari labanya", "rows": [
                {"label": "Laba per saham", "nilai": d["eps"], "teks": rp(d["eps"]), "warna": "biru"},
                {"label": f"{d['per']} kali laba", "nilai": d["hasil"], "teks": rp(d["hasil"]), "warna": "hijau", "sorot": True}]})
        elif t == "hw_bar":
            a.update(tpl="angka", data={"label": "cara 2: uang yang bisa dibagikan", "nilai": d["hasil"], "teks": rp(d["hasil"]), "sub": "per saham"})
        elif t == "hw_garis":
            a.update(tpl="banding", data={"judul": "harga dan hitungannya", "rows": [
                {"label": "Harga kini", "nilai": d["harga"], "teks": rp(d["harga"]), "warna": "biru"}, {"label": "Cara 1", "nilai": d["cara1"], "teks": rp(d["cara1"]), "warna": "abu"},
                {"label": "Cara 2", "nilai": d["cara2"], "teks": rp(d["cara2"]), "warna": "abu"}, {"label": "Harga wajar", "nilai": d["wajar"], "teks": rp(d["wajar"]), "warna": "hijau", "sorot": True}]})
    return bahan


def saring_layar(bahan, narasi):
    """Poin daftar yang membawa angka tetapi tidak satu pun angkanya diucapkan di adegan itu dibuang (uji 24 Des 2026: BI-Rate tampil saat narasi
    membahas kurs). Minimal satu poin tersisa."""
    from angka import angka_nilai as angka_dalam
    for a, ks in zip(bahan["adegan"], narasi):
        it = (a.get("data") or {}).get("items") if a["tpl"] == "daftar" else None
        if not it or len(it) < 2:
            continue
        ucap = {v for q in narasi for k in q for v in angka_dalam(k)}  # diucapkan di mana pun di video
        ada = [x for x in it if not (q := angka_dalam(f"{x.get('t', '')} {x.get('s') or ''}")) or set(q) & ucap]
        if ada and len(ada) < len(it):
            print("[panggung] poin tidak diucapkan dibuang:", [x["t"] for x in it if x not in ada], flush=True); a["data"] = {**a["data"], "items": ada}
    return bahan


def _lalu(riwayat, n):
    return [r["panggung"] for r in (riwayat or []) if isinstance(r.get("panggung"), dict)][-n:]


def _json(t):
    d = json.loads(t); d = d[0] if isinstance(d, list) and len(d) == 1 else d
    return d.get("adegan") if isinstance(d, dict) else d


def _cadangan(k, i):
    for pola, (g, a, b) in CADANGAN:
        if re.search(pola, k.lower()):
            return {"g": g, "a": a, "b": b}
    return {"g": ["goyang", "putar", "tumbuh"][i % 3], "a": ["light-bulb", "coin", "magnifying-glass-tilted-left"][i % 3], "b": None}


def rencana(bahan, narasi, seed, riwayat=None):
    """{"tema","palet","ikon":{nama: svg},"adegan":[{"aksi","bentuk","ikon"}]} untuk spec.panggung."""
    rng = random.Random(seed * 17 + zlib.crc32(str(bahan.get("judul")).encode())); ubah_hw(bahan); saring_layar(bahan, narasi); ada = _ikon(); lalu4, lalu2 = _lalu(riwayat, 4), _lalu(riwayat, 2)
    tema = rng.choice([x for x in TEMA if x not in {p.get("tema") for p in lalu4}])
    pakai = {b for p in lalu2 for b in p.get("bentuk", [])}; teks = [[k.replace("**", "") for k in a] for a in narasi]
    boleh = []
    for a in bahan["adegan"]:
        L = BENTUK.get(a["tpl"], {}); baru = [x for x in L if x not in pakai] or list(L)
        n = len((a.get("data") or {}).get("rows") or [])
        if a["tpl"] == "banding":
            baru = [x for x in baru if not (x == "jalur" and not 3 <= n <= 4) and not (x == "lingkar" and n > 3)] or ["tegak"]
        if a["tpl"] == "angka" and not str((a.get("data") or {}).get("teks", "")).startswith("Rp"):
            baru = [x for x in baru if x != "label"] or ["sorot"]
        rng.shuffle(baru); boleh.append(baru)
    dilarang = sorted({p.get("ikon0") for p in _lalu(riwayat, 5) if p.get("ikon0")})
    isi = [{"adegan": i, "kalimat": teks[i], "data_di_layar": bahan["adegan"][i].get("data"), "bentuk_boleh": {x: BENTUK[bahan["adegan"][i]["tpl"]][x] for x in boleh[i]}}
           for i in range(min(len(teks), len(bahan["adegan"])))]
    p = f"""Kamu sutradara animasi 2D untuk reel keuangan. Topik: {bahan.get('judul')}
Untuk SETIAP kalimat, pilih ikon dan satu gerak yang MEMPERAGAKAN kejadian di kalimat itu. Ujiannya: penonton yang mematikan suara bisa menebak maksud kalimatnya
dari ikon dan geraknya. Ikon harus benda, pelaku, atau tempat yang disebut kalimat, atau kiasan yang langsung dipahami; bukan hiasan.
GERAK (nama: arti): {json.dumps({k: v[0] + (' [wajib a dan b]' if v[1] else '') for k, v in GERAK.items()}, ensure_ascii=False)}
ADEGAN: {json.dumps(isi, ensure_ascii=False)}
NAMA IKON YANG ADA (pakai persis): {' '.join(ada)}
Aturan: arah gerak harus benar (turun = jatuh/susut/pecah/terbang, naik = tumbuh/tumpuk/masuk). Gerak dan ikon utama tidak diulang di kalimat berurutan, minimal 6 ikon
berbeda dalam satu video, koin/kantong uang paling banyak 3 kali. Ikuti benda di cerita (tambang, bank, trader, kue, toko). Ikon pembuka jangan: {dilarang}.
"bentuk": pilih yang paling cocok dengan isi datanya dari bentuk_boleh, jangan sama antar adegan sejenis. "ikon_data": satu ikon per baris/poin data di layar, sesuai artinya.
JSON: {{"adegan": [{{"aksi": [{{"g": "gerak", "a": "ikon", "b": "ikon atau null"}}], "bentuk": "...", "ikon_data": ["..."]}}]}} (jumlah adegan dan aksi sama dengan jumlah adegan dan kalimat)"""
    def sah(x, k, i):
        if not isinstance(x, dict) or x.get("g") not in GERAK or x.get("a") not in ada:
            return _cadangan(k, i)
        b = x.get("b") if x.get("b") in ada else None
        return {"g": x["g"], "a": x["a"], "b": b} if b or not GERAK[x["g"]][1] else {"g": "goyang", "a": x["a"], "b": None}

    def susun(r):
        out, sudah, n = [], set(), 0
        for i, ks in enumerate(teks[:len(bahan["adegan"])]):
            x = r[i] if i < len(r) and isinstance(r[i], dict) else {}; ak = x.get("aksi") if isinstance(x.get("aksi"), list) else []; L = boleh[i]; aksi = []
            for j, k in enumerate(ks):
                aksi.append(sah(ak[j] if j < len(ak) else None, k, n)); n += 1
            sisa = [b for b in L if b not in sudah] or L
            bt = x.get("bentuk") if x.get("bentuk") in sisa else (sisa[0] if sisa else "")
            sudah.add(bt); out.append({"aksi": aksi, "bentuk": bt, "ikon": [y if y in ada else "light-bulb" for y in x.get("ikon_data") or []][:6]})
            dt = bahan["adegan"][i].get("data") or {}; brs = dt.get("rows") or dt.get("items") or []
            W = {"hijau": "star", "merah": "chart-decreasing", "biru": "money-bag", "emas": "coin", "abu": "abacus"}  # cadangan menurut warna baris
            out[-1]["ikon"] += [W.get(q.get("warna"), "light-bulb") for q in brs[len(out[-1]["ikon"]):]]
        return out
    # Beberapa rencana, ambil yang paling nyambung (24 Des 2026: satu rencana dari model kecil bisa 7,1 atau 4,6 untuk naskah yang sama)
    out, terbaik, catat = None, -1.0, ""
    for _ in range(4):
        try:
            r = _json(gemini.tanya(p + catat, as_json=True, temperature=0.9)[1])
        except (RuntimeError, ValueError, AttributeError) as e:
            print("[panggung] sutradara:", str(e)[:160], flush=True); continue
        if not isinstance(r, list) or len(r) < len(isi):
            continue
        c = susun(r); n1, ganti = _nilai(c, teks, ada, sah)
        if ganti and n1 >= 0:
            c2 = json.loads(json.dumps(c)); [c2[i]["aksi"].__setitem__(j, g) for i, j, g in ganti]
            n2, _g = _nilai(c2, teks, ada, sah)
            if n2 > n1:
                c, n1 = c2, n2
        if n1 > terbaik:
            out, terbaik = c, n1
        if terbaik >= 8:
            break
        catat = "\nRencana sebelumnya dinilai kurang nyambung. Pakai benda yang disebut kalimat, bukan simbol umum."
    out = out or susun([])
    print(f"[panggung] dipakai: nyambung {terbaik:.1f}/10", flush=True)
    nama = {z for a in out for x in a["aksi"] for z in (x["a"], x["b"]) if z} | {z for a in out for z in a["ikon"]}
    v = {"tema": tema, "palet": rng.randrange(3), "ikon": {k: ada[k] for k in sorted(nama)}, "adegan": out}
    print("[panggung]", tema, v["palet"], json.dumps([[a["bentuk"]] + [f"{x['g']}:{x['a']}" + (f">{x['b']}" if x["b"] else "") for x in a["aksi"]] for a in out], ensure_ascii=False), flush=True)
    return v


def _nilai(out, teks, ada, sah):
    """(rata-rata, [(adegan, kalimat, pengganti)]). Penilai terpisah: hanya melihat kalimat dan peragaannya. -1 bila penilai tidak menjawab."""
    L = [(i, j) for i, a in enumerate(out) for j in range(len(a["aksi"]))]
    daftar = [{"no": q, "kalimat": teks[i][j], "terlihat": f"{out[i]['aksi'][j]['a']} {out[i]['aksi'][j]['g']}: {GERAK[out[i]['aksi'][j]['g']][0]}; b = {out[i]['aksi'][j]['b']}"} for q, (i, j) in enumerate(L)]
    p = f"""Nilai apakah animasi yang TERLIHAT nyambung dengan KALIMAT yang diucapkan (0-10). 10 = tanpa suara pun maksudnya tertebak. 7 = bendanya disebut atau
langsung terbayang dari kalimat. 0-4 = hiasan (berlian, roda gigi, pabrik, pohon tanpa alasan), salah arah (kalimat turun tapi gambarnya naik), atau tidak ada
hubungannya. Untuk nilai di bawah 7, usulkan pengganti yang lebih tepat.
{json.dumps(daftar, ensure_ascii=False)}
GERAK: {json.dumps({k: v[0] for k, v in GERAK.items()}, ensure_ascii=False)}
NAMA IKON YANG ADA: {' '.join(ada)}
JSON: {{"adegan": [{{"no": 0, "nilai": 8, "ganti": null}}, {{"no": 1, "nilai": 3, "ganti": {{"g": "...", "a": "...", "b": null}}}}]}}"""
    try:
        r = _json(gemini.tanya(p, as_json=True, temperature=0.2)[1]); ganti, ns = [], []
        for x in r:
            q, nl = int(x["no"]), float(x["nilai"]); ns.append(nl); g = x.get("ganti")
            if nl < 7 and 0 <= q < len(L) and isinstance(g, dict) and g.get("g") in GERAK and g.get("a") in ada:
                i, j = L[q]; ganti.append((i, j, sah(g, teks[i][j], q)))
        n = sum(ns) / max(1, len(ns)); print(f"[panggung] nyambung {n:.1f}/10, usul ganti {len(ganti)} dari {len(L)}", flush=True)
        return n, ganti
    except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as e:
        print("[panggung] penilai:", str(e)[:160], flush=True)
        return -1.0, []


def lengkapi(v):
    """Rencana tulisan tangan: isi svg untuk semua ikon yang disebut."""
    ada = _ikon(); nama = {z for a in v["adegan"] for x in a["aksi"] for z in (x["a"], x.get("b")) if z} | {z for a in v["adegan"] for z in a.get("ikon", [])}
    return {**v, "ikon": {k: ada[k] for k in sorted(nama)}}


def ringkas(v):
    """Yang disimpan di riwayat supaya reel berikutnya berbeda."""
    return {"tema": v["tema"], "palet": v["palet"], "bentuk": sorted({a["bentuk"] for a in v["adegan"] if a["bentuk"] not in ("", *HOOK)}), "ikon0": v["adegan"][0]["aksi"][0]["a"]}


def peristiwa(v, timing):
    """Bunyi benturan yang jatuh tepat saat ikon menghantam, pecah, atau bertumpuk (waktu sama dengan panggung.tsx)."""
    out = []
    for i, a in enumerate(v["adegan"][:len(timing)]):
        for j, x in enumerate(a["aksi"][:len(timing[i]["caps"])]):
            t = 0 if j == 0 else timing[i]["caps"][j]["at"] - 0.08
            for dt, b in {"jatuh": [(0.31, "dum")], "pecah": [(0.55, "retak")], "tutup": [(0.67, "dum")], "timbang": [(0.62, "dum")],
                          "tumpuk": [(0.3 + 0.24 * q, "tuk") for q in range(4)],
                          "pungut": [(0.1 + (q + 0.5) * 0.7 + 0.3, "tuk") for q in range(3)]}.get(x["g"], []):
                out.append((i, t + dt, b))
    return out
