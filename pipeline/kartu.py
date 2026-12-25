"""Bedah saham dari kartu emiten valu.id + berita terkait (pemilik 13 Des 2026 00:19).

Materi = apa yang tampil di kartu emiten valu.id (harga, wajar model, wajar band, kualitas laba, kas, solvabilitas, dividen,
saham publik, perubahan harga 6 bulan) ditambah berita emiten dari valu.id (tabel notif, diisi workflow berita-pagi), dibacakan
dengan bahasa sederhana: kabar baik atau perlu diwaspadai. Semua angka diambil dari data valu.id (Supabase IHSG, baca publik);
Gemini hanya menulis kalimat dan menandai berita baik/buruk (tanpa angka baru).

bedah_saham(rng, db, kode)          satu emiten
bedah_duo(rng, db, k1, k2, kaitan)  dua emiten yang saling terkait (mis. induk-anak), kaitan dari artikel bersumber
"""
import datetime as dt
import json
import re
import urllib.parse
import urllib.request

from angka import num, pct, rp

SUPA = "https://ombpfrcphvcfkmytgrih.supabase.co"
SUPA_KEY = "sb_publishable_NO1kvExavFNtoIx70hYeEg_ERCnrLxp"  # kunci publik (baca saja), sama dengan web valu.id
MEREK = re.compile(r"\b(stockbit|yahoo|investing\.com|tradingview|google)\b", re.I)


def _get(path, params):
    q = urllib.parse.urlencode(params)
    r = urllib.request.Request(f"{SUPA}/rest/v1/{path}?{q}", headers={"apikey": SUPA_KEY, "Authorization": "Bearer " + SUPA_KEY})
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.load(f)


def berita(kode, hari=45, maks=4):
    """Berita emiten dari valu.id (notif jenis berita), terbaru dulu; kurang dari 2 berita: ditambah Google News RSS."""
    out = _berita_valu(kode, hari, maks)
    if len(out) < 2:
        lihat = {x["isi"].lower()[:50] for x in out}
        out += [x for x in berita_rss(kode, maks) if x["isi"].lower()[:50] not in lihat][:maks - len(out)]
    return out


def _berita_valu(kode, hari=45, maks=4):
    batas = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=hari)).isoformat()
    rows = _get("notif", {"kode": f"eq.{kode}", "jenis": "eq.berita", "dibuat": f"gte.{batas}", "select": "dibuat,isi,url",
                          "order": "dibuat.desc", "limit": 20})
    out, lihat = [], set()
    for r in rows:
        s = re.sub(r"\s+", " ", (r.get("isi") or "")).strip()
        key = s.lower()[:60]
        if not s or key in lihat or MEREK.search(s):
            continue
        lihat.add(key); out.append({"tgl": r["dibuat"][:10], "isi": s, "url": r.get("url")})
        if len(out) >= maks:
            break
    return out


