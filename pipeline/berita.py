"""Kategori berita rotasi mingguan (arahan pemilik 11 Des 2026): makro (2x), tokoh politik/pengusaha dan dampaknya ke emiten (1x),
pidato Presiden (1x), transaksi insider IDX (1x), transaksi saham anggota Kongres AS (1x).
Insider dan Kongres memakai berita media (data resmi IDX di balik proteksi bot; data Kongres resmi berupa PDF/formulir) sampai ada sumber data
terstruktur. Tidak ada berita yang cocok: slot jatuh ke cerita pengisi.

Alur: RSS media nasional (CNBC Indonesia, CNN Indonesia, Republika, Antara) 48 jam terakhir -> Gemini memilih satu berita yang cocok
dengan kategori dan MENGUTIP angka serta kalimat dari teks artikel -> kode memeriksa tiap angka dan kutipan benar-benar tertulis persis
di artikel (kalau tidak: dibuang; kurang dari 2 angka terverifikasi: berita berikutnya) -> bahan reel dengan fakta = kutipan terverifikasi.
Jadi angka tetap dari sumber, bukan karangan AI. Sumber (media + tanggal) ditulis di caption.

Netral: tidak menilai, memuji, atau mengkritik tokoh/kebijakan; tidak ada ajakan beli/jual. Pidato: hanya kutipan teks pendek dari
berita + poin kunci, tanpa potongan video atau suara.

python3 pipeline/berita.py [makro|tokoh|prabowo]   # cetak bahan (butuh GEMINI_API_KEY dan jaringan)
"""
import datetime as dt
import email.utils
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET

from angka import angka_dalam

UA = {"User-Agent": "Mozilla/5.0 (valu-reels; edukasi)"}
FEED = [("CNBC Indonesia", "https://www.cnbcindonesia.com/market/rss"), ("CNBC Indonesia", "https://www.cnbcindonesia.com/news/rss"),
        ("CNN Indonesia", "https://www.cnnindonesia.com/ekonomi/rss"), ("Republika", "https://www.republika.co.id/rss/ekonomi"),
        ("Antara", "https://www.antaranews.com/rss/ekonomi.xml")]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
HASHTAG = ["#ekonomi", "#beritaekonomi", "#literasikeuangan", "#valuid"]

KATEGORI = {
    "makro": ("berita makroekonomi Indonesia atau global yang berdampak ke dompet atau pasar: suku bunga, inflasi, rupiah, harga BBM/pangan, "
              "pertumbuhan ekonomi, neraca dagang, kebijakan The Fed, harga komoditas, APBN, pajak, dan kebijakan pemerintah termasuk "
              "pernyataan resmi Presiden soal ekonomi (dibahas sebagai kebijakan dan dampaknya, bukan tokohnya). Bukan berita perusahaan "
              "tunggal, bukan acara seremonial, bukan iklan/promo."),
    "tokoh": ("berita tentang pernyataan atau langkah tokoh politik atau pengusaha besar (menteri, pejabat, konglomerat, pemilik grup usaha) "
              "yang menyebut dampak ke perusahaan tercatat atau sektor tertentu. BUKAN Presiden (ada kategori sendiri). "
              "Bukan gosip, bukan kasus hukum, bukan kampanye."),
    "aksi": ("berita aksi korporasi emiten Bursa Efek Indonesia: pembagian dividen (nilai per saham dan jadwal), buyback, rights issue/HMETD, "
             "stock split, IPO baru, merger/akuisisi, atau transaksi orang dalam (direksi, komisaris, pengendali menambah/mengurangi saham) "
             "berdasarkan keterbukaan informasi, dengan angka yang jelas (nilai, jumlah saham, harga, tanggal)."),
}


def _get(url, timeout=30):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as f:
        return f.read()


