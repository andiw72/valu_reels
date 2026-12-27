"""Naskah: Gemini menulis kalimat narasi/subtitle dan caption dari `bahan` (topik.py). Angka hanya boleh dari fakta.

Keluaran: {"adegan": [["kalimat", ...], ...], "caption": "..."} yang sudah lolos validasi. Gagal 3 kali: RuntimeError.
"""
import json
import re

import angka
import gemini
import hook
import paham


def _diag():
    """Batas kalimat dari diagnosa views otomatis (pipeline/diagnosa.py); bawaan 8 dan 12 kata."""
    import os
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "diagnosa.json")
    try:
        d = json.load(open(f))
        return int(d.get("kalimat1_maks_kata", 8)), int(d.get("kalimat_maks_kata", 12))
    except (OSError, ValueError):
        return 8, 12


# 23 Des 2026: batas 10-12 kata membuat kalimat pecah dan sebab-akibat hilang (keluhan pemilik). Diagnosa tidak lagi boleh menyempitkan di bawah ini.
_K1, _KN = (max(a, b) for a, b in zip(_diag(), (10, 16)))
K1, KN = _K1, _KN
MAKS_HURUF = 115   # per kalimat; reel tanpa suara (teks dibaca di layar) tetap 70

GAYA_HOOK = {
    "angka": "Kalimat pertama langsung menyebut angka paling mengejutkan dari fakta.",
    "tanya": "Kalimat pertama berupa pertanyaan langsung ke penonton ('kamu ...?').",
    "salah": "Kalimat pertama menyebut kesalahan umum ('Banyak orang salah soal ...', 'Jangan ... dulu').",
    "kontras": "Kalimat pertama membandingkan dua hal yang kontras dalam satu kalimat pendek.",
}
REHOOK_KATA = 65  # ~25 detik narasi (rata-rata ~2,6 kata/detik)
REHOOK = ("tapi", "ternyata", "padahal", "nah", "masalahnya", "justru", "bedanya", "belum selesai", "yang bikin", "coba tebak",
          "rahasianya", "kuncinya", "anehnya", "lucunya", "di sinilah", "sekarang bayangkan", "terus", "eits", "jangan senang dulu",
          "bayangkan", "pertanyaannya", "kenapa", "gimana", "bagaimana", "selisihnya", "faktanya", "yang menarik", "lalu")
LARANG_UMUM = ["valu", "link", "bio", "aplikasi", "download", "unduh", "promo", "dijamin", "pasti untung", "cuan pasti"]
# Humanizer (github.com/blader/humanizer, MIT; diadaptasi ke bahasa Indonesia 13 Des 2026, keputusan pemilik):
# pola khas tulisan AI. Penanda re-hook dan "Coba bayangkan" dari standar pemilik tetap boleh.
POLA_AI = ["tidak hanya", "bukan sekadar", "bukan hanya soal", "di era", "krusial", "esensial", "mari kita", "perlu diingat",
           "pada akhirnya", "menariknya", "tak dapat dipungkiri", "tidak dapat dipungkiri", "menyelami", "lanskap",
           "sebuah perjalanan", "kunci sukses", "para ahli", "banyak pakar", "di dunia yang", "semakin kompleks",
           "hal ini menunjukkan", "sangatlah", "luar biasa penting", "game changer", "revolusioner"]
# Nasihat normatif pemula yang ditolak (pemilik 17 Des 2026); boleh bila istilah itu memang ada di judul/fakta topik.
NORMATIF = ["diversifikasi", "dana darurat", "telur di satu keranjang", "satu keranjang", "jangka panjang", "profil risiko", "fomo",
            "dengan bijak", "lebih bijak", "kelola keuangan", "atur keuangan", "mulai sekarang", "mulai dari sekarang", "konsisten",
            "aset aman", "aset dingin", "sesuaikan dengan", "pahami risikonya", "literasi keuangan", "jangan lupa menabung",
            "sisihkan", "investasi sejak dini", "disiplin"]
