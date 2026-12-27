#!/usr/bin/env python3
"""Patokan luar (pemilik 27 Des 2026 19:05: nilai naskah jangan dari reel lama akun sendiri, cari dari akun lain).

Bandingkan reel yang MELEDAK dengan reel BIASA dari akun yang SAMA (interaksi dibagi median akun itu), supaya yang dipelajari pembedanya, bukan sekadar
ciri akun besar atau ciri yang juga dimiliki reel sepi. Tiap video ditonton Gemini tanpa diberi tahu mana yang meledak.

python3 pipeline/patokan.py kumpul        daftar reel dari data/peers.txt lewat Business Discovery, ke data/patokan_reel.json
python3 pipeline/patokan.py bedah [n]     tonton paling banyak n reel yang belum dibedah, tambah ke data/patokan.jsonl
python3 pipeline/patokan.py ringkas       pembeda meledak vs biasa, ke data/patokan.json dan data/patokan.md
python3 pipeline/patokan.py arena         uji apakah juri pembuka bisa membedakan reel meledak dari reel biasa

Video akun lain hanya ditonton lalu dibuang. Yang disimpan: ciri, ringkasan gagasan dengan kalimat sendiri, tautan, dan angka publik.
Dipakai penulis naskah lewat belajar.playbook() dan lomba pembuka (adu.py) lewat arena(). Dilarang meniru kalimat, premis, atau tokoh khas mereka."""
import datetime as dt
import json
import os
import random
import statistics as st
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(os.path.dirname(HERE), "data"); sys.path.insert(0, HERE)
F_REEL, F_BEDAH, F, F_MD = (os.path.join(DATA, x) for x in ("patokan_reel.json", "patokan.jsonl", "patokan.json", "patokan.md"))
HARI, MIN_REEL = 180, 8       # reel 180 hari terakhir; akun dengan < 8 reel tidak punya median yang berarti
MELEDAK, BIASA = 4.0, (0.4, 1.5)
CIRI = {  # ciri biner; dijawab dari isi video, bukan dugaan
    "situasi": "pembuka menyebut situasi yang pernah dialami penonton sendiri",
    "berlawanan": "pembuka atau isi membalik dugaan umum (dikira A, ternyata B)",
    "kabar_buruk": "pembuka langsung menyebut kerugian, bahaya, atau kabar buruk",
    "mengajari": "pembuka menjanjikan tips, cara, atau daftar",
    "pertanyaan": "pembuka berupa pertanyaan",
    "angka_awal": "ada angka spesifik dalam 3 detik pertama",
    "nama_dikenal": "ada merek, tokoh, atau tempat yang dikenal semua orang di pembuka",
    "satu_temuan": "ada satu temuan jelas yang jarang orang tahu, bukan kumpulan tips",
    "sebab": "dijelaskan kenapa bisa begitu, bukan hanya apa",
    "cerita": "ada cerita dengan pelaku dan urutan kejadian",
    "belokan": "ada belokan yang mengubah arah di tengah atau akhir",
    "barang_harian": "memakai barang atau kegiatan sehari-hari sebagai contoh utama",
    "bisa_dipakai": "penonton bisa langsung memakai isinya untuk dirinya",
    "identitas": "penonton ingin mengirimnya karena menggambarkan dirinya, keluarganya, atau temannya",
    "emosi_kuat": "memancing kaget, geli, marah, atau haru yang jelas",
    "peragaan": "gambar memperagakan isi ucapan, bukan orang bicara ke kamera saja",
}
BUANG = ("giveaway", "komen \"", "komen '", "ketik \"", "link di bio", "loker", "lowongan", "comment \"", "webinar", "kelas online")


def _tulis(f, d):
    json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)


def _batas(e):
    return "request limit reached" in str(e)


def _daftar(maks_umur=14):
    """Daftar tersimpan bila masih segar: 56 akun menghabiskan jatah panggilan Instagram per jam, yang juga dipakai untuk posting dan balasan komentar."""
    try:
        d = json.load(open(F_REEL))
    except (OSError, ValueError):
        return None
    return d["reel"] if d.get("reel") and (dt.date.today() - dt.date.fromisoformat(d["waktu"])).days <= maks_umur else None


