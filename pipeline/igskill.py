"""igskill: skill Instagram milik pemilik, dipakai langsung di pipeline (pemilik 20 Des 2026: "skill dipakai dalam pipeline
dan workflow, bukan dicatat doang").

Adaptasi bahasa Indonesia dari skill MIT di akun Claude pemilik (lisensi di docs/LICENSE-skill-ig.txt):
- ig-human (Jake Schincariol): bersihkan() membuang karakter tak terlihat dan tipografi mesin (em dash, kutip melengkung, elipsis).
- ig-caption (Jake Schincariol): cek_caption() memeriksa jendela ~125 karakter sebelum "... more", satu ajakan, tagar di akhir dan <= 5.
- ig-reel hookscore (Jake Schincariol): skor_hook() lima ciri hook kuat (bisa diucapkan < 3 dtk, penanda konkret, taruhan,
  muatan di depan, menyapa penonton). Hanya penyaring hook buruk (AUC 0,83 lawan hook buruk; 0,56 antar hook bagus), bukan peramal views.
- viral-hooks (Roman Knox): PEMICU = kategori pemicu psikologis hook, dipakai sebagai dimensi variasi yang dipelajari dari views
  (variasi.DIMENSI["pemicu"]). Hanya prinsip kategori; tidak ada contoh hook yang disalin.
- ig-audit (Jake Schincariol): audit() memberi kelipatan outlier tiap reel = views / median akun sendiri (bukan views mentah).
"""
import re
import statistics
import unicodedata

# ---------- ig-human ----------
_TAK_TERLIHAT = re.compile("[\u200b\u200c\u200d\u2060\u00ad\ufeff\u180e\u2061-\u2064\U000e0000-\U000e007f]")
_SPASI = re.compile("[\u00a0\u202f\u2007\u2009\u200a\u2002-\u2006]")
_TIPO = [("\u2014", ", "), ("\u2013", "-"), ("\u201c", '"'), ("\u201d", '"'), ("\u2018", "'"), ("\u2019", "'"), ("\u2026", "..."),
         ("\u2022", "-")]


