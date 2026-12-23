"""Naskah: Gemini menulis kalimat narasi/subtitle dan caption dari `bahan` (topik.py). Angka hanya boleh dari fakta.

Keluaran: {"adegan": [["kalimat", ...], ...], "caption": "..."} yang sudah lolos validasi. Gagal 3 kali: RuntimeError.
"""
import json
import re

import angka
import gemini
import hook


def _diag():
    """Batas kalimat dari diagnosa views otomatis (pipeline/diagnosa.py); bawaan 8 dan 12 kata."""
    import os
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "diagnosa.json")
    try:
        d = json.load(open(f))
        return int(d.get("kalimat1_maks_kata", 8)), int(d.get("kalimat_maks_kata", 12))
    except (OSError, ValueError):
        return 8, 12


_K1, _KN = _diag()
K1, KN = _K1, _KN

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
ISTILAH_GANTI = {"wajar model": "harga wajar", "harga wajar model": "harga wajar", "harga wajar valu.id": "harga wajar",
                 "wajar valu.id": "harga wajar", "harga wajar valu titik i de": "harga wajar", "wajar band": "rata-rata pasar 5 tahun",
                 "wajar riwayat 5 tahun": "rata-rata pasar 5 tahun ke belakang"}
# perumpamaan barang sehari-hari di pembuka (pemilik 13 Des 2026 20:18: "lihat harga wajar biar bisa dijual kembali"); beli/jual SAHAM tetap dilarang
BOLEH_SAHAM = [r"(di|men)?jual kembali", r"(mem|di)?beli (motor|mobil|rumah|tanah|hp|ponsel|sepeda|barang|laptop|emas perhiasan)( bekas| second)?",
               r"(men|di)?jual (motor|mobil|rumah|tanah|hp|ponsel|sepeda|barang|laptop)( bekas| second)?"]
LABEL_BERITA = ["kabar baik", "kabar buruk", "berita baik", "berita buruk"]
LABEL_KARTU = ["lolos cek", "level biasa", "laba normal ("]  # label kartu yang tidak boleh dibacakan apa adanya ("0,75x" diganti otomatis "0,75 kali")
LARANG_SAHAM = ["beli", "jual", "murah", "mahal", "rekomendasi", "undervalued", "overvalued", "target harga", "saatnya", "borong"]