# Istilah terkunci: humanizer tidak boleh mengubah makna istilah teknis (temuan sampel: "rata-rata pasar" untuk wajar band).
# pemilik 13 Des 2026 20:18: wajar band DISEBUT "rata-rata pasar menilai 5 tahun ke belakang" (aturan lama "bukan rata-rata pasar" dicabut)
ISTILAH_SALAH = []
# pemilik 13 Des 2026: sebut "harga wajar", bukan "wajar model"; berita tidak dilabeli langsung baik/buruk (ceritakan dampaknya)
ISTILAH_GANTI = {"kurs jisdor": "kurs dolar", "wajar model": "harga wajar", "harga wajar model": "harga wajar", "harga wajar valu.id": "harga wajar",
                 "wajar valu.id": "harga wajar", "harga wajar valu titik i de": "harga wajar", "wajar band": "rata-rata pasar 5 tahun",
                 "wajar riwayat 5 tahun": "rata-rata pasar 5 tahun ke belakang"}
# perumpamaan barang sehari-hari di pembuka (pemilik 13 Des 2026 20:18: "lihat harga wajar biar bisa dijual kembali"); beli/jual SAHAM tetap dilarang
BOLEH_SAHAM = [r"(di|men)?jual kembali", r"(mem|di)?beli (motor|mobil|rumah|tanah|hp|ponsel|sepeda|barang|laptop|emas perhiasan)( bekas| second)?",
               r"(men|di)?jual (motor|mobil|rumah|tanah|hp|ponsel|sepeda|barang|laptop)( bekas| second)?"]
LABEL_BERITA = ["kabar baik", "kabar buruk", "berita baik", "berita buruk"]
LABEL_KARTU = ["lolos cek", "level biasa", "laba normal ("]  # label kartu yang tidak boleh dibacakan apa adanya ("0,75x" diganti otomatis "0,75 kali")
LARANG_SAHAM = ["beli", "jual", "murah", "mahal", "rekomendasi", "undervalued", "overvalued", "target harga", "saatnya", "borong"]


def _tanpa_suara(bahan):
    return (bahan.get("pembawaan") or {}).get("suara") == "musik"