def _isi_url(P):
    """Alamat video berlaku singkat, jadi diambil ulang hanya untuk akun yang akan dibedah."""
    import ig
    me = ig.IG_USER_ID if ig.jenis() == "fb" else ig.akun()["user_id"]; url = {}
    for u in dict.fromkeys(r["akun"] for r in P):
        try:
            d = ig._req("GET", me, {"fields": f"business_discovery.username({u}){{media.limit(100){{permalink,media_url}}}}"})["business_discovery"]
        except Exception as e:  # noqa: BLE001
            print("[url] lewat", u, str(e)[:120], flush=True)
            if _batas(e):
                break
            continue
        url.update({m["permalink"].rstrip("/").split("/")[-1]: m.get("media_url") for m in (d.get("media") or {}).get("data", [])})
    return [{**r, "url": url[r["id"]]} for r in P if url.get(r["id"])]


def kumpul():
    import ig
    me = ig.IG_USER_ID if ig.jenis() == "fb" else ig.akun()["user_id"]
    batas = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=HARI)).isoformat(); out = []; akun = {}
    for u in [x.strip().lstrip("@") for x in open(os.path.join(DATA, "peers.txt")) if x.strip() and not x.startswith("#")]:
        d = None
        for bidang in ("caption,like_count,comments_count,view_count,timestamp,media_product_type,permalink,media_url", "caption,like_count,comments_count,timestamp,media_product_type,permalink,media_url"):
            try:
                d = ig._req("GET", me, {"fields": f"business_discovery.username({u}){{followers_count,media.limit(100){{{bidang}}}}}"})["business_discovery"]; break
            except Exception as e:  # noqa: BLE001
                g = str(e)[:240]
        if d is None:
            print("lewat", u, g, flush=True)
            if _batas(g):
                break
            continue
        R = [m for m in (d.get("media") or {}).get("data", []) if m.get("media_product_type") == "REELS" and str(m.get("timestamp")) >= batas]
        # reel < 4 hari belum selesai menyebar
        R = [m for m in R if str(m["timestamp"]) <= (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=4)).isoformat()]
        n = lambda m: m.get("view_count") or ((m.get("like_count") or 0) + 3 * (m.get("comments_count") or 0))
        if len(R) < MIN_REEL or sum(n(m) > 0 for m in R) < MIN_REEL:
            print("lewat", u, len(R), "reel", flush=True); continue
        pakai_view = all(m.get("view_count") for m in R); n = (lambda m: m["view_count"]) if pakai_view else (lambda m: (m.get("like_count") or 0) + 3 * (m.get("comments_count") or 0))
        med = st.median(n(m) for m in R); akun[u] = {"pengikut": d.get("followers_count"), "reel": len(R), "median": med, "ukuran": "views" if pakai_view else "interaksi"}
        for m in R:
            cap = (m.get("caption") or "").strip()
            out.append({"id": m["permalink"].rstrip("/").split("/")[-1], "akun": u, "link": m["permalink"], "tgl": m["timestamp"][:10], "kali": round(n(m) / max(1, med), 2), "nilai": n(m),
                        "judul": cap.split("\n")[0][:140], "buang": any(b in cap.lower() for b in BUANG), "url": m.get("media_url")})
    print(f"{len(akun)} akun, {len(out)} reel, meledak {sum(r['kali'] >= MELEDAK and not r['buang'] for r in out)}", flush=True)
    lama = json.load(open(F_REEL)) if os.path.exists(F_REEL) else {"akun": {}, "reel": []}  # akun yang tidak sempat terbaca memakai catatan lama
    sisa = [r for r in lama["reel"] if r["akun"] not in akun]; akun = {**{k: v for k, v in lama["akun"].items() if k not in akun}, **akun}
    _tulis(F_REEL, {"waktu": dt.date.today().isoformat(), "akun": akun, "reel": [{k: v for k, v in r.items() if k != "url"} for r in out] + sisa})
    return out + sisa