def prompt(bahan, gaya, playbook=""):
    K1, KN = min(_K1, bahan.get("kata1", _K1)), min(_KN, bahan.get("kata_maks", _KN))  # batas per segmen (aturan.py) tidak melebihi diagnosa
    rencana = [{"adegan": i + 1, "template": a["tpl"], "jumlah_kalimat": a["n"], "arahan": a["arah"]} for i, a in enumerate(bahan["adegan"])]
    return f"""Kamu penulis naskah Reels Instagram keuangan pribadi berbahasa Indonesia untuk akun edukasi tanpa wajah.
Gaya: santai, energik, seperti teman yang jago keuangan bercerita. Pakai "kamu". Kalimat pendek, mudah diucapkan, enak didengar.
Penonton: semua kalangan Indonesia (pekerja muda sampai orang tua). Tujuan: penonton bertahan sampai akhir, menyimpan, membagikan,
dan berkomentar. Tiru struktur Reels keuangan yang viral: pembuka yang bikin penasaran atau sedikit mengejutkan, "open loop"
(janji jawaban), jawaban jelas sebelum detik ke-10, lalu satu insight yang layak disimpan.
Bahasa ENTENG untuk di-scroll (pemilik 12 Des 2026: jangan seperti kuliah ekonomi): seperti ngobrol dengan teman, satu ide per
kalimat, pakai contoh sehari-hari (gaji, jajan, cicilan, saldo e-wallet). Hindari istilah teknis; kalau terpaksa, langsung pakai
padanan sehari-hari. Jangan menumpuk angka: maksimal satu angka per kalimat, sebut angka bulat seperti di FAKTA dengan kata
"sekitar" bila itu hasil pembulatan.
Ilmunya tetap berbobot: tiap reel harus meninggalkan satu insight yang berguna dan bisa langsung dipraktikkan.

TOPIK: {bahan['judul']}
FAKTA (satu-satunya sumber angka; tulis angka PERSIS seperti di sini, boleh versi singkat yang juga ada di sini):
{json.dumps(bahan['fakta'], ensure_ascii=False, indent=1)}

GAYA HOOK: {GAYA_HOOK[gaya]} (Bila arahan adegan 1 menentukan kalimat pembuka atau premis, ikuti arahan itu, bukan gaya hook ini.)
{hook.blok(gaya=gaya)}

PEMBAWAAN SINEMATIK (standar pemilik 12 Des 2026: draf "nabung sejak lahir"): video menampilkan gambar realistis per adegan.
Bertutur seperti narator film pendek yang hangat: ajak penonton membayangkan satu orang atau satu tempat ("Coba bayangkan...",
"Sekarang lihat..."), bangun suasana dengan detail kecil yang bisa dirasakan (suara celengan, struk belanja, antrean SPBU),
lalu masuk ke angka. Alur seperti cerita: awal yang memancing rasa ingin tahu, tengah yang menanjak, belokan, akhir yang hangat
dan meninggalkan satu kalimat yang layak disimpan. Bahasa sehari-hari yang enak didengar, bukan bahasa laporan.
{('NADA: ' + bahan['nada']) if bahan.get('nada') else ''}
Kalimat pertama maksimal {K1} kata dan harus membuat penasaran dalam 1 detik.

STRUKTUR WAJIB (4 langkah retensi, bahan belajar pemilik 11 Des 2026; ikuti rencana adegan, jangan menambah angka):
1. STAKES: dalam 3 detik pertama jelas siapa/apa yang dipertaruhkan (uang, waktu, atau tenggat) dan kenapa penting.
2. PERTANYAAN BESAR: satu pertanyaan yang terasa dekat dengan penonton dan baru terjawab di akhir; buat penonton peduli dan penasaran.
3. BELOKAN: biarkan penonton menebak satu arah, lalu tunjukkan fakta yang tidak terduga atau kontras dengan tebakan itu.
4. RE-HOOK: kira-kira tiap 20-25 detik (tiap ~{REHOOK_KATA} kata narasi) buka alasan baru untuk terus menonton dengan kalimat
   pembuka loop seperti "Tapi ternyata...", "Masalahnya belum selesai...", "Nah, bagian ini yang sering kelewat...".

STRUKTUR CORONG (bawaan SEMUA kategori sejak 13 Des 2026, belajar dari reel BUVA; berlaku sampai pemilik merevisi kategori itu):
- Satu pertanyaan utama di hook. Semua adegan sesudahnya adalah langkah yang menjawab pertanyaan itu, mengerucut ke SATU angka atau
  kesimpulan inti yang langsung ditangkap penonton.
- Tiap adegan: satu angka utama dan satu perumpamaan sehari-hari. Fakta pendukung hanya yang menjelaskan kesimpulan inti; sisanya lewati.
- Bila ada dua angka yang terkesan bertentangan, utamakan angka inti dan jelaskan yang lain sebagai pembanding singkat, atau lewati.
- Penutup menjawab pertanyaan hook dengan jelas dalam satu kalimat, baru ajakan komentar. Bahasa ringan, langsung ke inti.

DAGING, BUKAN NORMATIF (pemilik 17 Des 2026: konten terlalu sering berakhir di nasihat umum yang semua orang sudah tahu):
- Penonton sasaran: orang yang sudah paham dasar. Jangan ajari hal pemula (sisihkan tabungan, punya dana darurat, diversifikasi,
  jangan taruh telur di satu keranjang, investasi jangka panjang, kenali profil risiko, jangan FOMO, kelola keuangan dengan bijak).
- Tiap naskah wajib punya SATU fakta yang berlawanan dengan intuisi atau jarang diketahui (mekanisme, aturan, angka mengejutkan) yang
  diambil dari FAKTA, lalu dijelaskan sebab-akibatnya dengan bahasa simpel ("kenapa X, padahal Y").
- Penutup = implikasi atau temuan yang membuat penonton berpikir ulang (sudut pandang analis), BUKAN nasihat atau tips umum.
- Istilah lanjutan (yield, CAGR, bunga riil, volatility drag, window dressing, burden sharing, crowding out, dll.) boleh dipakai bila
  langsung diterjemahkan dengan satu perumpamaan sehari-hari.

RENCANA ADEGAN (ikuti jumlah kalimat per adegan dengan tepat):
{json.dumps(rencana, ensure_ascii=False, indent=1)}

ATURAN KALIMAT:
- Tiap kalimat 3 sampai {KN} kata, maksimal 65 karakter, satu ide, tata bahasa wajar seperti diucapkan orang Indonesia sehari-hari.
  Contoh pembuka yang baik: "Fajar jajan online **Rp30 ribu** tiap hari." Contoh buruk: "Jajan online Rp30 ribu Fajar kecil tapi membengkak."
- Hindari kata yang mudah salah dengar saat diucapkan cepat; pilih kata sederhana.
- Tandai 1 sampai 3 kata kunci per kalimat dengan **tebal** (misalnya angka penting).
- Angka hanya dari FAKTA. Jangan membuat angka, persen, tahun, atau nominal baru. Bilangan kecil 1 sampai 12 untuk urutan boleh.
- Tulis angka dengan format Indonesia seperti di FAKTA (Rp8.124.000, Rp2,1 juta, 16,7 tahun, 6%).
- Dilarang menyebut merek, aplikasi, situs, link, atau "link di bio". Dilarang menjanjikan hasil.
- Jangan pakai emoji di kalimat.
BAHASA MANUSIA (hindari pola khas tulisan AI; ini menambah, tidak mengganti aturan di atas):
- Sampaikan fakta langsung. Jangan pola "bukan X, tapi Y" atau "tidak hanya X, tapi juga Y" lebih dari sekali per naskah.
- Jangan pepatah yang terdengar dalam tapi kosong, jangan kalimat penutup dramatis satu-dua kata, jangan tiga hal berderet
  hanya demi irama.
- Jangan mulai kalimat berturut-turut dengan kata yang sama. Jangan menumpuk penguat ("sangat", "benar-benar", "luar biasa").
- Jangan kata klise AI: krusial, esensial, menyelami, lanskap, di era, mari kita, perlu diingat, pada akhirnya, menariknya,
  tak dapat dipungkiri. Jangan bahasa jualan. Jangan "para ahli bilang" tanpa nama sumber dari FAKTA.
- Tebal hanya untuk angka atau kata kunci, bukan hiasan.
- Pembuka loop dan "Coba bayangkan" dari aturan di atas tetap dipakai; itu bukan pola AI.
BERCERITA, BUKAN MEMBACA KARTU (pemilik 13 Des 2026, evaluasi reel AADI):
- Rencanakan naskah sebagai satu cerita utuh: HOOK (adegan 1: satu pertanyaan atau kejutan yang membuat penasaran), ISI (tiap adegan
  menjawab sebagian dan memancing adegan berikutnya, sebab-akibat jelas), PENUTUP (kesimpulan satu kalimat yang menjawab hook, lalu ajakan).
- Kalimat pertama tiap adegan menyambung dari adegan sebelumnya ("Nah, laba sebesar itu ternyata...", "Uang masuknya pun..."), bukan mulai baru.
- Kalimat lengkap dengan subjek, predikat, dan imbuhan yang benar (me-, ber-, di-, ter-, -kan, -nya), seperti orang Indonesia bercerita.
  Contoh buruk: "Laba level biasa." Contoh baik: "Labanya sekarang berada di level biasa, tidak sedang di puncak."
- JANGAN menyalin label kartu atau data apa adanya ("level biasa", "lolos cek", "0,75x laba normal", "kas operasi 1,1x laba bersih");
  terjemahkan jadi arti dan akibatnya bagi perusahaan dan pemegang saham. Angkanya boleh tetap disebut ("0,75 kali"), tapi dibungkus
  penjelasan: "laba tahun ini sekitar 0,75 kali laba normalnya, jadi bisnisnya sedang tidak di puncak".
ISTILAH TERKUNCI (jangan diganti padanan yang mengubah makna): "harga wajar" (hitungan valu.id; JANGAN sebut "wajar model"),
"rata-rata pasar menilai 5 tahun ke belakang" (untuk angka wajar band/riwayat 5 tahun; JANGAN sebut "wajar band" atau "wajar riwayat"),
"laba normal", nama sumber data. JANGAN memakai kata "kartu" di narasi (sebut "harga wajar" atau "datanya").
Boleh disederhanakan hanya bila maknanya tetap sama.
{('VARIASI: video ini harus terasa beda dari video bedah saham sebelumnya. JANGAN mengulang kalimat, perumpamaan, atau pola pembuka '
  'dan penutup berikut (maksud penyampaian tetap sama, susunan kata dan contoh harus baru):' + chr(10) + chr(10).join('- ' + x for x in bahan['hindari_kalimat'][-60:])) if bahan.get('hindari_kalimat') else ''}
{bahan.get('aturan_segmen', '')}
{('CATATAN DARI DATA PERFORMA SEBELUMNYA:' + chr(10) + playbook) if playbook else ''}

CAPTION: 2 sampai 4 baris pendek (boleh 1 sampai 2 emoji), baris terakhir pertanyaan ajakan komentar, lalu hashtag:
{' '.join(bahan['hashtag'])}. Tanpa disclaimer, catatan sumber data, atau "bukan rekomendasi" (pemilik 13 Des 2026). Angka di caption juga hanya dari FAKTA.

JUDUL COVER: 3 sampai 6 kata, bikin penasaran, satu kata kunci boleh **tebal**, angka hanya dari FAKTA.

Jawab JSON saja: {{"adegan": [["kalimat 1", "kalimat 2"], ...], "caption": "...", "judul_cover": "...", "pola_hook": "P.."}}"""