def prompt(bahan, gaya, playbook="", kerangka=None):
    """Ditulis ulang 23 Des 2026: versi lama menumpuk belasan aturan gaya yang saling bertabrakan, sehingga model mengejar gaya dan lupa
    menjelaskan. Sekarang urutannya: kerangka penjelasan, cara menjelaskan, contoh, baru batasan."""
    KN = min(_KN, bahan.get("kata_maks", _KN)) if _tanpa_suara(bahan) else _KN
    rencana = [{"adegan": i + 1, "di_layar": _layar(a), "kira_kira_kalimat": a["n"], "arahan": a["arah"]} for i, a in enumerate(bahan["adegan"])]
    if rencana and _alur(bahan):  # arahan pembuka lama selalu "fakta aneh dulu": biarkan alur yang menentukan
        rencana[0]["arahan"] = "Pembuka mengikuti ALUR CERITA. Bahan yang boleh dipakai: " + rencana[0]["arahan"]
    return f"""Kamu menulis narasi video pendek keuangan berbahasa Indonesia. Tugas utamamu MENJELASKAN: orang yang mendengar sekali, sambil scroll, harus bisa
menceritakan ulang isinya dan alasannya ke teman. Isinya boleh tingkat lanjut, bahasanya harus seringan obrolan.

TOPIK: {bahan['judul']}

KERANGKA PENJELASAN (tulang punggung; semua kalimat harus melayani ini):
{paham.teks(kerangka) if kerangka else '-'}

FAKTA (satu-satunya sumber angka; tidak semua harus dipakai):
{json.dumps(bahan['fakta'], ensure_ascii=False, indent=1)}

CARA MENJELASKAN (paling penting):
1. Satu video, satu gagasan. Fakta yang tidak membantu INTI ditinggalkan.
2. Kalimat pertama mengikuti ALUR CERITA dan sudah bisa dimengerti tanpa konteks. Kalimat kedua memperjelasnya. Penonton harus tahu ini soal apa dalam dua kalimat.
3. Pakai SATU contoh dan ikuti dari awal sampai akhir. Tiap angka diperkenalkan dulu itu angka apa, dari mana, baru disebut. Sesudah kejadian, sebut hasilnya.
4. Jawab "kok bisa?" secara tersurat, dengan kata seperti karena, makanya, akibatnya, jadi. Jangan melompati langkah: kalau A membuat C lewat B, sebut B.
5. Istilah asing hanya bila perlu, dan artinya disebut lebih dulu ("untung per lembar saham, namanya EPS"). Paling banyak satu istilah baru per video.
6. Tiap kalimat menyambung dari kalimat sebelumnya. "Ini" dan "itu" harus jelas menunjuk apa. Jangan ada kalimat pengisi ("bagian ini sering kelewat",
   "masalahnya belum selesai") atau daftar yang muncul tiba-tiba.
7. Penutup menutup apa yang dibuka di awal dalam satu kalimat, lalu apa artinya saat penonton bertemu kasus serupa. Bukan nasihat umum.
8. Penonton sudah paham dasar menabung, investasi, cicilan. Jangan ajari itu.

{_alur(bahan)}
CONTOH GAYA (topik lain; tiru kejelasannya, JANGAN salin kalimat atau urutan ceritanya):
Buruk: "Stok turun 30%. Harga naik 50%. Pendapatan justru naik. Kelangkaan itu menguntungkan. Cek pasokanmu."
Baik: "Petani cabai ini gagal panen, tapi uangnya malah lebih banyak. Biasanya dia panen 10 karung dan laku satu juta per karung. Tahun ini hujan merusak
kebunnya, sisanya cuma 7 karung. Masalahnya, kebun orang lain juga rusak, jadi cabai langka dan pembeli berebut. Harganya naik jadi dua juta per karung.
Makanya 7 karung itu menghasilkan lebih banyak uang daripada 10 karung tahun lalu."
Bedanya: yang baik punya pelaku, urutan kejadian, dan alasan di setiap perubahan.

ADEGAN (narasi mengikuti yang tampil di layar; jumlah kalimat boleh beda satu-dua asal jelas; arahan yang bertabrakan dengan kerangka diabaikan):
{json.dumps(rencana, ensure_ascii=False, indent=1)}

NADA: {bahan.get('nada') or 'santai dan percaya diri, seperti teman yang paham pasar sedang bercerita. Pakai "kamu".'}
{"" if _alur(bahan) else "GAYA PEMBUKA: " + GAYA_HOOK[gaya] + " (Kalau bertabrakan dengan kerangka atau arahan adegan 1, ikuti kerangka.)"}
{bahan.get('aturan_segmen', '')}
{('CATATAN PERFORMA (abaikan bila membuat naskah kurang jelas):' + chr(10) + playbook) if playbook else ''}
{('JANGAN mengulang kalimat atau perumpamaan dari video sebelumnya ini:' + chr(10) + chr(10).join('- ' + x for x in bahan['hindari_kalimat'][-40:])) if bahan.get('hindari_kalimat') else ''}

BATASAN KERAS:
- Total seluruh adegan maksimal {sum(a['n'] for a in bahan['adegan']) + (1 if bahan['topik'] in ('harga_wajar', 'bedah_kilat') else 3)} kalimat. Kalimat pertama maksimal {K1} kata. Kalimat lain maksimal {KN} kata, lengkap dengan subjek dan predikat, enak diucapkan. Variasikan panjangnya.
- Angka hanya dari FAKTA, ditulis persis formatnya. Paling banyak dua angka per kalimat. Bilangan 1 sampai 12 untuk urutan boleh.
- Tandai 1 sampai 2 kata kunci per kalimat dengan **tebal**.
- Tanpa emoji, merek, aplikasi, situs, atau link. Tanpa janji hasil, tanpa ajakan transaksi.
- Tanpa klise: krusial, esensial, di era, mari kita, perlu diingat, pada akhirnya, menariknya, tidak hanya X tapi juga Y.
- Istilah tetap: "harga wajar" (bukan "wajar model"), "rata-rata pasar menilai 5 tahun ke belakang", "laba normal". Jangan sebut kata "kartu".

CAPTION: 2 sampai 4 baris pendek. {_ig_suara(bahan)} Baris pertama menyebut keanehannya dengan jelas. Baris terakhir satu pertanyaan. Lalu hashtag:
{' '.join(bahan['hashtag'])}. Tanpa disclaimer atau sumber. Angka hanya dari FAKTA.
JUDUL COVER: 3 sampai 6 kata yang langsung bisa dimengerti, satu kata kunci boleh **tebal**, angka hanya dari FAKTA.

Jawab JSON saja: {{"adegan": [["kalimat 1", "kalimat 2"], ...], "caption": "...", "judul_cover": "..."}}"""