def berita_rss(kode, maks=4, hari=30):
    """Cadangan bila valu.id belum punya berita emiten ini: Google News RSS (sumber yang sama dengan workflow berita-pagi valu.id),
    hanya judul berita (angka di judul boleh dipakai), media disebut di caption."""
    import email.utils
    import xml.etree.ElementTree as ET
    q = urllib.parse.quote(f'saham {kode} when:{hari}d')
    r = urllib.request.Request(f"https://news.google.com/rss/search?q={q}&hl=id&gl=ID&ceid=ID:id", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(r, timeout=30) as f:
            root = ET.fromstring(f.read())
    except Exception as e:  # noqa: BLE001
        print("[kartu] rss gagal", kode, str(e)[:100], flush=True); return []
    out, lihat = [], set()
    for it in root.iter("item"):
        t = (it.findtext("title") or "").strip(); src = (it.findtext("source") or "").strip()
        judul = re.sub(r"\s+-\s+[^-]+$", "", t).strip()
        if kode not in judul.upper() or MEREK.search(judul) or judul.lower()[:50] in lihat:
            continue
        try:
            tgl = email.utils.parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
        except Exception:  # noqa: BLE001
            tgl = ""
        lihat.add(judul.lower()[:50]); out.append({"tgl": tgl, "isi": judul, "url": it.findtext("link"), "media": src})
        if len(out) >= maks:
            break
    return out


def _potong(t, n=38):
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:-")  # tanpa elipsis di layar (13 Des 2026)


def _mirip(a, b):
    """Berita kembar (mis. AADI dan Adaro Andalan = perusahaan yang sama, dividen interim Rp9,2 / Rp9,21 triliun yang sama)."""
    import re as _re

    def angka(t):
        out = set()
        for x in _re.findall(r"\d+(?:[.,]\d+)?", t):
            try:
                out.add(round(float(x.replace(".", "").replace(",", ".")) if "," in x else float(x.replace(".", "")), 1))
            except ValueError:
                pass
        return out
    wa, wb = set(_re.findall(r"[a-z]{4,}", a.lower())), set(_re.findall(r"[a-z]{4,}", b.lower()))
    jac = len(wa & wb) / max(1, len(wa | wb))
    return jac >= 0.45 or (bool(angka(a) & angka(b)) and jac >= 0.2)


def nada_berita(kode, items):
    """Gemini menandai tiap berita: baik / waspada / netral, ringkasan sangat sederhana, dan dampaknya ke perusahaan (tanpa angka baru).
    Pemilik 13 Des 2026: di video jangan langsung label baik/buruk; tampilkan dan ceritakan dampaknya ke perusahaan."""
    if not items:
        return []
    import gemini
    p = (f"Untuk investor pemula, nilai tiap berita tentang saham {kode}: 'baik' (kabar baik untuk perusahaan/pemegang saham), "
         "'waspada' (perlu diwaspadai), atau 'netral'. Tulis 'ringkas' maksimal 6 kata (maks 34 huruf) dengan bahasa sederhana, dan 'dampak' maksimal "
         "6 kata: akibatnya ke perusahaan (pendapatan, biaya, kas, utang, produksi, atau pemegang saham), tanpa kata baik/buruk. "
         "Angka hanya yang tertulis di berita. Jawab JSON: [{\"i\": 0, \"nada\": \"baik\", \"ringkas\": \"...\", \"dampak\": \"...\"}]\n" +
         json.dumps([{"i": i, "berita": x["isi"]} for i, x in enumerate(items)], ensure_ascii=False))
    try:
        _, t = gemini.tanya(p, as_json=True, temperature=0.2)
        res = {int(x["i"]): x for x in json.loads(t)}
    except Exception:  # noqa: BLE001
        res = {}
    out = []
    for i, x in enumerate(items):
        r = res.get(i, {}); nada = r.get("nada") if r.get("nada") in ("baik", "waspada", "netral") else "netral"
        ring = _potong(str(r.get("ringkas") or x["isi"]))
        if set(re.findall(r"\d+", ring)) - set(re.findall(r"\d+", x["isi"])):  # angka baru di ringkasan: pakai teks asli
            ring = _potong(x["isi"])
        dmp = _potong(str(r.get("dampak") or ""), 40)
        if set(re.findall(r"\d+", dmp)) - set(re.findall(r"\d+", x["isi"])):
            dmp = ""
        out.append({**x, "nada": nada, "ringkas": ring, "dampak": dmp})
    return out


BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def _tgl(iso):
    try:
        y, m, d = (int(x) for x in iso.split("-")); return f"{d} {BLN[m - 1]} {y}"
    except ValueError:
        return iso


def _f(d, k):
    try:
        v = d.get(k)
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def kartu(kode, d):
    """Isi kartu emiten valu.id dalam bentuk siap tampil + fakta (string) untuk validasi naskah."""
    p, f, b = _f(d, "p"), _f(d, "f"), _f(d, "b")
    nr, cfo, ni, ff, dps, m6 = (_f(d, k) for k in ("nr", "cfo", "nittm", "ff", "dps", "m6"))
    nrl = d.get("nrl") or ""; svf = d.get("svf") or "na"; bank = d.get("fam") == "A"
    asof = _tgl(str(d.get("asof") or "").split(" ")[0])
    fakta = {f"{kode}_harga": rp(p), f"{kode}_harga_wajar": rp(f), f"{kode}_data_per": asof}
    if b:
        fakta[f"{kode}_rata_rata_pasar_menilai_5_tahun"] = rp(b)
    gap = (1 - p / f) * 100 if p and f else None
    if gap is not None:
        fakta[f"{kode}_selisih_harga_wajar"] = f"{num(abs(gap), 0)}% {'di bawah' if gap > 0 else 'di atas'} harga wajar"
    sehat = []  # (judul, keterangan, nada)
    if nr is not None and not bank:
        ket = {"puncak": "sedang di puncak", "normal": "sekitar biasanya", "stabil": "stabil", "bawah": "di bawah biasanya"}.get(nrl, nrl)
        sehat.append(("Laba", f"{ket}, {num(nr, 2)} kali laba normal", "waspada" if nrl == "puncak" else "baik" if nrl in ("normal", "stabil") else "netral"))
        fakta[f"{kode}_laba_vs_normal"] = f"laba sekarang {num(nr, 2)} kali laba normalnya ({ket})"
    elif nr is not None:
        sehat.append(("Laba", "laba stabil" if nrl == "stabil" else f"laba {nrl}", "baik" if nrl == "stabil" else "netral"))
    if cfo is not None and ni and ni > 0 and not bank:
        r = cfo / ni
        sehat.append(("Uang masuk nyata", f"kas dari usaha {num(r, 1)} kali laba bersih", "baik" if r >= 0.8 else "waspada" if r < 0.5 else "netral"))
        fakta[f"{kode}_kas_vs_laba"] = f"uang tunai dari usaha {num(r, 1)} kali laba bersih"
    if svf in ("ok", "fail", "warn"):
        sehat.append(("Kemampuan bayar utang", {"ok": "kas cukup menutup utang", "fail": "kas kurang untuk utang", "warn": "perlu perhatian"}[svf],
                      {"ok": "baik", "fail": "waspada", "warn": "waspada"}[svf]))
    if dps is not None and p:
        dy = dps / p * 100
        sehat.append(("Dividen", f"{rp(dps)} per saham setahun ({pct(dy, 1)})" if dps > 0 else "belum ada dividen rutin",
                      "baik" if dy >= 3 else "netral"))
        fakta[f"{kode}_dividen"] = f"{rp(dps)} per saham ({pct(dy, 1)})"
    if m6 is not None:
        sehat.append(("Harga 6 bulan", f"{'naik' if m6 >= 0 else 'turun'} {pct(abs(m6), 1)}", "netral"))
    if ff is not None and len(sehat) < 4:
        sehat.append(("Saham di publik", pct(ff, 1), "netral"))
    if m6 is not None:
        fakta[f"{kode}_harga_6_bulan"] = f"{'naik' if m6 >= 0 else 'turun'} {pct(abs(m6), 1)} dalam 6 bulan"
    if ff is not None:
        fakta[f"{kode}_saham_publik"] = pct(ff, 1)
    ringkas = MEREK.sub("data", str(d.get("ag") or ""))[:900]
    return {"p": p, "f": f, "b": b, "gap": gap, "m6": m6, "sehat": sehat, "fakta": fakta, "ringkas": ringkas, "asof": asof,
            "sektor": d.get("sec") or d.get("sek") or "", "bidang": d.get("n") if d.get("n") and "aturan" not in str(d.get("n")) else ""}


def _adegan_kartu(kode, k, duo=False):
    rows = [{"label": "Harga sekarang", "nilai": k["p"], "teks": rp(k["p"]), "warna": "abu"},
            {"label": "Harga wajar", "nilai": k["f"], "teks": rp(k["f"]), "warna": "hijau" if (k["gap"] or 0) > 0 else "emas", "sorot": True}]
    if k["b"]:
        rows.append({"label": "Rata-rata pasar 5 tahun", "nilai": k["b"], "teks": rp(k["b"]), "warna": "biru"})
    pos = "di bawah" if (k["gap"] or 0) > 0 else "di atas"
    a1 = {"tpl": "banding", "data": {"judul": f"{kode}, data {k['asof']}", "rows": rows}, "n": 3 if not duo else 2, "warna": "biru",
          "arah": (f"Kalimat 1: harga {kode} sekarang {rp(k['p'])}, harga wajarnya sekitar {rp(k['f'])}, "
                   f"jadi harga {pos} harga wajar. Sebut 'harga wajar' saja, jangan 'wajar model' atau 'wajar valu.id'. "
                   + (f"Kalimat 2: rata-rata pasar menilai {kode} 5 tahun ke belakang sekitar {rp(k['b'])} (pakai istilah 'rata-rata pasar menilai 5 tahun ke belakang', bukan 'wajar band' atau 'wajar riwayat'). " if k["b"] else
                      "Kalimat 2: riwayat valuasinya belum cukup panjang untuk pembanding 5 tahun. ")
                   + ("" if duo else "Kalimat 3: jelaskan dengan bahasa awam kenapa dua angka itu bisa beda (laba sekarang vs kebiasaan pasar menilainya). ")
                   + "Jangan pakai kata beli, jual, murah, mahal, atau rekomendasi.")}
    items = [{"t": j, "s": ket} for j, ket, _ in k["sehat"][:4]]
    a2 = {"tpl": "daftar", "data": {"judul": f"kondisi {kode}", "items": items, "ikon": "nomor"}, "n": min(4, len(items)) if not duo else 2, "warna": "emas",
          "arah": ("JANGAN membacakan seperti ceklis. Tiap angka disebut lengkap dengan pembandingnya (mis. '0,75 kali laba normalnya', "
                   "'Rp532 per saham setahun'), tidak menggantung.  Ceritakan kesehatan perusahaan sebagai satu alur sebab-akibat yang menyambung "
                   "antar kalimat (mis. laba, lalu apakah laba itu benar jadi uang masuk, lalu apakah cukup untuk bayar utang, lalu sisa untuk "
                   "pemegang saham). Tiap kalimat: apa artinya bagi perusahaan dan pemegang saham, bahasa awam, tanpa label 'baik'/'buruk'. "
                   "Bahan: " + "; ".join(f"{j}: {ket} ({nd})" for j, ket, nd in k["sehat"][:4]))}
    return [a1, a2] if items else [a1]


def _adegan_berita(kode, br):
    # pemilik 13 Des 2026: jangan langsung label baik/buruk; tampilkan dampaknya ke perusahaan dan ceritakan pertimbangannya
    unik = []
    for x in br:  # buang berita kembar (judul berbeda, peristiwa sama)
        if not any(_mirip(x["isi"], y["isi"]) for y in unik):
            unik.append(x)
    br = unik
    items = [{"t": x["ringkas"], "s": ("dampak: " + x["dampak"]) if x.get("dampak") else ""} for x in br[:3]]
    return {"tpl": "daftar", "data": {"judul": f"kabar terbaru {kode}", "items": items, "ikon": "nomor"}, "n": len(items), "warna": "biru",
            "arah": ("Satu kalimat per berita, bercerita: apa yang terjadi lalu apa dampaknya ke perusahaan (pendapatan, biaya, kas, utang, "
                     "produksi, atau pemegang saham) dan apa yang perlu ditimbang penonton. JANGAN memakai label 'kabar baik', 'kabar buruk', "
                     "atau 'perlu diwaspadai'; biarkan penonton menilai dari dampaknya. Bedakan uang perusahaan dan transaksi pemegang saham: "
                     "jual-beli saham antar pemegang saham (mis. investor membeli saham dari pemegang lama) TIDAK mengubah kas perusahaan. "
                     "Jangan menjumlahkan atau menggabungkan angka dari berita yang berbeda. Sebut siapa pelakunya. Bahan: "
                     + " | ".join(f"[{x['nada']}; dampak: {x.get('dampak', '')}] {x['isi']}" for x in br[:3]))}


SUDUT_HOOK = [
    "buka dengan pertanyaan yang dekat dengan dompet penonton",
    "buka dengan satu fakta paling mengejutkan dari data",
    "buka dengan perumpamaan sehari-hari (barang bekas, warung, kontrakan, gaji)",
    "buka dengan kontras antara harga sekarang dan harga wajar",
    "buka dengan cerita singkat orang yang tergiur ikut-ikutan",
    "buka dengan tebakan untuk penonton lalu janji jawabannya di akhir",
]
GAYA_TUTUR = ["santai seperti ngobrol di warung kopi", "seperti kakak yang menjelaskan ke adik", "seperti podcaster yang antusias",
              "tenang dan meyakinkan seperti teman yang paham angka"]


def _variasi(rng):
    """Variasi sudut pembuka dan gaya tutur per video (pemilik 13 Des 2026 20:18: jangan terasa satu template)."""
    return f"Sudut pembuka video ini: {rng.choice(SUDUT_HOOK)}; gaya tutur: {rng.choice(GAYA_TUTUR)}."


def kalimat_lama(n=4):
    """Kalimat naskah bedah saham yang sudah tayang (riwayat), supaya video berikutnya tidak mengulang pola dan kalimat yang sama."""
    try:
        import belajar
        rows = [r for r in belajar.riwayat() if r.get("naskah") and str(r.get("status", "")).startswith("terbit")]
    except Exception:  # noqa: BLE001
        return []
    return [k.replace("**", "") for r in rows[-n:] for k in r["naskah"]][-80:]


def _penjelasan(kode, k, d, c1, c2, pos, gap):
    """Kerangka penjelasan tulisan tangan untuk bedah saham (24 Des 2026): istilah model diganti urutan sebab-akibat."""
    roe = float(c1["roe"]); lebih = roe > 15
    cara1 = (f"Cara 1: modal bersih, yaitu harta perusahaan dikurangi utangnya, kalau dibagi per lembar saham {rp(c1['bvps'])}. Dari tiap Rp100 modal itu "
             f"perusahaan menghasilkan laba {num(roe, 0)}% setahun. Investor saham biasanya baru mau menanam uang kalau untungnya minimal 15% setahun. Karena hasilnya {'di atas' if lebih else 'di bawah'} itu, "
             f"sahamnya pantas dihargai {'lebih tinggi' if lebih else 'lebih rendah'} dari modalnya, sekitar {rp(c1['hasil'])}.")
    if c2.get("per"):
        cara2 = (f"Cara 2: laba setahun per lembar saham {rp(c2['eps'])}. Usaha seperti ini pantas dihargai sekitar {c2['per']} kali laba setahunnya, "
                 f"jadi sekitar {rp(c2['hasil'])}.")
    else:
        cara2 = (f"Cara 2: hitung uang yang bisa dibagikan bank ke pemegang saham dari tahun ke tahun. Sebagian laba wajib ditahan sebagai modal supaya bank boleh terus menambah kredit, jadi yang dihitung hanya sisanya. "
                 f"Dijumlahkan ke nilai hari ini, hasilnya sekitar {rp(c2['hasil'])} per saham.")
    data = "; ".join(f"{j}: {ket}" for j, ket, _ in k["sehat"][:2])
    return {"inti": f"Harga {kode} sekarang {rp(k['p'])}, sedangkan hitungan dari modal dan labanya sekitar {rp(k['f'])}, jadi harganya {num(gap, 0)}% {pos} harga wajar.",
            "dugaan": "Harga saham yang tampil di layar sudah pasti sama dengan nilai perusahaannya.",
            "contoh": cara1 + " " + cara2 + f" Rata-rata keduanya {rp(k['f'])}.",
            "sebab": f"Harga dibentuk oleh perkiraan orang tentang masa depan perusahaan, sedangkan harga wajar dihitung dari modal dan labanya. Yang membuat orang menawar {pos} "
                     f"hitungan bisa dilihat dari datanya (artikan dengan bahasa awam): {data}.",
            "arti": "Harga wajar itu hasil hitungan, bukan ramalan. Selisihnya baru berarti kalau laba dan kasnya bertahan."}


def bedah_saham(rng, db, kode):
    """Bedah saham bertulang punggung harga wajar (pemilik 13 Des 2026 21:54, belajar dari reel BUVA yang lebih ringan dan langsung
    ditangkap): satu pertanyaan "pantasnya berapa?" dijawab bertahap (cara 1, cara 2, garis ukur), lalu maksimal 2 fakta data valu.id
    yang menjelaskan selisihnya, 1 berita paling relevan dengan dampaknya, penutup yang menjawab hook. Target sekitar 60 detik."""
    import topik
    d = db[kode]; k = kartu(kode, d)
    base = topik.harga_wajar(rng, db, kode=kode, gaya_lama=True)  # hw_hook, hw_roe, hw_per/hw_bar, hw_garis, cta
    br = nada_berita(kode, berita(kode))
    unik = []
    for x in br:
        if not any(_mirip(x["isi"], y["isi"]) for y in unik):
            unik.append(x)
    br = unik[:1]  # satu berita paling baru/relevan
    hook, cara1, cara2, garis = base["adegan"][:4]
    bid = f" ({k['bidang'].lower()})" if k["bidang"] else (f" (sektor {k['sektor'].lower()})" if k["sektor"] else "")
    hook["data"]["sub"] = "pantasnya berapa?"
    hook["arah"] = (f"Kalimat 1 (maks 7 kata): harga saham {kode}{bid} sekarang {rp(k['p'])}, dibuat memancing. "
                    "Kalimat 2: tapi pantasnya berapa? Kita hitung pakai 2 cara. JANGAN memakai kata 'kartu'.")
    gap = k["gap"] or 0; pos = "di bawah" if gap > 0 else "di atas"
    # pembanding rata-rata pasar 5 tahun tidak lagi dinarasikan (24 Des 2026): dua dari tiga uji, penonton uji bingung di kalimat itu
    pj = _penjelasan(kode, k, d, cara1["data"], cara2["data"], pos, abs(gap))
    cara1["n"] = cara2["n"] = 3
    cara1["arah"] = "Jelaskan cara 1 sesuai CONTOH di kerangka: modal bersih itu apa, laba dari tiap Rp100 modal, bandingkan dengan 15% yang biasanya diharapkan investor (sebut 'investor', JANGAN 'pemilik minta'), lalu hasilnya."
    cara2["arah"] = "Jelaskan cara 2 sesuai CONTOH di kerangka, satu langkah per kalimat, lalu hasilnya."
    fakta = {**base["fakta"], **k["fakta"], **{f"berita_{i+1}": x["isi"] for i, x in enumerate(br)}}
    pilih = k["sehat"][:2]  # yang tampil = yang dinarasikan
    alasan = "; ".join(f"{j}: {ket}" for j, ket, _ in pilih)
    adegan = [hook, cara1, cara2, garis,
              {"tpl": "daftar", "data": {"judul": "kenapa bisa begitu", "ikon": "nomor", "items": [{"t": j, "s": ket} for j, ket, _ in pilih]}, "n": 2, "warna": "emas",
               "arah": (f"Jelaskan KENAPA harga {pos} harga wajar dari bahan ini, urut sesuai layar, "
                        "satu fakta per kalimat, tiap angka lengkap dengan pembandingnya, bahasa awam, sambung dari adegan sebelumnya. "
                        "Bila faktanya justru mendukung nilai lebih tinggi padahal harga di bawah hitungan, sampaikan sebagai 'padahal ...' "
                        "lalu jelaskan bahwa harga ikut perkiraan orang soal laba ke depan; jangan menyajikannya sebagai penyebab harga turun. "
                        "Tanpa label baik/buruk, tanpa kata 'kartu'. Bahan: " + alasan)}]
    if br:
        x = br[0]
        adegan.append({"tpl": "hook", "data": {"kicker": f"kabar terbaru {kode}", "big": x["ringkas"]}, "n": 2, "warna": "biru",
                       "arah": ("Kalimat 1: apa yang terjadi (siapa pelakunya). Kalimat 2: dampaknya ke perusahaan "
                                f"({x.get('dampak') or 'pendapatan, biaya, kas, utang, atau pemegang saham'}). Tanpa label kabar baik/buruk. "
                                "Jual-beli saham antar pemegang saham tidak mengubah kas perusahaan. Sambungkan ke hitungan tadi: apakah kabar ini menyentuh laba, "
                                "kas, atau dividen yang dipakai menghitung harga wajar. Berita: " + x["isi"])})
    adegan.append({"tpl": "hook", "data": {"kicker": f"jadi, {kode} sekarang", "big": pct(abs(gap), 0) if gap else rp(k["p"]), "sub": f"{pos} harga wajar" if gap else "harga sekarang"},
                   "n": 2, "warna": "hijau",
                   "arah": (f"Kalimat 1: jawab pertanyaan pembuka dengan jelas: harga {kode} sekarang {pos} harga wajarnya. "
                            "Kalimat 2: satu hal yang perlu dipantau ke depan, dari ringkasan analisa. Tanpa saran beli/jual. "
                            "Ringkasan analisa: " + k["ringkas"][:400])})
    adegan.append(base["adegan"][-1])  # ajakan komentar
    media = ", ".join(dict.fromkeys(x["media"] for x in br if x.get("media")))
    return {"topik": "harga_wajar", "kode": kode, "judul": f"Harga wajar {kode}", "fakta": fakta, "penjelasan": pj, "adegan": adegan, "tanpa_tokoh": True,
            **({"sumber": "berita " + media} if media else {}),
            "disclaimer": base["disclaimer"],
            "hashtag": ["#hargawajar", "#saham", f"#{kode.lower()}", "#belajarsaham", "#valuid"], "hindari_kalimat": kalimat_lama()}


def bedah_duo(rng, db, k1, k2, kaitan):
    """kaitan: {"teks": kalimat fakta keterkaitan persis dari artikel, "sumber": "Media, tanggal", "angka": [...]}."""
    ka, kb = kartu(k1, db[k1]), kartu(k2, db[k2])
    b1, b2 = nada_berita(k1, berita(k1, maks=2)), nada_berita(k2, berita(k2, maks=2))
    fakta = {"emiten": f"{k1} dan {k2}", **ka["fakta"], **kb["fakta"], "kaitan": kaitan["teks"],
             **{f"berita_{k1}_{i+1}": x["isi"] for i, x in enumerate(b1)}, **{f"berita_{k2}_{i+1}": x["isi"] for i, x in enumerate(b2)}}
    adegan = [{"tpl": "hook", "data": {"kicker": "satu keluarga bisnis", "big": f"{k1} · {k2}", "sub": "apa hubungannya?"}, "n": 3, "warna": "biru",
               "arah": (f"Kalimat 1 (maks 6 kata): pancing rasa ingin tahu soal {k1} dan {k2}. Kalimat 2 dan 3: jelaskan keterkaitannya dengan "
                        f"bahasa sederhana, hanya dari fakta ini (sebut sumbernya {kaitan['sumber']}): {kaitan['teks']}. "
                        "JANGAN memakai kata 'kartu'. " + _variasi(rng))}]
    adegan += _adegan_kartu(k1, ka, duo=True)
    if b1:
        adegan.append(_adegan_berita(k1, b1))
    adegan += _adegan_kartu(k2, kb, duo=True)
    if b2:
        adegan.append(_adegan_berita(k2, b2))
    adegan.append({"tpl": "hook", "data": {"kicker": "intinya", "big": f"{k1} + {k2}", "sub": "saling memengaruhi"}, "n": 2, "warna": "hijau",
                   "arah": (f"Kalimat 1: karena saling terkait, kabar di satu emiten bisa ikut terasa di emiten lainnya; jelaskan sederhana. "
                            f"Kalimat 2: yang perlu dipantau dari keduanya. Tanpa saran beli/jual. Ringkasan: {ka['ringkas'][:250]} || {kb['ringkas'][:250]}")})
    from topik import _cta
    adegan.append(_cta("Pasangan emiten mana lagi yang mau dibongkar?", "BRPT TPIA"))
    return {"topik": "harga_wajar", "kode": k1, "kode_list": [k1, k2], "judul": f"{k1} dan {k2}: satu keluarga", "fakta": fakta, "adegan": adegan,
            "tanpa_tokoh": True, "sumber": kaitan["sumber"],
            "disclaimer": (f"Data kartu emiten dari valu.id (data {ka['asof']}). Laporan keuangan {k1} dan {k2} dalam dolar AS, "
                           "dikonversi ke rupiah. Harga wajar dari hitungan sederhana valu.id. Bukan rekomendasi beli/jual."),
            "hashtag": ["#hargawajar", "#saham", f"#{k1.lower()}", f"#{k2.lower()}", "#belajarsaham", "#valuid"], "hindari_kalimat": kalimat_lama()}