CIRI_JUDUL = {
    "kalimat pertama caption berupa pertanyaan": r"\?", "menyebut keluarga, pasangan, atau anak": r"\b(suami|istri|nikah|pasangan|pasutri|anak|ortu|orang ?tua|keluarga|rumah tangga|doi)\b",
    "menyebut utang, cicilan, atau gaji": r"\b(utang|hutang|cicil\w*|gaji|kpr|pinjol|debt|salary)\b", "membuka dengan kata pembalik (ternyata, padahal, bukan, tapi)": r"\b(ternyata|padahal|bukan|tapi|malah|justru|but|actually)\b",
    "ada angka": r"\d", "menyapa penonton (kamu, kalian)": r"\b(kamu|kalian|lo|lu|you|your)\b", "menjanjikan tips atau cara": r"\b(tips|cara|langkah|how to|panduan|strategi|rahasia)\b",
    "menyebut saham atau investasi": r"\b(saham|investasi|ihsg|emiten|stock|invest\w*|crypto|bitcoin|emas|gold)\b", "menyebut bahaya atau kerugian": r"\b(rugi|bahaya|hati-hati|jangan|salah|anjlok|korban|gagal|crash)\b"}


def judul():
    """Ciri kalimat pertama caption yang membedakan reel meledak dan biasa, dihitung di dalam akun yang sama (Mantel-Haenszel). Hitungan, tanpa AI."""
    import re
    try:
        R = [r for r in json.load(open(F_REEL))["reel"] if not r["buang"] and len(r["judul"]) > 8]
    except (OSError, ValueError, KeyError):
        return []
    out = []
    for nama, pola in CIRI_JUDUL.items():
        A = {}
        for r in R:
            m, b = r["kali"] >= MELEDAK, BIASA[0] <= r["kali"] <= BIASA[1]
            if m or b:
                f = bool(re.search(pola, r["judul"], re.I)); A.setdefault(r["akun"], [0, 0, 0, 0])[(0 if f else 1) if m else (2 if f else 3)] += 1
        num = den = O = E = V = 0.0
        for a, b, c, d in A.values():
            t, n1, m1 = a + b + c + d, a + b, a + c
            if t < 2 or n1 in (0, t):
                continue
            num += a * d / t; den += b * c / t; O += a; E += n1 * m1 / t; V += n1 * (t - n1) * m1 * (t - m1) / (t * t * (t - 1))
        if den and V:
            out.append({"ciri": nama, "kali": round(num / den, 2), "z": round((O - E) / V ** .5, 1)})
    return sorted(out, key=lambda x: -x["z"])


def _bedah_jsonl():
    return [json.loads(x) for x in open(F_BEDAH)] if os.path.exists(F_BEDAH) else []


def pasangan(R, sudah, n, rng):
    """Reel meledak dan reel biasa seimbang, paling banyak 3 pasang per akun supaya satu akun tidak menguasai hasil."""
    ak = {}
    for r in R:
        if not r["buang"] and r["id"] not in sudah:
            ak.setdefault(r["akun"], {"m": [], "b": []})
            j = "m" if r["kali"] >= MELEDAK and r["nilai"] >= 300 else "b" if BIASA[0] <= r["kali"] <= BIASA[1] else None
            if j:
                ak[r["akun"]][j].append(r)
    P = []
    for a in ak.values():
        a["m"].sort(key=lambda r: -r["kali"]); rng.shuffle(a["b"])
        P.append([p for p in zip(a["m"][:3], a["b"][:3])])
    out = []
    while any(P) and len(out) < n:  # bergilir antar akun
        rng.shuffle(P)
        for p in P:
            if p and len(out) < n:
                out += list(p.pop(0))
    return out