def _ig_suara(bahan):
    import datetime as dt
    import igskill
    return igskill.suara_caption(bahan.get("topik") or "", dt.date.today().isoformat())


def _alur(bahan):
    import segar
    a = (bahan.get("variasi") or {}).get("alur")
    return (f"ALUR CERITA REEL INI (berganti tiap reel): {segar.ALUR[a]}\nWUJUDNYA (wajib terlihat): {segar.WUJUD[a]} Urutan layar tetap diikuti; bila alur ini membuat sebabnya tidak jelas, "
            "kejelasan didahulukan. Orang contoh tidak diberi angka di luar FAKTA.\n") if a in segar.ALUR else ""


def _layar(a):
    """Ringkasan isi layar adegan supaya narasi menjelaskan yang sedang terlihat."""
    d = a.get("data") or {}
    if d.get("rows"):
        return f"{d.get('judul', '')}: " + "; ".join(f"{r.get('label')} = {r.get('teks')}" for r in d["rows"])
    if d.get("items"):
        return f"{d.get('judul', '')}: " + "; ".join(str(x.get("t")) for x in d["items"])
    return " ".join(str(d[k]) for k in ("kicker", "label", "big", "teks", "sub", "tanya") if d.get(k)) or "gambar suasana"


def izin(bahan):
    z = set()
    for v in bahan["fakta"].values():
        z.update(angka.angka_dalam(str(v)))
    for a in bahan["adegan"]:
        z.update(angka.angka_dalam(json.dumps(a["data"], ensure_ascii=False)))
    # 5 = frasa tetap "rata-rata pasar menilai 5 tahun ke belakang"
    z.update({5.0, 2025.0, 2026.0, 2027.0, 15.0, 30.0, 50.0, 20.0, 100.0})
    return z