def izin(bahan):
    z = set()
    for v in bahan["fakta"].values():
        z.update(angka.angka_dalam(str(v)))
    for a in bahan["adegan"]:
        z.update(angka.angka_dalam(json.dumps(a["data"], ensure_ascii=False)))
    z.update({2025.0, 2026.0, 2027.0, 15.0, 30.0, 50.0, 20.0, 100.0})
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
    ketat = bahan["topik"] in ("harga_wajar", "bedah_kilat")
    rencana_n = sum(a["n"] for a in bahan["adegan"])
    if not ketat and isinstance(ad, list) and all(isinstance(ks, list) for ks in ad) and sum(len(ks) for ks in ad) > rencana_n + 2:
        salah.append(f"total kalimat maksimal {rencana_n + 2}")
    for i, (a, ks) in enumerate(zip(bahan["adegan"], ad)):
        if not isinstance(ks, list) or (len(ks) != a["n"] if ketat else not (1 <= len(ks) <= a["n"] + 1)):
            salah.append(f"adegan {i + 1} harus tepat {a['n']} kalimat")
            continue
        for k in ks:
            polos = k.replace("**", "")
            uji = polos
            for w in BOLEH_SAHAM:
                uji = re.sub(w, " ", uji, flags=re.I)
            if len(polos) > 70 or len(polos.split()) < 2:
                salah.append(f"kalimat terlalu panjang/pendek: {polos!r}")
            if k.count("**") % 2:
                salah.append(f"tanda ** tidak berpasangan: {k!r}")
            if bahan["topik"] in ("harga_wajar", "bedah_kilat") and re.search(r"(?<![\w])kartu", polos.lower()):
                salah.append(f"istilah: jangan sebut 'kartu', sebut harga wajar atau datanya: {polos!r}")
            if any(re.search(r"(?<![\w])" + re.escape(w), uji.lower()) for w in larang):
                salah.append(f"kata terlarang di: {polos!r}")
            if re.search(r"[\U0001F300-\U0001FAFF]", polos):
                salah.append(f"emoji di kalimat: {polos!r}")
            for v in angka.angka_sah(polos, z):
                salah.append(f"angka {angka.num(v, 2)} tidak ada di FAKTA: {polos!r}")
    if ad and ad[0] and len(ad[0][0].replace("**", "").split()) > K1 + 1:
        salah.append(f"kalimat pertama lebih dari {K1} kata")
    salah += cek_rehook(ad)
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
    if any(w in cap.lower() for w in ("link", "bio", "aplikasi")):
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


def tulis(bahan, gaya, playbook="", coba=4):
    p = prompt(bahan, gaya, playbook); catatan = []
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
            return h
        print("naskah ditolak:", catatan[:5], flush=True)
    raise RuntimeError("naskah gagal validasi: " + "; ".join(catatan[:5]))