PROMPT = """Tonton video ini sampai habis dengan suaranya. Catat apa adanya. Kamu tidak tahu seberapa ramai video ini; jangan menebak.
Untuk tiap ciri, true hanya bila jelas terlihat atau terdengar:
{ciri}
JSON: {{"ciri": {{{kunci}}}, "topik": "maks 6 kata, bahasa Indonesia", "pembuka": "gagasan kalimat pembuka dengan katamu sendiri, maks 14 kata, bahasa Indonesia, bukan kutipan",
"temuan": "hal baru yang penonton tahu setelah menonton, satu kalimat, kosong bila tidak ada", "susunan": "urutan isi dalam 4-6 kata kunci dipisah koma", "dikirim_ke": "siapa yang akan dikirimi dan kenapa, maks 14 kata",
"penahan": "pertanyaan di kepala penonton yang membuatnya bertahan sampai akhir, maks 14 kata, kosong bila tidak ada", "temuan_detik": detik saat temuan utama terungkap (0 bila tidak ada),
"kalimat_per_10dtk": perkiraan jumlah kalimat ucapan per 10 detik}}"""


def _angka(x):
    try:
        return round(float(x), 1)
    except (TypeError, ValueError):
        return 0.0


def _tonton(url):
    import gemini
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, "a.mp4"), os.path.join(t, "b.mp4")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as f:
            open(a, "wb").write(f.read())
        dtk = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a], capture_output=True, text=True, check=True).stdout)
        if dtk > 180:
            raise ValueError(f"terlalu panjang {dtk:.0f} dtk")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-vf", "scale=360:-2,fps=8", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "350k", "-c:a", "aac", "-b:a", "48k", b], check=True)
        p = PROMPT.format(ciri="\n".join(f"- {k}: {v}" for k, v in CIRI.items()), kunci=", ".join(f'"{k}": true/false' for k in CIRI))
        m, x = gemini.tanya(p, as_json=True, temperature=0.1, models=[m for m in gemini.MODELS if "lite" not in m] + [m for m in gemini.MODELS if "lite" in m][:1], media=[("video/mp4", open(b, "rb").read())])
        d = json.loads(x); d = d[0] if isinstance(d, list) else d
        return {"ciri": {k: d["ciri"].get(k) is True for k in CIRI}, "detik": round(dtk), "model": m, **{k: str(d.get(k) or "")[:200] for k in ("topik", "pembuka", "temuan", "susunan", "dikirim_ke", "penahan")}, "temuan_detik": _angka(d.get("temuan_detik")), "kalimat_per_10dtk": _angka(d.get("kalimat_per_10dtk"))}


def bedah(n=30, R=None):
    R = R or _daftar() or kumpul(); L = _bedah_jsonl(); gagal = 0
    for r in _isi_url(pasangan(R, {x["id"] for x in L}, n, random.Random(dt.date.today().toordinal()))):
        try:
            h = _tonton(r["url"])
        except Exception as e:  # noqa: BLE001
            print("[bedah] gagal", r["akun"], r["id"], str(e)[:140].replace(r["url"], "url"), flush=True); gagal += 1
            if gagal >= 8:
                break
            continue
        x = {**{k: r[k] for k in ("id", "akun", "link", "tgl", "kali", "nilai")}, "meledak": r["kali"] >= MELEDAK, **h}
        open(F_BEDAH, "a").write(json.dumps(x, ensure_ascii=False) + "\n")
        print("[bedah]", r["akun"], r["kali"], h["detik"], "dtk |", h["pembuka"][:90], flush=True)