def periksa(bahan, hasil):
    salah = []
    ad = hasil.get("adegan")
    if not isinstance(ad, list) or len(ad) != len(bahan["adegan"]):
        return [f"jumlah adegan harus {len(bahan['adegan'])}"]
    z = izin(bahan)
    larang = LARANG_UMUM + (LARANG_SAHAM if bahan["topik"] in ("harga_wajar", "bedah_kilat") else [])
    larang = [w for w in larang if w not in bahan.get("izin_kata", [])]  # mis. "dijamin" untuk topik penjaminan LPS (selingan kasta_instrumen)
    # bedah saham: jumlah kalimat per adegan tepat (struktur kartu). Lainnya (17 Des 2026): boleh n atau n+1 per adegan asal total
    # tidak lebih dari jumlah rencana + 2, karena batas kata pendek per segmen membuat Gemini memecah ide (uji berita_makro gagal 4x).
    # 24 Des 2026: hitungan tepat dilepas juga untuk bedah saham (6 dari 6 percobaan gagal di uji); hanya total yang dijaga, lebih ketat.
    ketat = False; lebih = 1 if bahan["topik"] in ("harga_wajar", "bedah_kilat") else 5
    rencana_n = sum(a["n"] for a in bahan["adegan"])
    if not ketat and isinstance(ad, list) and all(isinstance(ks, list) for ks in ad) and sum(len(ks) for ks in ad) > rencana_n + lebih:
        salah.append(f"total kalimat maksimal {rencana_n + lebih}")
    for i, (a, ks) in enumerate(zip(bahan["adegan"], ad)):
        if not isinstance(ks, list) or (len(ks) != a["n"] if ketat else not (1 <= len(ks) <= a["n"] + 2)):
            salah.append(f"adegan {i + 1} harus {a['n']} kalimat" + ("" if ketat else " (boleh lebih satu atau dua)"))
            continue
        for k in ks:
            polos = k.replace("**", "")
            uji = polos
            for w in BOLEH_SAHAM:
                uji = re.sub(w, " ", uji, flags=re.I)
            if len(polos) > (70 if _tanpa_suara(bahan) else MAKS_HURUF) or len(polos.split()) < 2:
                salah.append(f"kalimat terlalu panjang/pendek: {polos!r}")
            if k.count("**") % 2:
                salah.append(f"tanda ** tidak berpasangan: {k!r}")
            if bahan["topik"] in ("harga_wajar", "bedah_kilat") and re.search(r"(?<![\w])kartu", polos.lower()):
                salah.append(f"istilah: jangan sebut 'kartu', sebut harga wajar atau datanya: {polos!r}")
            kena = [w for w in larang if re.search(r"(?<![\w])" + re.escape(w) + (r"(?![\w])" if w == "bio" else ""), uji.lower())]  # "Biosolar" bukan "bio"
            if kena:
                salah.append(f"kata terlarang {kena} di: {polos!r}")
            if re.search(r"[\U0001F300-\U0001FAFF]", polos):
                salah.append(f"emoji di kalimat: {polos!r}")
            for v in angka.angka_sah(polos, z):
                salah.append(f"angka {angka.num(v, 2)} tidak ada di FAKTA: {polos!r}")
    if ad and ad[0] and len(ad[0][0].replace("**", "").split()) > K1 + 2:
        salah.append(f"kalimat pertama lebih dari {K1} kata")
    # 24 Des 2026: angka besar di layar harus diucapkan di adegan itu (layar 0,6% dengan narasi 0,1% membingungkan)
    for i, (a, ks) in enumerate(zip(bahan["adegan"], ad)):
        layar = angka.angka_nilai(str((a.get("data") or {}).get("teks") or "")) if a["tpl"] == "angka" else []
        ucap = {v for k in ks if isinstance(k, str) for v in angka.angka_nilai(k)} if isinstance(ks, list) else set()
        if layar and not set(layar) & ucap:
            salah.append(f"adegan {i + 1} harus menyebut angka yang tampil di layar: {a['data']['teks']}")
    # cek_rehook tidak dipakai lagi (23 Des 2026): memaksa kalimat pengisi yang memutus penjelasan
    salah += cek_manusiawi(ad)
    salah += cek_normatif(ad, bahan)
    jc = (hasil.get("judul_cover") or "").replace("**", "")
    if not jc or len(jc) > 48 or angka.angka_sah(jc, z):
        salah.append("judul_cover kosong, terlalu panjang (> 48 huruf), atau angkanya tidak ada di FAKTA")
    cap = hasil.get("caption") or ""
    if not cap.strip():
        salah.append("caption kosong")
    for v in angka.angka_sah(cap.split("#")[0], z):
        salah.append(f"angka {angka.num(v, 2)} di caption tidak ada di FAKTA")
    if re.search(r"link|\bbio\b|aplikasi", cap.lower()):
        salah.append("caption menyebut link/bio/aplikasi")
    return salah