def bersihkan(t):
    """Teks tanpa sidik mesin. Emoji dan baris baru dipertahankan."""
    if not t:
        return t
    t = _TAK_TERLIHAT.sub("", t); t = _SPASI.sub(" ", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Cf" or c in "\u200d\ufe0f")  # sisa karakter format; ZWJ emoji tetap
    for a, b in _TIPO:
        t = t.replace(a, b)
    t = re.sub(r" ,", ",", t); t = re.sub(r",\s*,", ",", t); t = re.sub(r",\s*\.", ".", t); t = re.sub(r"[ \t]{2,}", " ", t)
    return t.strip()


# ---------- ig-reel hookscore (adaptasi Indonesia) ----------
_TARUHAN = re.compile(r"\b(rugi|hilang|habis|utang|cicilan|bunga|denda|pajak|potong|bayar|gaji|tabungan|untung|jebakan|bangkrut|"
                      r"miskin|kaya|telat|salah|bahaya|diam-diam|tanpa sadar|ketipu|tipu|naik|turun|anjlok|melonjak|nyangkut)\b", re.I)
_SAPA = re.compile(r"\b(kamu|kau|lo|lu|anda|kita)\b", re.I)
_BASA = re.compile(r"^(halo|hai|hi|selamat (pagi|siang|sore|malam)|di video ini|kali ini|oke|jadi,|nah,|guys)\b", re.I)
_KONKRET = re.compile(r"\d|\brp\b|persen|%|\b(juta|miliar|triliun|ribu|tahun|bulan|hari|jam|detik)\b|\b[A-Z]{4}\b")


def skor_hook(h):
    """0-100 dan rincian lima cek. Hook = kalimat pertama narasi (penanda ** dibuang)."""
    h = re.sub(r"\*\*", "", h or "").strip()
    kata = re.findall(r"[\w%$.,-]+", h)
    n = len(kata)
    r = {
        "singkat": 100 if n <= 10 else max(0, 100 - (n - 10) * 15),           # ~3 kata/dtk: <= 10 kata terucap < 3,5 dtk
        "konkret": 100 if _KONKRET.search(h) else 30,
        "taruhan": 100 if _TARUHAN.search(h) else 40,
        "depan": 30 if _BASA.search(h) else (100 if (_KONKRET.search(" ".join(kata[:6])) or _TARUHAN.search(" ".join(kata[:6]))) else 65),
        "penonton": 100 if _SAPA.search(h) or h.endswith("?") else 55,
    }
    sk = round(statistics.mean(r.values()))
    if _BASA.search(h):  # dibuka salam/pengantar = hook buruk apa pun isinya (ig-reel: "catches greetings, preambles")
        sk = min(sk, 35)
    return sk, r


# ---------- ig-caption (adaptasi Indonesia) ----------
JENDELA = 125


_SUMBER = re.compile(r"(?:^|(?<=[.!?)] )|(?<=\()|(?<=\n))[ \t]*(?:sumber|data|foto|gambar|ilustrasi|visual|video|audio|musik|suara|efek suara|kredit)"
                     r"(?: (?:data|foto|gambar|video|audio|musik|visual|berita))?(?: \([^)\n]*\))?[ \t]*:[^\n]*", re.I | re.M)


def tanpa_sumber(c):
    """Caption tanpa sumber data, foto, audio, dan visual (pemilik 25 Des 2026 17:09). Sumber tetap tersimpan di meta.json untuk pengecekan.
    Tagar yang sebaris dengan kredit dipertahankan."""
    c = _SUMBER.sub(lambda m: " ".join(re.findall(r"#\w+", m.group(0))), c or "")
    c = "\n".join(x.rstrip() for x in c.replace("()", "").split("\n"))
    return re.sub(r"\n{3,}", "\n\n", c).strip()


# Suara caption (pemilik 25 Des 2026 17:11: lebih manusiawi, sesekali kata gaul dan emoji supaya santai). Kode yang mengundi supaya "sesekali" benar-benar
# sesekali dan kata yang sama tidak jadi ciri khas. Berita dan aturan resmi tidak memakai kata gaul.
GAUL = ["gokil", "boncos", "nyesek", "zonk", "plot twist", "kok bisa ya", "auto mikir", "ketampar", "FOMO", "ngeselin", "receh", "lah kok", "jujurly", "relate nggak"]


def suara_caption(topik, seed):
    """Arahan gaya caption untuk prompt penulis."""
    import random
    import zlib
    r = random.Random(zlib.crc32(f"{topik}{seed}".encode())); serius = topik.startswith(("berita", "ara_arb", "trading_halt")); x = r.random()
    t = ("Tulis seperti chat ke teman yang lagi kamu ceritain sesuatu: kalimat pendek, boleh tidak baku ('nggak', 'udah', 'ternyata', 'padahal'), ada reaksi manusiawi. "
         "Jangan meringkas video, jangan daftar bernomor, jangan bahasa laporan ('saat ini', 'tersebut', 'merupakan', 'berada di'). ")
    if not serius and x < 0.4:
        t += f"Boleh SATU kata gaul bila pas, misalnya: {', '.join(r.sample(GAUL, 3))}. Tidak pas = jangan dipaksa. "
    else:
        t += "Kali ini tanpa kata gaul. "
    y = r.random()
    return t + ("Tanpa emoji." if y < 0.2 else "Satu emoji yang sesuai isi, di akhir baris pertama atau kedua." if y < 0.75 or serius else "Dua emoji di baris yang berbeda.")


def cek_caption(c):
    """Daftar masalah gaya caption (peringatan, bukan penolakan keras)."""
    c = c or ""; m = []
    awal = c.strip().split("\n")[0][:JENDELA]
    if not awal or awal.startswith("#"):
        m.append("caption gaya: baris pertama kosong atau tagar; isi baris pertama dengan hook")
    elif _BASA.search(awal):
        m.append("caption gaya: baris pertama dibuka salam/pengantar; langsung ke inti")
    elif len(c.strip().split("\n")[0]) > JENDELA:
        m.append(f"caption gaya: baris pertama > {JENDELA} karakter, terpotong '... more' sebelum selesai")
    tag = re.findall(r"#\w+", c)
    if len(tag) > 5:
        m.append(f"caption gaya: {len(tag)} tagar, maksimal 5")
    badan = re.sub(r"(#\w+\s*)+$", "", c.strip())
    if re.search(r"#\w+", badan):
        m.append("caption gaya: tagar di tengah teks, taruh di akhir")
    tanya = len(re.findall(r"\?", badan)); ajak = len(re.findall(r"\b(komen|tulis di komentar|share|bagikan|simpan|save|tag)\b", badan, re.I))
    if tanya + ajak > 2:
        m.append("caption gaya: lebih dari satu ajakan; pilih satu")
    if re.search(r"^\s*\d+[.)] ", badan, re.M):
        m.append("caption gaya: daftar bernomor terasa kaku; tulis seperti cerita ke teman")
    k = re.search(r"\b(merupakan|tersebut|yakni|dikarenakan|terhadap|berada di|saat ini)\b", badan, re.I)
    if k:
        m.append(f"caption gaya: '{k.group(1)}' terdengar seperti laporan; pakai bahasa ngobrol")
    if len(c) > 2200:
        m.append("caption gaya: lebih dari 2.200 karakter (batas Instagram)")
    return m


# ---------- viral-hooks: pemicu psikologis (dimensi variasi) ----------
# Personal Confession tidak dipakai: akun tanpa wajah dan tanpa tokoh nyata. Arah ditulis sendiri, tanpa contoh hook dari database.
PEMICU = {
    "penasaran": "HOOK memakai celah rasa penasaran: sebut hasil atau akibatnya dulu, tahan penyebabnya sampai adegan berikutnya.",
    "kontra": "HOOK membantah anggapan umum yang dipercaya penonton, langsung di kalimat pertama, lalu buktikan dengan FAKTA.",
    "bukti": "HOOK dibuka dengan sumber resmi atau data (BI, OJK, BEI, laporan keuangan) yang memberi bobot pada klaim.",
    "emosi": "HOOK menyentuh rasa yang dikenal penonton (cemas gaji habis, takut rugi, lega) dalam situasi sehari-hari.",
    "daftar": "HOOK menjanjikan sejumlah poin yang jelas (angka jumlah poin dari naskah), lalu tiap adegan satu poin.",
    "tanya": "HOOK berupa pertanyaan yang jawabannya tidak bisa ditebak penonton dan dijawab di penutup.",
    "cerita": "HOOK dibuka di tengah kejadian (seseorang, tempat, momen) sebelum penjelasan apa pun.",
    "mitos": "HOOK menyebut satu mitos keuangan yang populer sebagai mitos, lalu bongkar dengan FAKTA.",
    "angka": "HOOK dibuka dengan satu angka spesifik dari FAKTA yang terasa besar atau aneh tanpa konteks.",
}


# ---------- ig-audit ----------
def audit(rows, n=30):
    """rows: [{id, views, ...}] urut waktu. Kelipatan outlier = views / median views n reel terakhir akun sendiri."""
    rows = [r for r in rows if r.get("views") is not None][-n:]
    if len(rows) < 5:
        return {"median": None, "reel": []}
    med = max(1, statistics.median(r["views"] for r in rows))
    out = sorted(({**r, "kali": round(r["views"] / med, 2)} for r in rows), key=lambda x: -x["kali"])
    return {"median": med, "reel": out}