def ringkas():
    L = _bedah_jsonl(); M = [x for x in L if x["meledak"]]; B = [x for x in L if not x["meledak"]]
    if min(len(M), len(B)) < 10:
        print("belum cukup", len(M), len(B)); return
    H = []
    for k in CIRI:
        a, b = sum(x["ciri"][k] for x in M), sum(x["ciri"][k] for x in B); pa, pb = a / len(M), b / len(B)
        p = (a + b) / (len(M) + len(B)); se = (p * (1 - p) * (1 / len(M) + 1 / len(B))) ** .5
        H.append({"ciri": k, "arti": CIRI[k], "meledak": round(pa * 100), "biasa": round(pb * 100), "z": round((pa - pb) / se, 1) if se else 0.0})
    H.sort(key=lambda h: -h["z"])
    d = {"waktu": dt.date.today().isoformat(), "n": [len(M), len(B)], "akun": len({x["akun"] for x in L}), "pembeda": H, "detik": [round(st.median(x["detik"] for x in M)), round(st.median(x["detik"] for x in B))],
         "contoh": [{k: x[k] for k in ("akun", "kali", "topik", "pembuka", "temuan", "susunan", "dikirim_ke", "link")} for x in sorted(M, key=lambda x: -x["kali"])[:12]]}
    _tulis(F, d)
    T = ["# Patokan luar: reel meledak vs reel biasa dari akun yang sama (pipeline/patokan.py)", "",
         f"{len(M)} reel meledak (>= {MELEDAK:g}x median akunnya) dan {len(B)} reel biasa, {d['akun']} akun, dibedah tanpa diberi tahu mana yang meledak. Durasi median {d['detik'][0]} dan {d['detik'][1]} detik.",
         "z di atas 2 atau di bawah -2 = kemungkinan besar bukan kebetulan; di antaranya = belum bisa dibedakan.", "", "| Ciri | Meledak | Biasa | z |", "|---|---|---|---|",
         *[f"| {h['arti']} | {h['meledak']}% | {h['biasa']}% | {h['z']:+g} |" for h in H], "", "## Reel paling meledak (gagasan, bukan kutipan)", "",
         *[f"- {x['kali']:g}x @{x['akun']}, {x['topik']}: {x['pembuka']} Temuan: {x['temuan'] or '-'} Dikirim ke: {x['dikirim_ke']} ({x['link']})" for x in d["contoh"]]]
    open(F_MD, "w").write("\n".join(T) + "\n"); print("\n".join(T[:24]))


# Studi luar bersampel besar, dibaca 27 Des 2026 (alamat di docs/log.md). Berlaku lintas niche; patokan.json untuk niche keuangan.
STUDI = ["Pembuka yang menyebut situasi yang dikenali penonton mengalahkan pembuka yang menjanjikan pelajaran (231.626 reel: sekitar 25% lebih banyak views; pada kreator yang sama menang di 74% kreator).",
         "Pola pembuka terkuat di studi itu: kabar buruk di depan, harapan dibanding kenyataan, 'kamu tipe orang yang...'. Terlemah: salam, seri hari ke-N, pamer gelar.",
         "Instagram menyebut lama ditonton, dikirim per jangkauan, dan suka per jangkauan sebagai sinyal utama: tiap naskah harus punya alasan untuk dikirim ke orang tertentu."]


def teks(maks=1900):
    """Catatan untuk penulis naskah. Hanya pembeda yang kuat; ciri yang tidak membedakan tidak disebut."""
    try:
        d = json.load(open(F))
    except (OSError, ValueError):
        d = None
    L = ["PATOKAN DARI AKUN LAIN (ambil prinsipnya; jangan meniru kalimat, premis, atau tokohnya):"] + [f"- {x}" for x in STUDI]
    L += [f"- Di akun yang sama, reel yang {h['ciri']} {h['kali']:g}x " + ("lebih mungkin" if h["z"] > 0 else "kemungkinannya untuk") + " meledak dibanding yang tidak." for h in judul() if abs(h["z"]) >= 2]
    if d:
        kuat = [h for h in d["pembeda"] if h["z"] >= 1.6][:5]; lemah = [h for h in d["pembeda"] if h["z"] <= -1.6][-3:]
        L += [f"- Lebih sering di reel keuangan yang meledak: {h['arti']} ({h['meledak']}% vs {h['biasa']}% di reel biasa)." for h in kuat]
        L += [f"- Lebih sering di reel yang biasa saja: {h['arti']} ({h['biasa']}% vs {h['meledak']}%)." for h in lemah]
        L += ["Contoh gagasan yang meledak: " + "; ".join(f"{x['pembuka']} ({x['kali']:g}x)" for x in random.sample(d["contoh"], min(4, len(d["contoh"]))))]
    return "\n".join(L)[:maks]


