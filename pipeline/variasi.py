"""Variasi per reel di dalam gaya yang sama (pemilik 20 Des 2026 01:40: "kalaupun per kategori sudah ditetapkan gayanya, jangan template
dari aspek audio, visual, pembawaan, semuanya; variatif; keputusan dari riset yang banyak data").

Tiap reel memilih satu nilai per dimensi. Nilai reel terakhir (subjenis sama untuk visual, akun untuk lainnya) tidak diulang berturut-turut.
Bila data cukup (data/variasi_belajar.json dari aturan.belajar: >= 3 reel per nilai), nilai terbaik dipilih 60%, sisanya dijelajah.
Hanya bentuk penyampaian; fakta, angka, dan aturan naskah tidak disentuh.

Dasar riset (dicek 20 Des 2026, studi besar 2024-2026; sebagian besar observasional, jadi dipakai sebagai bahan uji, bukan janji lift):
- Pembuka teks di layar 1,79x views (Postdom Okt 2026, 1.272 video); teks pembuka ukuran sedang 1,40x; pertanyaan/klaim tebal di pembuka
  59% tembus 5x views (Refluenced, 5.528 Reels).
- Struktur: daftar/listicle 2,12x views dan 1,39x simpan; cerita 1,50x; cerita sudut pandang orang pertama 1,74x views tapi simpan 0,75x;
  POV/skit 58% tembus (Refluenced). Penutup rekap 1,52x views + 1,21x simpan; janji terbuka di pembuka (open loop) 1,46x (Postdom).
- Penutup yang menyambung ke awal (loop mulus) 4,22x vs 2,24x views biasa (Blossom, 3.435 video, Nov 2026).
- Sering ganti sudut/lokasi 5,81x vs sudut tetap tanpa potongan 1,46x (Blossom, 51 rb post); 10-25 potongan/menit 1,53x views (Postdom);
  jumlah potongan berbentuk U terbalik (Xiao dkk., Internet Research 2024, 2.511 video).
- Bicara lebih cepat berkaitan dengan lebih banyak share (Xiao dkk. 2024); ucapan di 3 detik pertama +24,7% bertahan 10 dtk (Emplifi 2026).
- Keragaman kreatif +13% konversi, penyegaran mingguan +10-12% (TikTok Creative Center); pengulangan di dalam satu video 2,26x vs 2,02x (Blossom).
- Musik: tidak ada BPM optimal yang terbukti; lagu tren 7,27x (Blossom) tidak bisa dipakai (lisensi), jadi musik buatan sendiri divariasikan.
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__)); BELAJAR = os.path.join(os.path.dirname(HERE), "data", "variasi_belajar.json")

DIMENSI = {
    # pembawaan
    "struktur": ["daftar", "cerita_pov", "tanya_jawab", "mitos_fakta", "sebelum_sesudah"],
    "pembuka": ["angka", "tanya", "klaim", "janji"],
    "penutup": ["rekap", "loop", "tanya"],
    "nada": ["lugas", "penasaran", "hangat", "serius"],
    "belokan": ["angka_berbalik", "anggapan_terbalik", "biaya_tersembunyi", "pelaku_tak_terduga"],
    "caption": ["tanya", "angka", "satu_cerita", "reaksi"],
    "pemicu": ["penasaran", "kontra", "bukti", "emosi", "daftar", "tanya", "cerita", "mitos", "angka"],  # skill viral-hooks (20 Des 2026)
    # audio
    "tempo": [1.04, 1.08, 1.12],
    "musik": ["tenang", "tegang", "ceria", "minimal"],
    # visual
    "aksen": ["#22C38E", "#29E3FF", "#F2B544", "#FF6B8B", "#9B8CFF", "#7BE36A", "#FF9A3C"],
    "tata": [0, 1, 2],
    "pola": [0, 1, 2],
    "kartu": [0, 1],
    "potong": [0, 1],  # 1 = ganti sudut kamera di tengah adegan 3D (lebih banyak potongan)
    "lapis": ["tanpa", "hook", "puncak", "cuplikan"],  # klip video di atas dunia 3D (pipeline/video_ai.py, pemilik 23 Des 2026)
    "papan": [0, 1],   # 1 = papan angka besar per babak (referensi cerita segaladuit/ceritaunikmu, 20 Des 2026)
    # 1 = pil "Tebak dulu" ~1,3 dtk sebelum angka inti, di momen hening suara.mix (riset harian 27 Des 2026). Dasar: efek generasi
    # (menebak dulu sebelum diberi jawaban meningkatkan ingatan; Slamecka & Graf 1978, Potts & Shanks 2014) dan ide antrean "kuis tebak
    # angka". Tanpa angka pengecoh: hanya ajakan menebak, angka tetap dari narasi.
    "tebak": [0, 1],
}

ARAH = {
    "struktur": {
        "daftar": "Bingkai isi sebagai daftar bernomor (1, 2, 3...) di narasi; tiap adegan satu butir.",
        "cerita_pov": "Bingkai sebagai sudut pandang orang pertama dari tokoh fiktif ('aku'), tetap memakai fakta yang sama.",
        "tanya_jawab": "Bingkai sebagai rangkaian pertanyaan yang dijawab bertahap; tiap jawaban memancing pertanyaan berikutnya.",
        "mitos_fakta": "Bingkai sebagai anggapan umum yang dipatahkan fakta, satu per adegan.",
        "sebelum_sesudah": "Bingkai sebagai sebelum vs sesudah tahu faktanya: apa yang dikira, lalu apa yang sebenarnya terjadi.",
    },
    "pembuka": {
        "angka": "Kalimat pertama dibuka dengan angka paling mengejutkan dari FAKTA.",
        "tanya": "Kalimat pertama berupa pertanyaan yang jawabannya baru keluar di tengah video.",
        "klaim": "Kalimat pertama berupa klaim tegas yang terasa salah, lalu dibuktikan.",
        "janji": "Kalimat pertama menjanjikan satu hal yang baru dibuka di akhir (janji terbuka).",
    },
    "penutup": {
        "rekap": "Sebelum ajakan komentar, rangkum inti dalam satu kalimat pendek.",
        "loop": "Kalimat terakhir menyambung ke kalimat pertama supaya video terasa berputar ulang.",
        "tanya": "Tutup dengan satu pertanyaan ke penonton yang jawabannya satu kata.",
    },
    "nada": {
        "lugas": "Nada lugas dan cepat.",
        "penasaran": "Nada penasaran, seperti membongkar rahasia.",
        "hangat": "Nada hangat, seperti teman bercerita.",
        "serius": "Nada serius dan tenang, seperti analis.",
    },
}
ARAH["belokan"] = {
    "angka_berbalik": "Plot twist di tengah: angka yang tadinya terlihat menguntungkan ternyata berbalik merugikan (atau sebaliknya), dari FAKTA.",
    "anggapan_terbalik": "Plot twist di tengah: yang dianggap aman/benar oleh kebanyakan orang ternyata kebalikannya, dibuktikan FAKTA.",
    "biaya_tersembunyi": "Plot twist di tengah: ada biaya, potongan, atau syarat tersembunyi yang mengubah hasil, dari FAKTA.",
    "pelaku_tak_terduga": "Plot twist di tengah: pihak yang paling diuntungkan/dirugikan ternyata bukan yang penonton kira.",
}
import igskill as _ig  # noqa: E402
ARAH["pemicu"] = dict(_ig.PEMICU)
ARAH["caption"] = {
    "tanya": "CAPTION: baris pertama pertanyaan pendek yang memancing jawaban satu kata.",
    "angka": "CAPTION: baris pertama satu angka paling mengejutkan dari FAKTA.",
    "satu_cerita": "CAPTION: baris pertama satu kalimat cerita/situasi sehari-hari penonton.",
    "reaksi": "CAPTION: baris pertama reaksi jujur orang biasa saat tahu fakta ini, lalu faktanya.",
}
GAYA_SUARA = {
    "lugas": "Crisp, fast, matter-of-fact delivery.",
    "penasaran": "Curious, slightly conspiratorial delivery, as if revealing a secret.",
    "hangat": "Warm, friendly delivery, like a close friend.",
    "serius": "Calm, serious analyst delivery, measured but not slow.",
}


def _akhir(riwayat, kunci, subjenis=None):
    for r in reversed(riwayat or []):
        pb = r.get("pembawaan") or {}
        if subjenis and pb.get("subjenis") != subjenis:
            continue
        v = (r.get("variasi") or {}).get(kunci) if kunci != "visual" else pb.get("visual")
        if v is not None:
            return v
    return None


def _belajar():
    try:
        return json.load(open(BELAJAR))
    except (OSError, ValueError):
        return {}


def _larang(kunci):
    """Keputusan audit (pipeline/audit.py): nilai yang sedang dijeda karena terlalu sering dipakai atau cacat berulang."""
    try:
        k = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "audit_keputusan.json")))
    except (OSError, ValueError):
        return set()
    base = kunci.split(":")[0]
    return set(k.get("larang", {}).get(base, []))


def _pilih(rng, kunci, pilihan, hindari):
    p = [x for x in pilihan if x != hindari] or list(pilihan)
    p = [x for x in p if x not in _larang(kunci)] or p
    best = (_belajar().get(kunci) or {}).get("terbaik")
    if best in p and rng.random() < 0.6:  # manfaatkan yang terbukti, tetap jelajah 40%
        return best
    return rng.choice(p)


def visual(pilihan, seed, riwayat, subjenis):
    """Gaya untuk reel ini: dari daftar subjenis, bukan gaya reel terakhir subjenis yang sama (bila ada pilihan lain)."""
    if not isinstance(pilihan, list):
        return pilihan
    return _pilih(random.Random(seed * 13 + 5), "visual:" + str(subjenis), pilihan, _akhir(riwayat, "visual", subjenis))


def pilih(seed, riwayat, tetap=None, garam=""):
    """Satu nilai per dimensi. `tetap`: dimensi yang dikunci aturan segmen (mis. kasta selalu penutup loop).
    `garam` (nama topik) membuat dua reel dengan seed sama tetap berbeda (uji 20 Des 2026: dua uji sehari mendapat variasi identik)."""
    import zlib
    rng = random.Random(seed * 7 + 3 + zlib.crc32(str(garam).encode()))
    v = {k: _pilih(rng, k, opsi, _akhir(riwayat, k)) for k, opsi in DIMENSI.items()}
    v.update(tetap or {})
    # pemicu (viral-hooks) dan pembuka harus searah, supaya arahan hook tidak saling bertentangan
    if "pembuka" not in (tetap or {}):
        selaras = {"tanya": "tanya", "angka": "angka", "kontra": "klaim", "mitos": "klaim", "daftar": "janji", "bukti": "angka"}.get(v.get("pemicu"))
        # Riset harian 21 Des 2026: penyelarasan ini dulu menimpa jeda audit (klaim dijeda tetapi tetap 3x berturut-turut lewat pemicu
        # kontra/mitos). Nilai yang dijeda audit tidak boleh masuk lewat jalur ini.
        if selaras and selaras not in _larang("pembuka"):
            v["pembuka"] = selaras
    # Musik searah nada (audit 20 Des 2026: musik ceria di topik serius terasa terlalu santai). Ceria hanya untuk nada hangat/penasaran.
    if v.get("musik") == "ceria" and v.get("nada") not in ("hangat", "penasaran") and "musik" not in (tetap or {}):
        v["musik"] = rng.choice(["tenang", "tegang", "minimal"])
    v["fov"] = round(rng.uniform(28, 33), 1)  # < 28 memotong tokoh/benda di tepi (uji 20 Des 2026)
    v["tinggi"] = round(rng.uniform(0.9, 1.15), 2)
    return v


def arah(v, bedah=False):
    """Teks prompt naskah. Bedah saham punya struktur tetap (kartu.bedah_saham): hanya pembuka, nada, penutup."""
    k = ["pembuka", "nada", "penutup", "caption"] if bedah else ["struktur", "pembuka", "nada", "penutup", "caption"]  # pemicu dan belokan dilepas 23 Des 2026: memutus alur sebab-akibat
    t = " ".join(ARAH[x][v[x]] for x in k if v.get(x) in ARAH[x])
    return "VARIASI REEL INI (kerangka penjelasan tetap didahulukan): " + t if t else ""


def belajar(rows):
    """rows: [{views, variasi}] reel terbit berumur >= 12 jam. Simpan nilai terbaik per dimensi bila >= 3 reel per nilai dan >= 1,2x."""
    import statistics
    out = {}
    for k in list(DIMENSI) + ["visual"]:
        g = {}
        for r in rows:
            x = (r.get("variasi") or {}).get(k)
            if x is not None:
                g.setdefault(str(x), []).append(r["views"])
        g = {x: y for x, y in g.items() if len(y) >= 3}
        if len(g) >= 2:
            m = sorted(((statistics.median(y), x) for x, y in g.items()), reverse=True)
            ent = {"median": {x: statistics.median(y) for x, y in g.items()}, "n": {x: len(y) for x, y in g.items()}}
            if m[0][0] >= 1.2 * m[1][0]:
                best = m[0][1]
                opsi = DIMENSI.get(k, [])
                ent["terbaik"] = next((o for o in opsi if str(o) == best), best)
            out[k] = ent
    json.dump(out, open(BELAJAR, "w"), ensure_ascii=False, indent=1)
    return out