def cek_manusiawi(ad):
    """Humanizer: kata klise AI (maks 1 per naskah), awal kalimat berulang 3 kali berturut-turut, istilah yang maknanya bergeser."""
    ks = [k.replace("**", "").lower() for a in ad if isinstance(a, list) for k in a]
    salah = []
    kena = [w for w in POLA_AI for k in ks if re.search(r"(?<![\w])" + re.escape(w) + r"(?![\w])", k)]
    if len(kena) > 1:
        salah.append(f"manusiawi: kata klise AI {sorted(set(kena))}")
    awal = [k.split()[0] if k.split() else "" for k in ks]
    for i in range(2, len(awal)):
        if awal[i] and awal[i] == awal[i - 1] == awal[i - 2]:
            salah.append(f"manusiawi: 3 kalimat berturut-turut diawali {awal[i]!r}")
            break
    for k in ks:
        if any(w in k for w in ISTILAH_SALAH):
            salah.append(f"istilah: makna wajar riwayat bergeser jadi rata-rata pasar: {k!r}")
        if "wajar model" in k:
            salah.append(f"istilah: sebut 'harga wajar', bukan 'wajar model': {k!r}")
        if any(w in k for w in LABEL_KARTU):
            salah.append(f"manusiawi: jangan membacakan label kartu, ceritakan artinya: {k!r}")
        if any(w in k for w in LABEL_BERITA):
            salah.append(f"istilah: jangan label kabar baik/buruk, ceritakan dampaknya ke perusahaan: {k!r}")
    return salah


def cek_normatif(ad, bahan):
    """Tolak nasihat normatif pemula (pemilik 17 Des 2026). Istilah yang memang bagian topik (ada di judul/fakta) dikecualikan."""
    konteks = (bahan.get("judul", "") + " " + json.dumps(bahan.get("fakta", {}), ensure_ascii=False)).lower()
    ks = [k.replace("**", "").lower() for a in ad if isinstance(a, list) for k in a]
    kena = sorted({w for w in NORMATIF if w not in konteks for k in ks if re.search(r"(?<![\w])" + re.escape(w) + r"(?![\w])", k)})
    return [f"normatif: hapus nasihat umum pemula {kena}; ganti dengan fakta/mekanisme dari FAKTA dan implikasinya"] if kena else []


def cek_rehook(ad):
    """Tiap jendela ~REHOOK_KATA kata setelah kalimat pertama harus memuat kalimat re-hook (langkah 4)."""
    ks = [k.replace("**", "") for a in ad if isinstance(a, list) for k in a]
    sejak = 0; salah = []
    for i, k in enumerate(ks[1:], 1):
        if k.rstrip().endswith("?") or any(re.search(r"(?<![\w])" + re.escape(w) + r"(?![\w])", k.lower()) for w in REHOOK):
            sejak = 0; continue
        sejak += len(k.split())
        if sejak > REHOOK_KATA:
            salah.append(f"re-hook: lebih dari {REHOOK_KATA} kata tanpa kalimat pembuka loop baru sebelum {k!r}")
            sejak = 0
    return salah


def _tanya_besar(p, tunggu=[480]):
    """Naskah hanya dari model besar. Saat 503/429 tunggu 60 detik lalu coba lagi, paling lama 8 menit per reel; sesudah itu baru model
    kecil (uji 23 Des 2026: naskah gemini-3.5-flash-lite "Kamu kena apa? Return Rp100.000.000?" lolos semua cek padahal tidak bermakna)."""
    import time
    besar = [m for m in gemini.MODELS if "lite" not in m]
    while besar:
        try:
            return gemini.tanya(p, as_json=True, temperature=0.8, models=besar)
        except RuntimeError as e:
            if "semua model gagal" not in str(e) or tunggu[0] <= 0:
                break
            print(f"[naskah] model besar sibuk, tunggu 60 dtk (sisa {tunggu[0]})", flush=True); tunggu[0] -= 60; time.sleep(60)
    return gemini.tanya(p, as_json=True, temperature=0.8)