def auc():
    try:
        return json.load(open(F)).get("auc_juri")
    except (OSError, ValueError):
        return None


def _gagasan(x):
    return x["pembuka"].rstrip(".") + (". Isinya: " + x["temuan"] if x.get("temuan") else "")


def arena(kita_, rng=None, putaran=2):
    """Adu gagasan kita {pembuka, temuan} secara buta dengan gagasan reel meledak dan reel biasa akun lain. (peringkat 0-1 di antara semuanya, nilai) atau None.
    1 = mengalahkan semuanya. Pembuka akun lain diparafrasa, jadi yang diadu gagasannya, bukan gaya bahasanya; kalimat kita ikut diparafrasa lebih dulu."""
    import gemini
    rng = rng or random.Random(); L = _bedah_jsonl(); M = [_gagasan(x) for x in L if x["meledak"] and x["pembuka"]]; B = [_gagasan(x) for x in L if not x["meledak"] and x["pembuka"]]
    if min(len(M), len(B)) < 10:
        return None
    menang = []; kita = []
    for _ in range(putaran):
        X = [(_gagasan(kita_), "kita")] + [(x, "m") for x in rng.sample(M, 5)] + [(x, "b") for x in rng.sample(B, 5)]; rng.shuffle(X)
        n = _nilai([x for x, _ in X], gemini); k = next(n[i] for i, (_, j) in enumerate(X) if j == "kita")
        lain = [n[i] for i, (_, j) in enumerate(X) if j != "kita"]; menang.append(sum((k > v) + .5 * (k == v) for v in lain) / len(lain)); kita.append(k)
    return round(st.mean(menang), 2), round(st.mean(kita), 1)


def _nilai(K, gemini):
    q = f"""Kamu sedang menggulir Instagram, bosan, jempolmu cepat. Tiap baris adalah gagasan satu video: pembukanya, lalu isinya. Untuk tiap baris: nilai 0-10 seberapa besar kamu
berhenti, menonton sampai habis, lalu mengirimnya ke seseorang. Kebanyakan video biasa saja: 4-5. Pakai seluruh rentang nilai.
{chr(10).join(f'{i + 1}. {x.replace("**", "")}' for i, x in enumerate(K))}
JSON: {{"nilai": [angka per baris, berurutan, tepat {len(K)} angka]}}"""
    d = json.loads(gemini.tanya(q, as_json=True, temperature=0.3)[1]); d = d[0] if isinstance(d, list) else d; n = [float(x) for x in d["nilai"]]
    if len(n) != len(K):
        raise ValueError("jumlah nilai tidak cocok")
    return n


def uji_arena():
    """AUC juri: peluang reel meledak dinilai lebih tinggi daripada reel biasa. 0,5 = tidak lebih baik dari melempar koin."""
    import gemini
    L = [x for x in _bedah_jsonl() if x["pembuka"]]; rng = random.Random(7); rng.shuffle(L); nl = []
    for i in range(0, len(L), 12):
        K = L[i:i + 12]
        try:
            nl += list(zip(_nilai([_gagasan(x) for x in K], gemini), [x["meledak"] for x in K]))
        except (RuntimeError, ValueError, KeyError, TypeError) as e:
            print("[arena] lewat", str(e)[:100])
    M = [n for n, m in nl if m]; B = [n for n, m in nl if not m]
    auc = sum((a > b) + .5 * (a == b) for a in M for b in B) / max(1, len(M) * len(B)); print(f"[arena] AUC {auc:.2f} (n {len(M)} dan {len(B)})", flush=True)
    if os.path.exists(F):
        d = json.load(open(F)); d["auc_juri"] = round(auc, 2); _tulis(F, d)


if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    if a[0] == "kumpul":
        kumpul()
    elif a[0] == "bedah":
        bedah(int(a[1]) if len(a) > 1 else 30); ringkas()
    elif a[0] == "ringkas":
        ringkas()
    elif a[0] == "arena":
        uji_arena()
    else:
        sys.exit(__doc__)