def feed(jam=72):
    """[{judul, link, waktu, media}] terbaru dulu, tanpa duplikat judul."""
    batas = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=jam); out = {}
    for media, u in FEED:
        try:
            root = ET.fromstring(_get(u))
        except Exception as e:  # noqa: BLE001
            print("[berita] feed gagal:", u, type(e).__name__); continue
        for it in root.iter("item"):
            j = html.unescape((it.findtext("title") or "").strip()); l = (it.findtext("link") or "").strip()
            try:
                w = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
            except Exception:  # noqa: BLE001
                continue
            if j and l and w >= batas and j not in out:
                out[j] = {"judul": j, "link": l, "waktu": w, "media": media}
    return sorted(out.values(), key=lambda x: x["waktu"], reverse=True)


def artikel(link):
    h = _get(link).decode("utf-8", "ignore")
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    ps = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p))).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", h, re.S)]
    return " ".join(p for p in ps if len(p) > 40)[:9000]


def _norm(t):
    return re.sub(r"\s+", " ", t.replace(" ", " ")).strip().lower()


def ada_di(teks, potongan):
    return bool(potongan) and _norm(potongan) in _norm(teks)


def _tanggal(w):
    w = w.astimezone(dt.timezone(dt.timedelta(hours=7)))
    return f"{w.day} {BULAN[w.month - 1]} {w.year}"


def pilih_berita(kat, hindari=(), maks_coba=3):
    import gemini
    import os
    if os.environ.get("BERITA_LINK"):  # artikel dipaksa (uji atau permintaan pemilik)
        l = os.environ["BERITA_LINK"]
        x = next((i for i in feed(jam=24 * 7) if i["link"] == l), None)
        if not x:
            h = _get(l).decode("utf-8", "ignore"); m = re.search(r"<title>(.*?)</title>", h, re.S)
            media = next((md for md, u in FEED if u.split("/")[2] == l.split("/")[2]), l.split("/")[2])
            x = {"judul": html.unescape(m.group(1)).strip() if m else l, "link": l, "waktu": dt.datetime.now(dt.timezone.utc), "media": media}
        return ekstrak(kat, x)
    item = [x for x in feed() if x["link"] not in hindari][:60]
    if not item:
        raise RuntimeError("feed berita kosong")
    daftar = "\n".join(f"{i}. [{x['media']}] {x['judul']}" for i, x in enumerate(item))
    p = f"""Pilih sampai 3 judul berita yang paling cocok untuk kategori ini, urut dari yang terbaik:
{KATEGORI[kat]}
Utamakan yang paling ramai dibicarakan, paling dekat dengan keuangan sehari-hari penonton Indonesia, dan punya angka jelas.
Jawab JSON: {{"pilih": [nomor, ...]}} (boleh kosong bila tidak ada yang cocok).

{daftar}"""
    _, t = gemini.tanya(p, as_json=True, temperature=0.2)
    urut = [i for i in json.loads(t).get("pilih", []) if isinstance(i, int) and 0 <= i < len(item)]
    for i in urut[:maks_coba]:
        x = item[i]
        try:
            b = ekstrak(kat, x)
            if b:
                return b
        except Exception as e:  # noqa: BLE001
            print("[berita] lewati:", x["judul"][:60], str(e)[:120])
    raise RuntimeError(f"tidak ada berita {kat} dengan angka terverifikasi")