def tulis(bahan, gaya, playbook="", coba=6, revisi=None):
    """Tulis, periksa aturan, lalu uji ke penonton yang hanya mendengar narasi (paham.uji). Tidak lulus = ditulis ulang dengan catatannya.
    Naskah tetap (bahan["naskah_tetap"], tulisan tangan) melewati pemeriksaan yang sama, tanpa penulis."""
    kerangka = paham.kerangka(bahan, _tanya_besar)
    print("[paham] inti:", kerangka["inti"][:200], flush=True)
    p = prompt(bahan, gaya, playbook, kerangka); catatan = []; terbaik = None
    tetap = bahan.get("naskah_tetap")
    if revisi and revisi.get("naskah") and revisi.get("catatan"):  # belum lulus kurasi pra-tayang (27 Des 2026): perbaiki naskah lama, jangan mulai dari nol
        lama = [k for a in (revisi["naskah"] if len(revisi["naskah"]) == len(bahan["adegan"]) else revisi["naskah"][:len(bahan["adegan"])]) for k in a]
        catatan = ["naskah sebelumnya (pertahankan yang tidak dikeluhkan, ubah yang dikeluhkan juri): " + " / ".join(lama)] + revisi["catatan"][:10]
        if tetap:
            try:
                return tulis({k: v for k, v in bahan.items() if k != "naskah_tetap"}, gaya, playbook, coba, revisi)
            except RuntimeError as e:
                print("[revisi] penulis gagal, naskah tangan dipakai lagi:", str(e)[:200], flush=True)
    if tetap:
        h = json.loads(json.dumps(tetap)); salah = periksa(bahan, h)
        keras = [c for c in salah if not c.startswith(("re-hook", "manusiawi", "total kalimat"))]
        if keras:
            raise RuntimeError("naskah tetap gagal validasi: " + "; ".join(keras[:5]))
        lulus, nilai, cat = paham.uji(bahan, kerangka, h["adegan"])
        h.update({"model": "tulisan tangan", "paham": {"nilai": nilai, "lulus": lulus, "catatan": cat[:6]}})
        return h
    for i in range(coba):
        model, teks = _tanya_besar(p + ("\n\nPERBAIKI kesalahan sebelumnya:\n- " + "\n- ".join(catatan) if catatan else ""))
        try:
            h = json.loads(teks)
            h = h[0] if isinstance(h, list) and len(h) == 1 else h
            if not isinstance(h, dict):
                raise ValueError("bukan objek")
        except ValueError:
            catatan = ["jawaban bukan JSON valid (harus satu objek)"]
            continue
        for a in h.get("adegan") or []:  # "wajar model" diganti otomatis jadi "harga wajar" (pemilik 13 Des 2026)
            if isinstance(a, list):
                for j, k in enumerate(a):
                    besar = k[:1].isupper()
                    for lama, baru in sorted(ISTILAH_GANTI.items(), key=lambda x: -len(x[0])):
                        k = re.sub(re.escape(lama), baru, k, flags=re.I)
                    k = k.replace("harga harga wajar", "harga wajar")
                    k = re.sub(r"(\d+(?:,\d+)?)x(?![\w])", r"\1 kali", k)  # "0,75x laba" diucapkan "0,75 kali laba"
                    a[j] = (k[:1].upper() + k[1:]) if besar else k
        import igskill  # skill ig-human: buang karakter tak terlihat dan tipografi mesin (20 Des 2026)
        for a in h.get("adegan") or []:
            if isinstance(a, list):
                a[:] = [igskill.bersihkan(k) if isinstance(k, str) else k for k in a]
        if isinstance(h.get("caption"), str):
            h["caption"] = igskill.bersihkan(h["caption"])
            tagar = re.findall(r"#\w+", h["caption"])
            for x in tagar[4:-1] if len(tagar) > 5 else []:  # paling banyak 5 tagar: potong sendiri (tagar terakhir = #valuid), jangan membuang percobaan
                h["caption"] = re.sub(re.escape(x) + r"\b ?", "", h["caption"], count=1)
        if bahan.get("disclaimer") and h.get("caption"):  # caption tanpa disclaimer (pemilik 13 Des 2026 21:36)
            h["caption"] = "\n".join(x for x in h["caption"].split("\n") if bahan["disclaimer"][:40] not in x
                                     and not re.search(r"bukan rekomendasi|data kartu emiten|hitungan (model )?sederhana", x, re.I))
            h["caption"] = re.sub(r"\n{3,}", "\n\n", h["caption"]).strip()
        catatan = periksa(bahan, h)
        # skill ig-reel (hookscore) dan ig-caption: hook dan caption dinilai; lemah = minta perbaiki (gaya, tidak mengikat)
        try:
            hook = next(k for a in h.get("adegan") or [] for k in (a if isinstance(a, list) else []) if isinstance(k, str))
            h["hook_skor"], rinci = igskill.skor_hook(hook)
            if h["hook_skor"] < 50:
                lemah = ", ".join(k for k, v in rinci.items() if v < 60)
                catatan.append(f"hook lemah (skor {h['hook_skor']}/100, kurang: {lemah}): kalimat pertama <= 10 kata, ada angka/istilah konkret, ada taruhan (rugi/untung/bayar), langsung ke inti tanpa salam, sapa penonton atau berupa pertanyaan")
        except StopIteration:
            pass
        catatan += igskill.cek_caption(h.get("caption"))
        # QC gaya tidak mengikat (pemilik 20 Des 2026 02:17: "sesuaikan parameter quality check biar gak itu-itu mulu"): sejak percobaan
        # kedua dari akhir, cek gaya (re-hook, manusiawi, panjang kalimat, total kalimat) jadi peringatan. Cek fakta/angka, kata terlarang,
        # emoji, jumlah adegan, dan normatif tetap keras.
        GAYA_QC = ("re-hook", "manusiawi", "kalimat terlalu panjang", "total kalimat", "hook lemah", "caption gaya")
        if i >= coba - 2 and catatan and all(c.startswith(GAYA_QC) for c in catatan):
            print("naskah diterima dengan peringatan gaya:", catatan[:3], flush=True)
            catatan = []
        if not catatan:
            h["model"] = model
            lulus, nilai, cat = paham.uji(bahan, kerangka, h["adegan"])
            h["paham"] = {"nilai": nilai, "lulus": lulus, "dasar": paham.DASAR["terakhir"], "catatan": cat[:6]}
            if lulus:
                return h
            if lulus is None and i >= coba - 2:  # model penguji mati: jangan menahan tayangan selamanya, tandai belum diuji
                return h
            if lulus is not None and (terbaik is None or (h["paham"]["dasar"], nilai) > (terbaik["paham"]["dasar"], terbaik["paham"]["nilai"])):
                terbaik = h
            catatan = (["naskah sebelumnya (pertahankan kalimat yang tidak disebut di bawah, ubah yang disebut): " + " / ".join(k for a in h["adegan"] for k in a)] + cat) if cat else ["penguji tidak tersedia, tulis ulang lebih jelas"]
        print("naskah ditolak:", [c[:220] for c in catatan[:6]], flush=True)
    # bedah saham memuat dua cara hitung, nilainya selalu lebih rendah; jadwal tetap 4x seminggu: cukup inti dan sebab tertangkap tanpa salah makna
    batas = 5 if bahan["topik"] == "harga_wajar" else 6 if bahan["topik"].startswith("berita") else paham.NILAI_MINIMAL  # berita: fakta sudah tetap
    if terbaik and terbaik["paham"].get("dasar") and terbaik["paham"]["nilai"] >= batas:
        print("naskah diterima dengan nilai kejelasan", terbaik["paham"]["nilai"], flush=True)
        return terbaik
    raise RuntimeError("naskah gagal validasi: " + "; ".join(c[:160] for c in catatan[:5]))