def ekstrak(kat, x):
    import gemini
    teks = artikel(x["link"])
    if len(teks) < 400:
        raise RuntimeError("teks artikel terlalu pendek")
    p = f"""Dari ARTIKEL berita di bawah, ambil bahan reel edukasi keuangan kategori "{kat}". SEMUA angka dan kutipan harus disalin PERSIS
karakter demi karakter dari ARTIKEL (format angka apa adanya, misalnya "Rp5.500 triliun", "6,25%", "4,9 persen"). Jangan menghitung,
membulatkan, atau mengarang angka. Netral: jangan menilai, memuji, atau mengkritik siapa pun atau kebijakan apa pun.

Jawab JSON:
{{"topik": "label topik 2-5 kata, tanpa angka",
 "angka": [{{"label": "arti angka ini, 2-6 kata", "nilai": "angka persis dari artikel, pendek (maks 22 karakter)",
            "kalimat": "kalimat artikel tempat angka itu muncul, disalin persis"}}],   // 2 sampai 4 angka terpenting, yang utama dulu
 "kutipan": "potongan kutipan langsung tokoh dari artikel, maks 10 kata dan 60 karakter, disalin persis; kosong bila tidak ada",
 "penutur": "nama dan jabatan singkat penutur kutipan, maks 40 karakter (misalnya 'Sri Mulyani, Menkeu'), kosong bila tidak ada",
 "rantai": ["apa yang terjadi (maks 34 karakter, tanpa angka)", "dampaknya ke dompet/pasar/emiten (maks 34 karakter, tanpa angka)",
            "yang perlu diperhatikan (maks 34 karakter, tanpa angka)"],
 "tanya": "pertanyaan ajakan komentar netral, pakai kata kamu, maks 45 karakter, tanpa angka",
 "cocok": true/false  // false bila artikel ternyata tidak sesuai kategori
}}

JUDUL: {x['judul']}
ARTIKEL:
{teks}"""
    _, t = gemini.tanya(p, as_json=True, temperature=0.1)
    h = json.loads(t)
    if not h.get("cocok", True):
        raise RuntimeError("tidak sesuai kategori")
    ang = [a for a in h.get("angka", []) if a.get("nilai") and len(a["nilai"]) <= 24 and angka_dalam(a["nilai"])
           and ada_di(teks, a["nilai"]) and ada_di(teks, a.get("kalimat", "")) and _norm(a["nilai"]) in _norm(a["kalimat"])]
    if len(ang) < 2:
        raise RuntimeError(f"angka terverifikasi kurang ({len(ang)})")
    kut = h.get("kutipan") or ""
    if kut and (not ada_di(teks, kut) or len(kut.split()) > 10 or len(kut) > 62):
        kut = ""
    if kat in ("prabowo", "tokoh") and not kut:  # tokoh dan pidato wajib ada ucapan tokohnya yang terverifikasi
        raise RuntimeError("tanpa kutipan tokoh terverifikasi")
    rantai = [r for r in h.get("rantai", []) if r and len(r) <= 40 and not angka_dalam(r)][:3]
    if len(rantai) < 3:
        raise RuntimeError("rantai dampak tidak lengkap")
    return bahan(kat, x, h, ang, kut, rantai)


def _data_valu(kat, x, h, fakta):
    import kartu
    if kat == "makro":
        d = kartu._get("dok", {"koleksi": "eq.meta", "id": "eq.makro", "select": "data"})
        tiles = [t for t in ((d[0]["data"] or {}).get("tiles") or []) if t.get("k") and t.get("v") and "COE" not in t["k"]][:4] if d else []
        if not tiles:
            return []
        for t in tiles:
            fakta[f"valuid_{t['k']}"] = f"{t['v']} ({t.get('s', '')})"
        return [{"tpl": "daftar", "data": {"judul": "angka resmi terbaru", "items": [{"t": t["k"], "s": t["v"]} for t in tiles]}, "n": 2, "warna": "biru",
                 "arah": ("Dua kalimat: pilih 1-2 angka resmi di daftar yang paling terkait dengan berita ini dan jelaskan kaitannya dengan bahasa "
                          "sederhana. Angka persis dari daftar: " + "; ".join(f"{t['k']} {t['v']} ({t.get('s', '')})" for t in tiles))}]
    if kat in ("aksi", "tokoh"):
        import topik
        db = topik.emiten_db(); teks = " ".join([x.get("judul", ""), h.get("topik", "") or ""])
        kode = next((k for k in re.findall(r"\b[A-Z]{4}\b", teks) if k in db and float(db[k].get("p") or 0) > 0 and float(db[k].get("f") or 0) > 0), None)
        if not kode:
            return []
        kt = kartu.kartu(kode, db[kode]); fakta.update(kt["fakta"])
        return kartu._adegan_kartu(kode, kt, duo=True)[:1]
    return []


def bahan(kat, x, h, ang, kut, rantai):
    tgl = _tanggal(x["waktu"]); utama = ang[0]; topik = (h.get("topik") or "berita ekonomi")[:40]
    fakta = {a["label"]: a["nilai"] for a in ang}
    if kut:
        fakta["kutipan"] = kut; fakta["penutur"] = h.get("penutur", "")
    fakta["tanggal_berita"] = tgl
    adegan = [{"tpl": "hook", "data": {"kicker": topik, "big": utama["nilai"], "sub": utama["label"]}, "n": 2, "warna": "biru",
               "arah": (f"Kalimat 1: {utama['label']} {utama['nilai']} (berita {tgl}). Kalimat 2: kenapa ini penting buat dompetmu? "
                        "Tetap netral, tanpa opini.")}]
    for a in ang[1:3]:
        adegan.append({"tpl": "hook", "data": {"kicker": a["label"][:40], "big": a["nilai"], "sub": topik}, "n": 2, "warna": "emas",
                       "arah": f"Kalimat 1: {a['label']} {a['nilai']}. Kalimat 2: jelaskan artinya dengan bahasa sehari-hari, tanpa angka baru dan tanpa opini."})
    if kut:
        adegan.append({"tpl": "hook", "data": {"kicker": ("kata " + h.get("penutur", ""))[:44], "big": "“", "sub": kut}, "n": 2, "warna": "biru",
                       "arah": (f"Kalimat 1: HANYA kutipan persis ini tanpa tambahan: \"{kut}\". Kalimat 2: sebut nama singkat penuturnya "
                                f"({(h.get('penutur') or '').split(',')[0][:30]}, tanpa jabatan panjang) dan maksud kutipan, sederhana dan netral, maks 12 kata.")})
    try:  # data valu.id ikut dibahas (pemilik 13 Des 2026): angka makro resmi untuk makro, kartu emiten untuk aksi korporasi/tokoh
        adegan += _data_valu(kat, x, h, fakta)
    except Exception as e:  # noqa: BLE001
        print("[berita] data valu.id dilewati:", str(e)[:120], flush=True)
    adegan.append({"tpl": "daftar", "data": {"judul": "rantai dampaknya", "items": [{"t": r} for r in rantai]}, "n": 3, "warna": "hijau",
                   "arah": "Tiga kalimat pendek, satu per poin daftar, tanpa angka baru, netral tanpa menilai tokoh atau kebijakan."})
    adegan.append({"tpl": "cta", "data": {"tanya": h.get("tanya") or "Menurutmu dampaknya ke kamu gimana?", "ketik": "terasa"}, "n": 1, "warna": "hijau",
                   "arah": f"Ajak penonton menjawab di komentar: '{h.get('tanya') or 'Menurutmu dampaknya ke kamu gimana?'}'. Satu kalimat, sebut 'tulis di komen'."})
    return {"topik": f"berita_{kat}", "judul": x["judul"][:90], "fakta": fakta, "adegan": adegan, "tanpa_tokoh": True,
            "berita_link": x["link"], "sumber": f"{x['media']}, {tgl}",
            "nada": ("Informatif, netral, santai. Jangan menilai, memuji, atau mengkritik tokoh, partai, atau kebijakan. Tanpa ajakan beli/jual; "
                     "transaksi orang dalam diceritakan sebagai fakta, bukan sinyal untuk ikut. Tiap angka disebut bersama artinya PERSIS seperti "
                     "nama kuncinya di FAKTA (jangan ganti arti, misalnya realisasi jadi kuota). Jangan mengaitkan dengan momen belanja atau promo."),
            "disclaimer": "Ringkasan berita untuk edukasi. Bukan opini politik, bukan rekomendasi.",
            "hashtag": HASHTAG}


def _pembuat(kat):
    def f(rng, hindari=()):
        return pilih_berita(kat, hindari)
    f.__name__ = f"berita_{kat}"
    return f


PEMBUAT = {f"berita_{k}": _pembuat(k) for k in KATEGORI}
KAT = {f"berita_{k}": k for k in KATEGORI}


if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or list(KATEGORI)):
        try:
            b = pilih_berita(k)
            print(k, "|", b["judul"], "|", b["sumber"]); print("  fakta:", json.dumps(b["fakta"], ensure_ascii=False))
            print("  rantai:", [i["t"] for a in b["adegan"] if a["tpl"] == "daftar" for i in a["data"]["items"]])
        except Exception as e:  # noqa: BLE001
            print(k, "GAGAL", e)
