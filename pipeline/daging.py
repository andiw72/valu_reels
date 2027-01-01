"""Topik "daging": mekanisme keuangan tingkat lanjut, dijelaskan simpel (pemilik 17 Des 2026 16:44).

Keluhan pemilik: konten berbeda kategori tapi ujungnya selalu nasihat normatif (diversifikasi, dana darurat, aset aman) yang sudah
diketahui semua orang. Topik di sini masing-masing membawa SATU fakta yang berlawanan dengan intuisi, dibuktikan dengan angka.

Sumber angka (aturan AGENTS.md: tidak ada angka karangan AI):
- rumus matematika di kode ini (volatility drag, rata-rata semu, biaya, urutan return, yield dividen);
- aturan resmi yang dikutip di `sumber` (caption): SEOJK 19/SEOJK.06/2025 (batas bunga pinjaman daring), UU PPh jo. UU HPP + PMK 18/2021
  (dividen 10% final / dikecualikan bila diinvestasikan 3 tahun pajak), PMK 212/2018 (PPh final bunga deposito 20%);
  diperiksa 17 Des 2026;
- data pasar publik yang diambil kode saat produksi (Yahoo Finance ^JKSE untuk Desember).
Nominal contoh (Rp100 juta, harga Rp2.000, dst.) adalah ilustrasi hitungan, ditulis sebagai contoh.
"""
import math

from angka import pct, rp, rp_label, rp_singkat

HASHTAG = ["#keuanganpribadi", "#investasi", "#valuid"]


def _cta(tanya, ketik):
    return {"tpl": "cta", "data": {"tanya": tanya, "ketik": ketik}, "n": 1,
            "arah": f"Ajak penonton menjawab di komentar: '{tanya}'. Satu kalimat pendek, sebut 'tulis di komen'.", "warna": "hijau"}


def _p(v, d=0):
    return pct(v, d)


# ------------------------------------------------------------------ 1. volatility drag
def volatility_drag(rng):
    m = rng.choice([100e6, 50e6, 10e6]); t, n = rng.choice([(0.5, 0.5), (0.3, 0.3), (0.4, 0.4), (0.2, 0.2)])
    turun = m * (1 - t); akhir = turun * (1 + n); rugi = m - akhir; perlu = t / (1 - t)
    rows = [{"label": "Awal", "nilai": m, "teks": rp_label(m), "warna": "biru"},
            {"label": f"Turun {_p(t * 100)}", "nilai": turun, "teks": rp_label(turun), "warna": "merah"},
            {"label": f"Naik {_p(n * 100)}", "nilai": akhir, "teks": rp_label(akhir), "warna": "emas", "sorot": True}]
    return {
        "topik": "volatility_drag", "judul": f"Turun {_p(t * 100)}, naik {_p(n * 100)}, kok rugi?",
        "_angka": {"m": m, "turun": turun, "akhir": akhir, "t": t, "n": n, "perlu": perlu},
        "fakta": {"modal_contoh": rp(m), "turun": _p(t * 100), "setelah_turun": rp(turun), "naik": _p(n * 100), "akhir": rp(akhir),
                  "rugi": rp(rugi), "naik_yang_dibutuhkan_untuk_balik_modal": _p(perlu * 100),
                  "rumus": "nilai akhir = modal x (1 - turun) x (1 + naik)"},
        "penjelasan": {"inti": "Turun lalu naik dengan persen yang sama tidak mengembalikan uangmu.",
                       "dugaan": f"Turun {_p(t * 100)} lalu naik {_p(n * 100)} berarti impas.",
                       "contoh": f"{rp(m)} turun {_p(t * 100)} jadi {rp(turun)}, lalu naik {_p(n * 100)} jadi {rp(akhir)}.",
                       "sebab": f"Persen naiknya dihitung dari uang yang sudah mengecil ({rp(turun)}), jadi tambahannya lebih kecil daripada yang tadi hilang. Untuk balik modal butuh naik {_p(perlu * 100)}.",
                       "arti": "Makin dalam jatuhnya, makin tidak seimbang kenaikan yang dibutuhkan untuk pulih."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"turun {_p(t * 100)} lalu naik {_p(n * 100)}", "big": rp(akhir), "sub": f"modal awal {rp_singkat(m)}"},
             "n": 2, "warna": "emas", "arah": "Kalimat 1: kejutan, harga turun lalu naik dengan persen yang sama tapi uangnya tidak kembali. Kalimat 2: pertanyaan kenapa."},
            {"tpl": "banding", "data": {"judul": "contoh hitungan", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Urutkan: modal awal, setelah turun, setelah naik. Sebut nominalnya. Tekankan rugi bersihnya."},
            {"tpl": "angka", "data": {"label": "naik yang dibutuhkan untuk balik modal", "nilai": perlu * 100, "teks": _p(perlu * 100), "fmt": "num"},
             "n": 3, "warna": "merah", "arah": ("Mekanismenya: persen naik dihitung dari angka yang sudah kecil. Turun sekian persen butuh naik jauh lebih besar "
                                                 "untuk balik modal. Sebut angkanya. Ini disebut volatility drag.")},
            {"tpl": "daftar", "data": {"judul": "artinya", "items": [{"t": "Rata-rata persen menipu"}, {"t": "Naik-turun liar memakan hasil"},
                                                                    {"t": "Yang dihitung hasil majemuk"}]},
             "n": 3, "warna": "emas", "arah": ("Implikasi tingkat lanjut, bukan nasihat: produk yang naik-turun liar bisa rata-ratanya positif tapi hasil "
                                               "nyatanya negatif; investor profesional menilai hasil majemuk, bukan rata-rata. Tanpa angka baru.")},
            _cta("Pernah lihat saham balik ke harga awal tapi kamu tetap rugi?", "pernah"),
        ],
        "hashtag": ["#volatilitas", "#saham"] + HASHTAG,
    }


# ------------------------------------------------------------------ 2. rata-rata semu (aritmetika vs majemuk)
def rata_rata_semu(rng):
    """Naskah tetap tulisan tangan (revisi pemilik 23 Des 2026: versi lama melempar angka tanpa menjelaskan sebabnya)."""
    m, x, a, b, y = 100e6, 160e6, 60, 40, 96e6
    hook = [{"label": "Modal awal", "nilai": m, "teks": rp_label(m), "warna": "biru"},
            {"label": "Naik 60%", "nilai": x, "teks": rp_label(x), "warna": "hijau"},
            {"label": "Lalu turun 40%", "nilai": y, "teks": "jadi berapa?", "warna": "emas", "sorot": True}]
    potong = [{"label": "Sebelum turun", "nilai": x, "teks": rp_label(x), "warna": "hijau"},
              {"label": "Hilang 40%", "nilai": x - y, "teks": "-" + rp_label(x - y), "warna": "merah"},
              {"label": "Sisa uangmu", "nilai": y, "teks": rp_label(y), "warna": "emas", "sorot": True}]
    return {
        "topik": "rata_rata_semu", "judul": "Untung rata-rata 10%, uangnya malah berkurang",
        "fakta": {"modal_contoh": rp(m), "tahun_1": "naik 60%", "setelah_tahun_1": rp(x), "untung_tahun_1": rp(x - m), "tahun_2": "turun 40%",
                  "hilang_tahun_2": rp(x - y), "akhir": rp(y), "rata_rata_return": "10% per tahun (60 dikurangi 40, dibagi dua)", "tebakan": "naik 50% lalu turun 50%"},
        "penjelasan": {
            "inti": "Rata-rata untung 10% setahun bisa berarti uangmu berkurang, jadi yang ditanya hasil akhirnya, bukan rata-ratanya.",
            "dugaan": "Naik 60% lalu turun 40% pasti masih untung, karena naiknya lebih besar.",
            "contoh": f"{rp(m)} naik 60% jadi {rp(x)}, lalu turun 40% jadi {rp(y)}.",
            "sebab": f"40% itu dipotong dari {rp(x)}, bukan dari modal awal, jadi yang hilang {rp(x - y)}, lebih besar dari untung tahun pertama {rp(x - m)}. "
                     "Rata-rata hanya menghitung persennya, tidak melihat persen itu dari uang sebesar apa.",
            "arti": "Klaim rata-rata untung belum menjawab apa-apa sebelum tahu uang di awal sekarang jadi berapa."},
        "naskah_tetap": {
            "alur": "tabrakan",
            "adegan": [
                ["Investasi ini untung rata-rata **10%** setahun.", "Anehnya, uang yang kamu titipkan malah **berkurang**. Kok bisa?"],
                ["Misalnya kamu taruh **Rp100.000.000**.", "Tahun pertama naik **60%**, jadi **Rp160.000.000**.",
                 "Tahun kedua turun **40%**. Kelihatannya masih untung, kan, karena naiknya lebih besar?"],
                ["Tapi 40% itu dipotong dari uang yang sudah jadi **Rp160.000.000**, bukan dari modal awalmu.",
                 "Jadi yang hilang **Rp64.000.000**, padahal untungmu tahun pertama cuma **Rp60.000.000**.",
                 "Makanya uangmu sekarang tinggal **Rp96.000.000**."],
                ["Terus, **10%** tadi dari mana? Dari 60 dikurangi 40, lalu dibagi dua tahun.",
                 "Hitungannya benar, tapi cuma melihat **persennya**, bukan **uangnya**.",
                 "Jadi kalau ada yang pamer rata-rata untung, tanya saja: uang di awal, sekarang **jadi berapa**?"],
                ["Sekarang coba tebak: naik **50%** lalu turun **50%**, balik modal nggak? **Tulis di komen**."]],
            "caption": "Untung rata-rata 10% setahun, tapi uangnya malah berkurang 😅\nKuncinya: persen turun dihitung dari uang yang sudah membesar.\n"
                       "Naik 50% lalu turun 50%, balik modal nggak?\n\n#return #reksadana #keuanganpribadi #investasi #valuid",
            "judul_cover": "Untung 10%, uang kok **berkurang**?"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "untung rata-rata", "big": "+10%", "sub": "tapi uangnya berkurang"}, "n": 2, "warna": "emas",
             "arah": "Investasi yang rata-rata untung, tapi uangnya berkurang. Lalu tanya kok bisa."},
            {"tpl": "banding", "data": {"judul": "perjalanan uangmu", "rows": hook}, "n": 3, "warna": "emas", "arah": "Modal, naik, lalu turun. Hasil akhirnya belum disebut."},
            {"tpl": "banding", "data": {"judul": "40% dari yang mana?", "rows": potong}, "n": 3, "warna": "merah",
             "arah": "Potongan 40% dihitung dari uang yang sudah membesar, jadi lebih besar dari untung tahun pertama."},
            {"tpl": "daftar", "data": {"judul": "dua cara melihat", "ikon": "nomor", "items": [{"t": "Rata-rata: (60 - 40) / 2 = 10%"}, {"t": "Uang: Rp100 jt jadi Rp96 jt"},
                                                                                             {"t": "Tanya: jadi berapa?"}]},
             "n": 3, "warna": "emas", "arah": "Dari mana 10% berasal, kenapa menyesatkan, dan satu pertanyaan untuk membongkarnya."},
            _cta("Naik 50% lalu turun 50%, balik modal nggak?", "balik / nggak"),
        ],
        "hashtag": ["#return", "#reksadana"] + HASHTAG,
    }


def investor_rugi(rng):
    """Selisih hasil dana dan hasil investor (dollar-weighted). Fakta: WSJ 31 Des 2009 memakai data Morningstar (CGM Focus Fund): +18% per tahun
    10 tahun, investor tipikal -11% per tahun (sampai 30 Nov 2009), +80% di 2007, arus masuk US$2,6 miliar di 2008, -48% di 2008.
    Pengganti rata_rata_semu (pemilik 24 Des 2026: idenya terlalu biasa). Contoh rupiah = hitungan sendiri: 118 juta x 48% = 56,64 juta."""
    naik = [{"label": "2007", "nilai": 80, "teks": "+80%", "warna": "hijau"}, {"label": "Uang baru masuk", "nilai": 260, "teks": "$2,6 miliar", "warna": "emas"},
            {"label": "2008", "nilai": 48, "teks": "-48%", "warna": "merah", "sorot": True}]
    contoh = [{"label": "Untung dari Rp10 jt", "nilai": 8e6, "teks": "Rp8 jt", "warna": "hijau"},
              {"label": "Rugi dari Rp118 jt", "nilai": 57e6, "teks": "Rp57 jt", "warna": "merah", "sorot": True}]
    return {
        "topik": "investor_rugi", "judul": "Reksa dana terbaik satu dekade, investornya malah rugi",
        "fakta": {"periode": "2000 sampai 2009", "hasil_reksa_dana": "18% per tahun selama 10 tahun, reksa dana saham terbaik di Amerika", "hasil_rata_rata_investor": "rugi 11% per tahun", "tahun_2007": "naik 80%",
                  "uang_masuk_tahun_berikutnya": "2,6 miliar dolar", "tahun_2008": "turun 48%", "contoh_awal": "Rp10.000.000 naik 80%, untung Rp8.000.000",
                  "contoh_tambah": "Rp100.000.000", "contoh_rugi": "sekitar Rp57.000.000 (48% dari Rp118.000.000)"},
        "penjelasan": {
            "inti": "Reksa dana terbaik pun bisa membuat investornya rugi, karena kebanyakan uang baru masuk sesudah harganya naik tinggi.",
            "dugaan": "Kalau reksa dananya untung 18% setahun, investornya pasti ikut untung.",
            "contoh": "Tahun 2007 naik 80%. Investor ramai masuk 2,6 miliar dolar di tahun berikutnya. Tahun itu juga dananya turun 48%.",
            "sebab": "Kenaikan 80% dinikmati uang yang sedikit, penurunan 48% menimpa uang yang jauh lebih banyak. Untung Rp10.000.000 naik 80% cuma Rp8.000.000, "
                     "rugi 48% dari Rp118.000.000 sekitar Rp57.000.000.",
            "arti": "Hasil di brosur adalah hasil reksa dananya. Hasil di kantong ditentukan kapan uangmu masuk."},
        "naskah_tetap": {
            "alur": "tabrakan",
            "adegan": [
                ["Reksa dana ini untung **18%** setahun, terbaik di Amerika selama satu dekade.", "Anehnya, rata-rata investornya malah **rugi 11%** setahun. Kok bisa?"],
                ["Tahun **2007**, reksa dana ini melonjak **80%**.", "Beritanya di mana-mana, lalu investor ramai-ramai memasukkan **2,6 miliar dolar**.",
                 "Tapi di tahun mereka masuk itu, harganya malah anjlok **48%**.", "Jadi uang yang baru masuk tidak menikmati naiknya, cuma kebagian **jatuhnya**."],
                ["Bayangkan kamu punya **Rp10.000.000**, naik 80%, untungnya **Rp8.000.000**.",
                 "Karena percaya diri, kamu tambah **Rp100.000.000**. Lalu turun 48%, hilang sekitar **Rp57.000.000**.",
                 "Persen naiknya lebih besar, tapi waktu turun, uangmu sudah **jauh lebih banyak**."],
                ["Jadi ada dua angka: hasil **reksa dananya**, dan hasil **uang investornya**.", "Yang dipamerkan biasanya angka yang **pertama**.",
                 "Isi kantongmu ditentukan yang kedua, yaitu **kapan** uangmu masuk."],
                ["Kamu pernah beli sesuatu justru setelah **naiknya tinggi**? **Tulis di komen**."]],
            "caption": "Reksa dana terbaik di Amerika satu dekade, tapi rata-rata investornya rugi 🎢\nNamanya CGM Focus, 2000 sampai 2009.\n"
                       "Kamu pernah beli justru setelah naiknya tinggi?\n\n#reksadana #investasi #saham #keuanganpribadi #valuid",
            "judul_cover": "Dana terbaik, investornya **rugi**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "reksa dananya", "big": "+18%", "sub": "investornya: rugi 11%"}, "n": 2, "warna": "hijau", "s3d": {"suasana": "kota", "bentuk": "dua_arah"},
             "arah": "Reksa dana terbaik satu dekade, tapi rata-rata investornya rugi. Tanya kok bisa."},
            {"tpl": "banding", "data": {"judul": "uang masuk di puncak", "rows": naik}, "n": 4, "warna": "merah", "s3d": {"suasana": "bursa", "bentuk": "kereta", "bahan": "uang", "kamera": 2},
             "arah": "Naik 80%, uang baru ramai masuk, lalu anjlok 48%."},
            {"tpl": "banding", "data": {"judul": "80% lawan 48%", "rows": contoh}, "n": 3, "warna": "merah", "s3d": {"suasana": "brankas", "bentuk": "timbangan", "bahan": "uang"},
             "arah": "Untung dari uang sedikit lawan rugi dari uang banyak."},
            {"tpl": "daftar", "data": {"judul": "dua angka yang beda", "ikon": "nomor", "items": [{"t": "Hasil reksa dananya: +18%"}, {"t": "Yang dipamerkan: angka pertama"},
                                                                                                {"t": "Isi kantongmu: kapan uangmu masuk"}]},
             "n": 3, "warna": "emas", "s3d": {"suasana": "pilar"}, "arah": "Beda hasil dana dan hasil uang investornya."},
            _cta("Pernah beli setelah naiknya tinggi?", "pernah / nggak"),
        ],
        "hashtag": ["#reksadana", "#saham"] + HASHTAG,
    }


# ------------------------------------------------------------------ 3. biaya kecil jangka panjang
def biaya_kecil(rng):
    m = rng.choice([100e6, 50e6]); r = rng.choice([0.08, 0.10]); th = rng.choice([20, 25, 30]); f1, f2 = rng.choice([(0.005, 0.02), (0.003, 0.025)])
    a1 = m * (1 + r - f1) ** th; a2 = m * (1 + r - f2) ** th; hilang = a1 - a2; porsi = hilang / a1 * 100
    rows = [{"label": f"Biaya {_p(f1 * 100, 1)}/thn", "nilai": a1, "teks": rp_label(a1), "warna": "hijau"},
            {"label": f"Biaya {_p(f2 * 100, 1)}/thn", "nilai": a2, "teks": rp_label(a2), "warna": "merah", "sorot": True}]
    return {
        "topik": "biaya_kecil", "judul": f"Selisih biaya {_p((f2 - f1) * 100, 1)} = {rp_singkat(hilang)}",
        "_angka": {"m": m, "r": r, "th": th, "f1": f1, "f2": f2},
        "fakta": {"modal_contoh": rp(m), "hasil_contoh_per_tahun": _p(r * 100), "tahun": f"{th} tahun", "biaya_rendah": _p(f1 * 100, 1),
                  "biaya_tinggi": _p(f2 * 100, 1), "akhir_biaya_rendah": rp(a1), "akhir_biaya_tinggi": rp(a2), "selisih": rp(hilang),
                  "porsi_hilang": _p(porsi)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"beda biaya cuma {_p((f2 - f1) * 100, 1)}", "big": rp_singkat(hilang), "sub": f"hilang dalam {th} tahun"},
             "n": 2, "warna": "merah", "arah": "Kalimat 1: beda biaya tahunan yang terdengar sepele. Kalimat 2: ternyata memakan sebesar ini."},
            {"tpl": "banding", "data": {"judul": f"{rp_singkat(m)} selama {th} tahun", "rows": rows}, "n": 3, "warna": "merah",
             "arah": "Bandingkan saldo akhir dua produk dengan hasil kotor sama, beda biaya saja. Sebut nominalnya."},
            {"tpl": "angka", "data": {"label": "porsi hasil yang hilang", "nilai": porsi, "teks": _p(porsi), "fmt": "num"}, "n": 3, "warna": "merah",
             "arah": "Mekanismenya: biaya dipotong dari saldo setiap tahun, jadi biaya ikut berbunga majemuk melawanmu. Sebut porsinya."},
            {"tpl": "daftar", "data": {"judul": "biaya yang sering tak terlihat", "items": [{"t": "Biaya pengelolaan tahunan"}, {"t": "Selisih harga beli-jual"},
                                                                                         {"t": "Biaya keluar sebelum waktunya"}]},
             "n": 3, "warna": "emas", "arah": "Sebut tiga jenis biaya yang jarang dibaca orang, satu per poin, tanpa angka baru dan tanpa menyebut merek."},
            _cta("Kamu tahu biaya tahunan produk investasimu?", "belum"),
        ],
        "hashtag": ["#reksadana", "#biayainvestasi"] + HASHTAG,
    }


# ------------------------------------------------------------------ 4. jebakan dividen tinggi
def jebakan_dividen(rng):
    d = rng.choice([100, 150, 200]); h0 = d * rng.choice([20, 25]); h1 = h0 / 2
    y0 = d / h0 * 100; y1 = d / h1 * 100
    rows = [{"label": f"Harga {rp(h0)}", "nilai": y0, "teks": _p(y0), "warna": "biru"},
            {"label": f"Harga {rp(h1)}", "nilai": y1, "teks": _p(y1), "warna": "emas", "sorot": True}]
    return {
        "topik": "jebakan_dividen", "judul": f"Dividen yield {_p(y1)}? Hati-hati",
        "fakta": {"dividen_contoh_per_saham": rp(d), "harga_awal": rp(h0), "yield_awal": _p(y0), "harga_setelah_turun": rp(h1), "yield_baru": _p(y1),
                  "rumus": "dividend yield = dividen per saham / harga saham"},
        "penjelasan": {"inti": "Dividend yield bisa naik bukan karena dividennya besar, tapi karena harga sahamnya jatuh.",
                       "dugaan": "Yield tinggi berarti perusahaannya royal membagi uang.",
                       "contoh": f"Saham harga {rp(h0)} membagi dividen {rp(d)}, yield {_p(y0)}. Harganya jatuh ke {rp(h1)}, dividen di hitungan tetap {rp(d)}, yield jadi {_p(y1)}.",
                       "sebab": "Yield adalah dividen dibagi harga saham. Dividen yang dipakai dividen tahun lalu, jadi saat harga jatuh pembaginya mengecil dan yield membesar sendiri. Harga sering jatuh karena pasar memperkirakan laba turun, padahal dividen dibayar dari laba.",
                       "arti": "Yield yang mendadak tinggi adalah pertanyaan soal laba tahun ini, bukan jawaban."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "dividend yield", "big": _p(y1), "sub": "kenapa bisa setinggi ini?"}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: ada saham dengan dividend yield sangat tinggi. Kalimat 2: pertanyaan, dari mana angka itu datang?"},
            {"tpl": "banding", "data": {"judul": f"dividen sama, {rp(d)} per saham", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Rumusnya dividen dibagi harga. Dividen tidak berubah, harganya yang jatuh setengah, yield jadi dua kali lipat. Sebut angkanya."},
            {"tpl": "daftar", "data": {"judul": "kenapa bisa setinggi itu", "items": [{"t": "Yield naik karena harga jatuh"}, {"t": "Dividen tahun lalu, bukan janji"},
                                                                       {"t": "Dividen dibayar dari laba"}]},
             "n": 3, "warna": "merah", "arah": ("Mekanisme: yield memakai dividen tahun lalu, padahal pasar menjatuhkan harga karena memperkirakan laba turun. "
                                                 "Dividen dibayar dari laba, jadi laba yang turun bisa membuat dividen berikutnya ikut turun. Tanpa angka baru.")},
            {"tpl": "angka", "data": {"label": "yang dicek analis", "nilai": y1, "teks": "Laba vs dividen", "fmt": "num"}, "n": 2, "warna": "emas",
             "arah": "Yang dicek: apakah laba tahun ini masih cukup membayar dividen sebesar itu. Implikasi, bukan nasihat beli/jual."},
            _cta("Pernah tergiur dividen yield tinggi?", "pernah"),
        ],
        "hashtag": ["#dividen", "#saham"] + HASHTAG,
    }


# ------------------------------------------------------------------ 5. dividen bisa 0% pajak
def pajak_dividen(rng):
    dv = rng.choice([5e6, 10e6, 50e6]); p = dv * 0.10
    rows = [{"label": "Diambil, tidak diinvestasikan", "nilai": dv - p, "teks": rp_label(dv - p), "warna": "merah"},
            {"label": "Diinvestasikan 3 tahun pajak", "nilai": dv, "teks": rp_label(dv), "warna": "hijau", "sorot": True}]
    return {
        "topik": "pajak_dividen", "judul": "Pajak dividen bisa 0%",
        "fakta": {"dividen_contoh": rp(dv), "tarif_pajak_dividen": "10%", "pajak": rp(p), "bersih_kalau_kena_pajak": rp(dv - p),
                  "syarat_bebas": "diinvestasikan di Indonesia paling lambat akhir Maret tahun berikutnya dan ditahan minimal 3 tahun pajak, lalu dilaporkan",
                  "contoh_bentuk_investasi": "saham, SBN, reksa dana, deposito, tabungan, emas batangan 99,99%",
                  "dasar": "UU PPh jo. UU HPP Pasal 4 ayat 3 dan Pasal 17 ayat 2c, PMK 18/2021"},
        "penjelasan": {"inti": "Pajak dividen 10% bisa jadi nol kalau dividennya diinvestasikan lagi di Indonesia sesuai syarat.",
                       "dugaan": "Dividen pasti dipotong pajak 10%.",
                       "contoh": f"Dividen {rp(dv)}: kalau dipakai belanja, pajaknya {rp(p)} dan sisa {rp(dv - p)}; kalau diinvestasikan lagi sesuai syarat, utuh {rp(dv)}.",
                       "sebab": "Aturannya mengecualikan dividen yang diputar lagi di dalam negeri: paling lambat akhir Maret tahun berikutnya, ditahan 3 tahun pajak, dan dilaporkan. Dividen tidak dipotong otomatis, jadi yang tidak memenuhi syarat harus menyetor sendiri.",
                       "arti": "Yang menentukan pajaknya adalah apa yang dilakukan sesudah dividen masuk."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pajak dividen", "big": "10% atau 0%", "sub": "tergantung satu hal"}, "n": 2, "warna": "hijau",
             "arah": "Kalimat 1: dividen saham Indonesia kena pajak 10%. Kalimat 2: tapi banyak yang tidak tahu bisa nol."},
            {"tpl": "banding", "data": {"judul": f"dividen {rp_singkat(dv)}", "rows": rows}, "n": 3, "warna": "hijau",
             "arah": "Bandingkan uang bersih bila kena 10% dan bila memenuhi syarat dikecualikan. Sebut nominalnya."},
            {"tpl": "daftar", "data": {"judul": "syarat dikecualikan", "items": [{"t": "Diinvestasikan di Indonesia"}, {"t": "Paling lambat akhir Maret"},
                                                                               {"t": "Ditahan 3 tahun pajak"}]},
             "n": 3, "warna": "hijau", "arah": ("Tiga syarat dari aturan pajak, satu per poin. Sebut bahwa bentuknya luas: saham lagi, SBN, reksa dana, "
                                                 "deposito, tabungan, atau emas batangan, dan wajib dilaporkan.")},
            {"tpl": "angka", "data": {"label": "kalau tidak memenuhi", "nilai": p, "teks": rp(p), "fmt": "rp", "sub": "setor sendiri, tanggal 15 bulan berikutnya"},
             "n": 2, "warna": "merah", "arah": "Kalau tidak memenuhi syarat, pajak 10% wajib disetor sendiri; sebut nominal contohnya. Tanpa nasihat umum."},
            _cta("Dividenmu kemarin kamu apakan?", "diinvestasikan lagi"),
        ],
        "sumber": "UU PPh jo. UU HPP, PMK 18/PMK.03/2021, DJP (pajak.go.id)",
        "hashtag": ["#pajakdividen", "#dividen"] + HASHTAG,
    }


# ------------------------------------------------------------------ 6. bunga pinjaman daring setahun
def pinjol_setahun(rng):
    pk = rng.choice([1e6, 2e6, 5e6]); h = rng.choice([30, 60, 90]); b = 0.003
    biaya = pk * b * h; tahunan = b * 365 * 100
    rows = [{"label": f"{h} hari, maks", "nilai": biaya, "teks": rp_label(biaya), "warna": "emas"},
            {"label": "Batas total biaya+denda", "nilai": pk, "teks": rp_label(pk), "warna": "merah", "sorot": True}]
    return {
        "topik": "pinjol_setahun", "judul": f"0,3% sehari = {_p(tahunan, 1)} setahun", "_angka": {"h": h, "pk": pk},
        "fakta": {"batas_konsumtif_tenor_sampai_6_bulan": "0,3% per hari", "batas_konsumtif_tenor_di_atas_6_bulan": "0,2% per hari",
                  "setara_per_tahun": _p(tahunan, 1), "pinjaman_contoh": rp(pk), "hari": f"{h} hari", "biaya_maksimal": rp(biaya),
                  "batas_total_biaya_dan_denda": "100% dari nilai pinjaman", "aturan": "SEOJK 19/SEOJK.06/2025, berlaku sejak 31 Juli 2025",
                  "catatan": "angka 0,1% per hari yang beredar berasal dari surat edaran 2023 yang sudah dicabut"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "bunga pinjaman daring", "big": "0,3%", "sub": "per hari, kecil?"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: batas bunga pinjaman daring konsumtif 0,3% sehari (tenor sampai 6 bulan; 0,2% hanya untuk tenor di atas 6 bulan), terdengar kecil. Kalimat 2: kalau disetahunkan jadi berapa?"},
            {"tpl": "angka", "data": {"label": "setara per tahun", "nilai": tahunan, "teks": _p(tahunan, 1), "fmt": "num"}, "n": 3, "warna": "merah",
             "arah": "0,3% kali 365 hari. Sebut hasilnya dan bandingkan dengan perumpamaan sehari-hari tanpa angka baru."},
            {"tpl": "banding", "data": {"judul": f"pinjam {rp_singkat(pk)}", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Contoh biaya maksimal untuk tenor itu, lalu fakta yang jarang diketahui: total biaya plus denda dibatasi 100% dari pinjaman."},
            {"tpl": "daftar", "data": {"judul": "yang sering salah kaprah", "items": [{"t": "0,1% itu aturan lama"}, {"t": "Tenor di atas 6 bulan: 0,2%"},
                                                                                    {"t": "Biaya admin ikut dihitung"}]},
             "n": 3, "warna": "emas", "arah": ("Koreksi info yang beredar: angka 0,1% dari aturan 2023 sudah dicabut; tenor di atas 6 bulan batasnya 0,2% "
                                                "per hari; batas itu sudah termasuk biaya admin. Netral, tanpa menyebut merek.")},
            _cta("Kamu kira bunga pinjaman daring sekarang berapa?", "0,1%"),
        ],
        "sumber": "OJK, SEOJK 19/SEOJK.06/2025",
        "hashtag": ["#pinjamandaring", "#ojk"] + HASHTAG,
    }


# ------------------------------------------------------------------ 7. bunga deposito riil
def deposito_riil(rng):
    m = rng.choice([50e6, 100e6]); r = rng.choice([0.04, 0.045, 0.05]); inf = rng.choice([0.025, 0.03])
    bersih = r * 0.8; riil = ((1 + bersih) / (1 + inf) - 1) * 100
    rows = [{"label": "Bunga tertulis", "nilai": r * 100, "teks": _p(r * 100, 1), "warna": "biru"},
            {"label": "Setelah pajak 20%", "nilai": bersih * 100, "teks": _p(bersih * 100, 1), "warna": "emas"},
            {"label": f"Dikurangi inflasi {_p(inf * 100, 1)}", "nilai": max(riil, 0.05), "teks": _p(riil, 1), "warna": "merah", "sorot": True}]
    return {
        "topik": "deposito_riil", "judul": f"Bunga {_p(r * 100, 1)}, yang kamu dapat {_p(riil, 1)}", "_angka": {"r": r, "bersih": bersih, "riil": riil},
        "fakta": {"bunga_contoh": _p(r * 100, 1), "pajak_bunga_deposito": "20%", "bunga_setelah_pajak": _p(bersih * 100, 1),
                  "inflasi_contoh": _p(inf * 100, 1), "bunga_riil": _p(riil, 1), "modal_contoh": rp(m),
                  "pengecualian_pajak": "saldo deposito dan tabungan tidak melebihi Rp7.500.000"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "bunga deposito", "big": _p(r * 100, 1), "sub": "yang benar-benar kamu dapat?"}, "n": 2, "warna": "biru",
             "arah": "Kalimat 1: angka bunga deposito di brosur. Kalimat 2: berapa yang sebenarnya kamu dapat?"},
            {"tpl": "banding", "data": {"judul": "tiga lapis potongan", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Urutkan: bunga tertulis, setelah pajak final 20%, setelah inflasi contoh. Sebut angkanya dan sebut bahwa inflasi adalah contoh."},
            {"tpl": "angka", "data": {"label": "bunga riil", "nilai": max(riil, 0.05), "teks": _p(riil, 1), "fmt": "num", "sub": "daya beli yang bertambah"},
             "n": 3, "warna": "merah", "arah": "Konsep bunga riil: yang penting daya beli, bukan angka rupiah. Sebut angkanya, tanpa nasihat umum."},
            {"tpl": "daftar", "data": {"judul": "yang jarang diketahui", "items": [{"t": "Pajak 20% dari bunga"}, {"t": "Bebas pajak di bawah Rp7,5 juta"},
                                                                                 {"t": "Yang dihitung: hasil riil"}]},
             "n": 3, "warna": "emas", "arah": "Fakta aturan pajak bunga deposito dan pengecualiannya, satu per poin. Tanpa angka selain di FAKTA."},
            _cta("Bunga depositomu setelah pajak berapa?", "belum hitung"),
        ],
        "sumber": "PMK 212/PMK.03/2018, DJP (pajak.go.id)",
        "hashtag": ["#deposito", "#inflasi"] + HASHTAG,
    }


# ------------------------------------------------------------------ 8. urutan return (sequence risk)
def urutan_return(rng):
    m = 100e6; tarik = rng.choice([8e6, 10e6]); r = [-0.20, 0.0, 0.10, 0.10, 0.20]

    def jalan(seq):
        s = m
        for x in seq:
            s = s * (1 + x) - tarik
        return s
    a = jalan(r); b = jalan(list(reversed(r)))
    rows = [{"label": "Turun di awal", "nilai": a, "teks": rp_label(a), "warna": "merah"},
            {"label": "Turun di akhir", "nilai": b, "teks": rp_label(b), "warna": "hijau", "sorot": True}]
    return {
        "topik": "urutan_return", "judul": "Return sama, hasil beda",
        "_angka": {"m": m, "tarik": tarik, "r": r},
        "fakta": {"modal_contoh": rp(m), "tarik_per_tahun": rp(tarik), "return_5_tahun": "-20%, 0%, +10%, +10%, +20%",
                  "akhir_turun_di_awal": rp(a), "akhir_turun_di_akhir": rp(b), "selisih": rp(b - a)},
        "penjelasan": {"inti": "Dua orang dengan hasil investasi yang sama bisa punya saldo akhir berbeda, hanya karena urutan naik-turunnya, kalau uangnya ditarik tiap tahun.",
                       "dugaan": "Return yang sama pasti menghasilkan saldo yang sama.",
                       "contoh": f"Dua orang mulai dengan {rp(m)} dan menarik {rp(tarik)} tiap tahun. Yang kena tahun jelek di awal berakhir {rp(a)}; yang kena di akhir berakhir {rp(b)}.",
                       "sebab": "Yang kena turun di awal tetap harus menarik uang saat nilainya sedang jatuh. Uang yang sudah ditarik tidak ada lagi saat pasar naik, jadi tidak ikut pulih. Yang kena turun di akhir sudah sempat tumbuh dulu.",
                       "arti": "Kalau uangnya dipakai rutin, seperti saat pensiun, tahun-tahun pertama jauh lebih menentukan daripada rata-rata returnnya."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "return 5 tahun sama persis", "big": rp_singkat(b - a), "sub": "selisih saldo akhirnya"}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: dua orang dapat return yang sama persis lima tahun. Kalimat 2: saldo akhirnya beda jauh, kok bisa?"},
            {"tpl": "banding", "data": {"judul": f"tarik {rp_singkat(tarik)} tiap tahun", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Satu mengalami turun di awal, satu di akhir, sama-sama menarik uang tiap tahun. Sebut saldo akhirnya."},
            {"tpl": "daftar", "data": {"judul": "kenapa", "items": [{"t": "Tarik uang saat harga jatuh"}, {"t": "Uang yang ditarik tak ikut pulih"},
                                                                  {"t": "Urutan lebih penting dari rata-rata"}]},
             "n": 3, "warna": "merah", "arah": ("Mekanisme sequence of returns risk: menarik uang saat portofolio sedang turun memaksa menjual di harga rendah, "
                                                 "dan bagian itu tidak ikut naik saat pasar pulih. Tanpa angka baru.")},
            {"tpl": "angka", "data": {"label": "selisih", "nilai": b - a, "teks": rp(b - a), "fmt": "rp", "sub": "hanya karena urutan"}, "n": 2, "warna": "emas",
             "arah": "Penutup: ini sebabnya perencana pensiun memikirkan kapan menarik, bukan cuma berapa returnnya. Implikasi, bukan nasihat umum."},
            _cta("Baru tahu urutan return bisa sepenting ini?", "baru tahu"),
        ],
        "hashtag": ["#pensiun", "#investasi"] + HASHTAG,
    }


# ------------------------------------------------------------------ 9. Desember IHSG (data Yahoo Finance)
def desember_ihsg(rng):
    import instrumen
    data = instrumen.yahoo("%5EJKSE", "10y")
    tahun = sorted({d.year for d, _ in data if d.month == 12})
    hasil = []
    for th in tahun:
        nov = [c for d, c in data if d.year == th and d.month == 11]
        des = [c for d, c in data if d.year == th and d.month == 12]
        if nov and len(des) >= 18:  # Desember lengkap saja (tahun berjalan dilewati sampai bulannya selesai)
            hasil.append((th, (des[-1] / nov[-1] - 1) * 100))
    if len(hasil) < 6:
        raise RuntimeError("data Desember IHSG kurang")
    naik = sum(1 for _, x in hasil if x > 0); rata = sum(x for _, x in hasil) / len(hasil)
    rows = [{"label": str(th), "nilai": abs(x), "teks": ("+" if x >= 0 else "-") + _p(abs(x), 1), "warna": "hijau" if x >= 0 else "merah"}
            for th, x in hasil[-6:]]
    return {
        "topik": "desember_ihsg", "judul": f"IHSG naik di Desember {naik} dari {len(hasil)} tahun",
        "fakta": {"jumlah_tahun": f"{len(hasil)} tahun", "desember_naik": f"{naik} kali", "rata_rata_desember": _p(rata, 1),
                  **{f"desember_{th}": ("+" if x >= 0 else "-") + _p(abs(x), 1) for th, x in hasil},
                  "istilah": "window dressing: pengelola dana merapikan portofolio jelang tutup buku akhir tahun"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"Desember, {len(hasil)} tahun terakhir", "big": f"{naik} dari {len(hasil)}", "sub": "IHSG ditutup naik"},
             "n": 2, "warna": "hijau", "arah": "Kalimat 1: pola Desember di IHSG. Kalimat 2: kebetulan atau ada yang mengatur?"},
            {"tpl": "banding", "data": {"judul": "IHSG bulan Desember", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Sebut beberapa tahun terakhir dan hasilnya, termasuk yang turun bila ada. Angka hanya dari FAKTA."},
            {"tpl": "daftar", "data": {"judul": "penjelasan yang sering disebut", "items": [{"t": "Window dressing tutup buku"}, {"t": "Dana segar akhir tahun"},
                                                                                         {"t": "Pajak dan laporan tahunan"}]},
             "n": 3, "warna": "emas", "arah": ("Jelaskan window dressing dengan simpel: manajer dana merapikan portofolio jelang tutup buku. Sebut ini "
                                                "penjelasan yang sering dipakai pelaku pasar, bukan kepastian.")},
            {"tpl": "angka", "data": {"label": "rata-rata Desember", "nilai": abs(rata), "teks": _p(rata, 1), "fmt": "num"}, "n": 2, "warna": "emas",
             "arah": "Penutup: pola masa lalu bukan jaminan; yang menarik adalah mekanisme di baliknya. Tanpa ajakan beli/jual."},
            _cta("Desember ini IHSG naik atau turun menurutmu?", "naik"),
        ],
        "sumber": "Yahoo Finance (^JKSE), dihitung dari harga penutupan akhir November dan akhir Desember",
        "hashtag": ["#ihsg", "#windowdressing", "#saham"] + HASHTAG,
    }


# ------------------------------------------------------------------ 10. trading pakai AI: kenyataan (pemilik 17 Des 2026 16:55)
def trading_ai(rng):
    """Viral di X (16 Des 2026): template sama, "bot AI/Grok/GPT untung ribuan dolar sehari di Polymarket/Hyperliquid, tinggal ditinggal".
    Dua dari empat contoh yang dikirim pemilik mengaku sendiri hasilnya simulasi/paper trading; satu memakai leverage 10x dengan stop 0,28%.
    Fakta pembanding diambil dari studi data on-chain dan riset akademik (dicek 17 Des 2026). Akun penulis tidak disebut."""
    lev, stop = 10, 0.28
    return {
        "topik": "trading_ai", "judul": "Bot AI untung tiap hari? Ini datanya",
        "fakta": {
            "klaim_viral": "postingan viral di X: bot AI untung ribuan dolar per hari di pasar kripto 5 menit, tinggal ditinggal",
            "pengakuan_di_postingan": "sebagian postingan itu menulis sendiri hasilnya simulasi atau paper trading, bukan uang sungguhan",
            "pasar_btc_5_dan_15_menit_1_7_nov_2026": "70% dari 23.104 dompet rugi",
            "biaya_taker_seminggu": "US$1,19 juta",
            "rugi_dompet_yang_kebanyakan_taker": "US$952 ribu, US$808 ribu di antaranya biaya",
            "bot_dilacak_28_hari": "2.500 bot, 32% untung setelah biaya",
            "bot_win_rate_70_persen_ke_atas": "786 bot, hanya 31% yang untung",
            "dompet_untung_6_bulan_beruntun": "146 dari 1,75 juta dompet",
            "day_trader_brasil_lebih_dari_300_hari": "97% rugi",
            "day_trader_taiwan_konsisten_untung": "kurang dari 1%",
            "leverage_contoh_di_postingan": f"{lev}x", "stop_contoh": f"{_p(stop, 2)}",
            "rugi_modal_per_stop": f"{_p(lev * stop, 1)} dari modal",
            "net89_janji": "1% per hari", "net89_temuan": "dana tidak diperdagangkan, diputar untuk membayar anggota lain (skema Ponzi)",
            "net89_restitusi": "7.871 korban, sekitar Rp1,5 triliun",
        },
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "bot AI trading, tinggal ditinggal", "big": "70%", "sub": "dompet di pasar itu justru rugi"},
             "n": 2, "warna": "merah", "arah": ("Kalimat 1: lagi viral, bot AI katanya untung ribuan dolar sehari, tinggal ditinggal. "
                                                "Kalimat 2: data pasar yang sama bilang sebaliknya, sebut 70% dompet rugi.")},
            {"tpl": "angka", "data": {"label": "pasar BTC 5 & 15 menit, 1-7 Nov 2026", "nilai": 70, "teks": "70% rugi", "fmt": "num",
                                      "sub": "dari 23.104 dompet"},
             "n": 3, "warna": "merah", "arah": ("Fakta pertama: di pasar kripto 5 dan 15 menit yang dipamerkan postingan itu, 70% dari 23.104 dompet rugi "
                                                 "dalam seminggu. Yang memakan: biaya taker US$1,19 juta; dompet yang kebanyakan taker rugi US$952 ribu, "
                                                 "US$808 ribu di antaranya biaya.")},
            {"tpl": "banding", "data": {"judul": "bot yang dilacak 28 hari", "rows": [
                {"label": "Semua bot", "nilai": 32, "teks": "32% untung", "warna": "emas"},
                {"label": "Win rate 70%+", "nilai": 31, "teks": "31% untung", "warna": "merah", "sorot": True}]},
             "n": 3, "warna": "emas", "arah": ("Belokan: win rate tinggi bukan berarti untung. Dari 2.500 bot, cuma 32% untung setelah biaya; dari 786 bot "
                                                "dengan win rate 70% ke atas, cuma 31% yang untung. Menang sering tapi kecil, kalah jarang tapi besar.")},
            {"tpl": "daftar", "data": {"judul": "tanda klaim yang perlu dicurigai", "items": [
                {"t": "Hasil simulasi, bukan uang asli"}, {"t": f"Leverage {lev}x: stop kecil, rugi besar"}, {"t": "Janji untung tetap per hari"}]},
             "n": 3, "warna": "merah", "arah": (f"Kenyataan pahit apa adanya: sebagian postingan itu mengaku sendiri hasilnya simulasi; leverage {lev}x "
                                                 f"membuat stop {_p(stop, 2)} memakan {_p(lev * stop, 1)} modal tiap kena; NET89 dulu janji 1% per hari, ternyata "
                                                 "dana tidak diperdagangkan dan diputar ala Ponzi, restitusi sekitar Rp1,5 triliun untuk 7.871 korban.")},
            {"tpl": "angka", "data": {"label": "dompet untung 6 bulan beruntun", "nilai": 146, "teks": "146", "fmt": "num",
                                      "sub": "dari 1,75 juta dompet"},
             "n": 3, "warna": "emas", "arah": ("Penutup: yang konsisten untung itu langka, 146 dari 1,75 juta dompet; di bursa pun, 97% day trader Brasil "
                                                "yang bertahan 300 hari rugi dan kurang dari 1% day trader Taiwan konsisten untung. Yang untung pasti: penjual "
                                                "kursus, bot, dan biaya transaksi. Fakta, bukan nasihat; tanpa menyebut nama akun.")},
            _cta("Pernah lihat pamer profit bot AI di timeline?", "sering"),
        ],
        "sumber": ("polbots.com (seluruh transaksi BTC 5/15 menit Polymarket, 1-7 Nov 2026); Polymtradebot (2.500 bot, 28 hari, Okt 2026); "
                   "Pantera Research Lab 2026 H1; Chague, De-Losso, Giovannetti 'Day trading for a living?'; Barber, Lee, Liu, Odean (2014); "
                   "Bareskrim Polri dan LPSK (NET89, Des 2026)"),
        "hashtag": ["#tradingbot", "#ai", "#kripto", "#investasibodong"] + HASHTAG,
    }


# ------------------------------------------------------------------ subjenis daging_pajak (riset harian 22 Des 2026)
# Dasar: pajak_dividen (mitos_fakta, visual nyata) 16.360 views, 309 simpan, 81 bagikan dalam 2 hari (Windsor IG 22 Des 2026),
# sekitar 13x median akun. Pajak investasi yang berlawanan intuisi jadi subjenis sendiri. Fakta dicek 22 Des 2026 ke sumber primer:
# pajak.go.id (PPh Pasal 4 ayat 2; PP 41/1994 jo. PP 14/1997; PP 91/2021; artikel DJP reksa dana 8 Feb 2021), opini.kemenkeu.go.id
# 4 Des 2026 "Untung atau Rugi Jual Beli Saham di Bursa, Kok Tetap Kena Pajak?" (Pasal 244 PMK 81/2024).

def pajak_jual_rugi(rng):
    """PPh final jual saham 0,1% dari nilai jual bruto: rugi pun tetap dipungut; untung besar pun pajaknya tetap kecil."""
    beli = rng.choice([10e6, 20e6, 50e6])
    rugi_jual = beli * 0.8; untung_jual = beli * 1.2
    p_rugi = rugi_jual * 0.001; p_untung = untung_jual * 0.001
    untung = untung_jual - beli; rugi = beli - rugi_jual
    efektif = p_untung / untung * 100
    rows = [{"label": f"Jual rugi {rp_label(rugi)}", "nilai": p_rugi, "teks": rp_label(p_rugi), "warna": "merah", "sorot": True},
            {"label": f"Jual untung {rp_label(untung)}", "nilai": p_untung, "teks": rp_label(p_untung), "warna": "hijau"}]
    return {
        "topik": "pajak_jual_rugi", "judul": "Rugi jual saham, tetap kena pajak",
        "fakta": {"tarif": "0,1% dari nilai bruto penjualan saham di bursa, final", "beli_contoh": rp(beli),
                  "jual_rugi_contoh": rp(rugi_jual), "rugi": rp(rugi), "pajak_saat_rugi": rp(p_rugi),
                  "jual_untung_contoh": rp(untung_jual), "untung": rp(untung), "pajak_saat_untung": rp(p_untung),
                  "pajak_dibanding_untung": _p(efektif, 1),
                  "pemungut": "penyelenggara bursa lewat perusahaan sekuritas saat penyelesaian transaksi, otomatis",
                  "kerugian": "tidak bisa dikompensasikan karena pajaknya final",
                  "dasar": "UU PPh Pasal 4 ayat 2, PP 41/1994 jo. PP 14/1997, Pasal 244 PMK 81/2024"},
        "penjelasan": {"inti": "Jual saham rugi tetap kena pajak, karena pajaknya dihitung dari nilai jual, bukan dari untung.",
                       "dugaan": "Pajak hanya diambil kalau untung.",
                       "contoh": f"Beli {rp(beli)}, dijual {rp(rugi_jual)}, rugi {rp(rugi)}, tetap dipotong {rp(p_rugi)}. Kalau dijual {rp(untung_jual)}, untung {rp(untung)}, potongannya cuma {rp(p_untung)}.",
                       "sebab": "Tarifnya 0,1% dari total uang hasil jual, dipotong otomatis di setiap penjualan. Sistemnya tidak melihat harga belimu, jadi tidak tahu kamu untung atau rugi.",
                       "arti": "Sisi baliknya: saat untung besar, pajaknya tetap kecil karena dasarnya tetap nilai jual."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pajak jual saham", "big": "rugi tetap bayar", "sub": "kok bisa?"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: jual saham dalam keadaan rugi, tetap dipotong pajak. Kalimat 2: pertanyaan kenapa, tanpa menjawab dulu."},
            {"tpl": "mitos", "data": {"mitos": "Pajak saham dihitung dari untung", "fakta": "Dihitung 0,1% dari nilai jual, untung atau rugi"},
             "n": 2, "warna": "emas", "arah": "Anggapan umum lalu faktanya: dasar pajaknya nilai jual bruto, bukan keuntungan. Sebut nama aturannya sekali."},
            {"tpl": "banding", "data": {"judul": f"beli {rp_singkat(beli)}", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Dua contoh dari FAKTA: jual rugi tetap dipotong sekian; jual untung dipotong sekian. Sebut nominalnya persis."},
            {"tpl": "angka", "data": {"label": "tarif pajak jual saham", "nilai": 0.1, "teks": "0,1%", "fmt": "num", "sub": "dari total uang hasil jual"},
             "n": 2, "warna": "hijau", "arah": "Sebut tarif 0,1% dari total uang hasil jual, dipotong otomatis. Lalu kenapa sistemnya tidak tahu kamu untung atau rugi."},
            _cta("Kamu kira pajak saham dihitung dari apa?", "untung"),
        ],
        "sumber": "PP 41/1994 jo. PP 14/1997, PMK 81/2024 Pasal 244, DJP (pajak.go.id), Kemenkeu (opini.kemenkeu.go.id, 4 Des 2026)",
        "hashtag": ["#pajaksaham", "#saham"] + HASHTAG,
    }


def pajak_reksadana(rng):
    """Keuntungan reksa dana bukan objek PPh bagi investor, tetapi kupon obligasi di dalam portofolio sudah dipotong 10% (tercermin di NAB)."""
    kupon = rng.choice([0.05, 0.06])  # uji 22 Des 2026: 6,5% -> 5,20%/5,85% dibulatkan naskah jadi "5%"/"6%"; pilih yang bersih 1 desimal
    dep = kupon * 0.8; obl = kupon * 0.9
    rows = [{"label": "Bunga deposito (pajak 20%)", "nilai": dep * 100, "teks": _p(dep * 100, 1), "warna": "merah"},
            {"label": "Kupon obligasi (pajak 10%)", "nilai": obl * 100, "teks": _p(obl * 100, 1), "warna": "emas", "sorot": True},
            {"label": "Saat unit reksa dana dijual", "nilai": obl * 100, "teks": "0% lagi", "warna": "hijau"}]
    return {
        "topik": "pajak_reksadana", "judul": "Reksa dana bebas pajak? Setengah benar",
        "fakta": {"untung_reksa_dana_bagi_investor": "bukan objek pajak penghasilan", "pajak_saat_unit_dijual": "0%",
                  "dasar_bebas": "UU PPh Pasal 4 ayat 3 huruf i (pemegang unit penyertaan kontrak investasi kolektif)",
                  "pajak_di_dalam_portofolio": "bunga obligasi yang diterima reksa dana kena PPh final 10% (PP 91/2021), dibayar reksa dana, tercermin di NAB",
                  "pajak_bunga_deposito": "20%", "pajak_bunga_obligasi": "10%", "bunga_contoh": _p(kupon * 100, 1),
                  "bersih_deposito": _p(dep * 100, 1), "bersih_obligasi": _p(obl * 100, 1),
                  "lapor": "keuntungan reksa dana dilaporkan di SPT sebagai penghasilan bukan objek pajak"},
        "penjelasan": {"inti": "Untung reksa dana memang tidak dipajaki saat kamu cairkan, tapi pajak bunganya sudah dibayar di dalam reksa dananya.",
                       "dugaan": "Reksa dana sama sekali bebas pajak.",
                       "contoh": f"Bunga contoh {_p(kupon * 100, 1)}: lewat deposito dipotong 20%, sisa {_p(dep * 100, 1)}; obligasi di dalam reksa dana dipotong 10%, sisa {_p(obl * 100, 1)}; saat unit dijual, 0% lagi.",
                       "sebab": "Reksa dana menerima bunga obligasi yang sudah dipotong pajak, lalu nilai unitnya dihitung dari uang yang tersisa. Jadi yang kamu lihat di nilai unit sudah bersih.",
                       "arti": "Pertanyaannya bukan bebas pajak atau tidak, tapi pajaknya dipotong di sebelah mana."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pajak reksa dana", "big": "0%?", "sub": "setengah benar"}, "n": 2, "warna": "hijau",
             "arah": "Kalimat 1: untung reksa dana tidak dipotong pajak saat dicairkan. Kalimat 2: tapi pajaknya sudah dibayar di tempat lain."},
            {"tpl": "mitos", "data": {"mitos": "Reksa dana bebas pajak", "fakta": "Pajaknya dipotong di dalam, sebelum masuk NAB"},
             "n": 2, "warna": "emas", "arah": ("Anggapan lalu fakta: KEUNTUNGAN yang diterima pemegang unit bukan objek pajak (yang dikecualikan penghasilannya, bukan orangnya; "
                      "sebut pasalnya sekali), tetapi bunga obligasi di dalam portofolio sudah kena 10%.")},
            {"tpl": "banding", "data": {"judul": f"bunga contoh {_p(kupon * 100, 1)}", "rows": rows}, "n": 3, "warna": "emas",
             "arah": ("Bandingkan sisa bunga setelah pajak: deposito 20% vs obligasi 10%, lalu saat unit dijual tidak dipotong lagi. "
                      "Sebut angka persis seperti di FAKTA (satu desimal, jangan dibulatkan), sebut bahwa bunganya contoh.")},
            {"tpl": "angka", "data": {"label": "selisih pajak", "nilai": 10, "teks": "20% vs 10%", "fmt": "num", "sub": "deposito vs obligasi"},
             "n": 2, "warna": "hijau", "arah": "Implikasi: yang menentukan bukan 'bebas pajak', tapi di lapis mana pajaknya dipotong. Tanpa nasihat beli."},
            _cta("Kamu kira untung reksa dana kena pajak berapa?", "nol"),
        ],
        "sumber": "UU PPh Pasal 4 ayat 3 huruf i, PP 91/2021, DJP (pajak.go.id)",
        "hashtag": ["#reksadana", "#pajakinvestasi"] + HASHTAG,
    }


# ------------------------------------------------------------------ 23 Des 2026: topik tingkat lanjut baru (pemilik: hindari yang cuma pengingat)
# Semua angka hitungan kode atas contoh yang disebut sebagai contoh; tidak ada data pasar yang diklaim.
def sering_menang(rng):
    """Winrate vs besar menang/kalah (expectancy)."""
    menang, u, r = rng.choice([(8, 500e3, 2.5e6), (9, 200e3, 2e6), (7, 1e6, 3e6)]); kalah = 10 - menang
    tu, tr = menang * u, kalah * r; h = tu - tr  # 4 jt - 5 jt; 1,8 jt - 2 jt; 7 jt - 9 jt
    rows = [{"label": f"{menang} kali untung", "nilai": tu, "teks": rp_label(tu), "warna": "hijau"},
            {"label": f"{kalah} kali rugi", "nilai": tr, "teks": rp_label(tr), "warna": "merah", "sorot": True}]
    return {
        "topik": "sering_menang", "judul": f"{menang} dari 10 transaksi untung, tetap tekor",
        "fakta": {"transaksi": "10 kali", "untung": f"{menang} kali, masing-masing {rp(u)}", "rugi": f"{kalah} kali, masing-masing {rp(r)}",
                  "total_untung": rp(tu), "total_rugi": rp(tr), "hasil_bersih": "minus " + rp(-h)},
        "penjelasan": {
            "inti": "Sering untung tidak berarti menghasilkan, kalau sekali rugi jumlahnya jauh lebih besar daripada sekali untung.",
            "dugaan": f"Orang yang benar {menang} dari 10 kali pasti cuan.",
            "contoh": f"Seorang trader transaksi 10 kali. {menang} kali untung {rp(u)}, total {rp(tu)}. {kalah} kali rugi {rp(r)}, total {rp(tr)}. Hasilnya minus {rp(-h)}.",
            "sebab": "Begitu untung sedikit ia cepat menjual karena takut hilang, tapi saat rugi ia menahan sambil berharap balik, jadi ruginya membesar. "
                     "Akibatnya beberapa kerugian menghapus banyak kemenangan kecil.",
            "arti": "Angka seberapa sering menang belum berarti apa-apa sebelum tahu rata-rata untung dan rata-rata ruginya."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"untung {menang} dari 10 kali", "big": "-" + rp_label(-h), "sub": "hasil akhirnya"}, "n": 2, "warna": "merah",
             "arah": "Trader yang hampir selalu benar tapi uangnya berkurang. Tanya kok bisa."},
            {"tpl": "banding", "data": {"judul": "10 transaksi", "rows": rows}, "n": 4, "warna": "emas",
             "arah": "Ikuti transaksinya: untung berapa kali dan sebesar apa, rugi berapa kali dan sebesar apa, lalu totalnya."},
            {"tpl": "daftar", "data": {"judul": "kenapa ruginya besar", "ikon": "nomor", "items": [{"t": "Untung sedikit: cepat dijual"}, {"t": "Rugi: ditahan, berharap balik"},
                                                                                                  {"t": "Satu rugi hapus banyak untung"}]},
             "n": 3, "warna": "merah", "arah": "Perilaku yang membuat rugi lebih besar dari untung."},
            {"tpl": "hook", "data": {"kicker": "yang perlu ditanya", "big": "Rata-rata rugi", "sub": "bukan cuma seberapa sering menang"}, "n": 2, "warna": "emas",
             "arah": "Cara membaca klaim akurasi: tanya besar untung dan besar rugi rata-ratanya."},
            _cta("Kamu lebih sering menahan yang rugi atau yang untung?", "rugi / untung"),
        ],
        "hashtag": ["#trading", "#saham"] + HASHTAG,
    }


def per_puncak(rng):
    """PER rendah di puncak laba siklus."""
    harga, puncak, normal = rng.choice([(1000, 200, 40), (2000, 500, 100), (3000, 600, 150)])
    p1, p2 = harga / puncak, harga / normal
    rows = [{"label": "Laba puncak", "nilai": p1, "teks": f"{p1:.0f} kali laba", "warna": "hijau"},
            {"label": "Laba normal", "nilai": p2, "teks": f"{p2:.0f} kali laba", "warna": "merah", "sorot": True}]
    return {
        "topik": "per_puncak", "judul": "Saham kelihatan paling murah justru saat paling mahal",
        "fakta": {"harga_saham_contoh": rp(harga), "laba_per_saham_saat_puncak": rp(puncak), "harga_dibanding_laba_puncak": f"{p1:.0f} kali",
                  "laba_per_saham_saat_normal": rp(normal), "harga_dibanding_laba_normal": f"{p2:.0f} kali", "istilah": "PER = harga saham dibagi laba per saham setahun"},
        "penjelasan": {
            "inti": "Saham komoditas bisa terlihat paling murah tepat ketika labanya sedang di puncak, karena laba itu tidak bertahan.",
            "dugaan": "Harga cuma beberapa kali laba berarti sahamnya murah.",
            "contoh": f"Saham perusahaan tambang contoh harganya {rp(harga)}. Saat harga tambang tinggi labanya {rp(puncak)} per saham, jadi harganya cuma {p1:.0f} kali laba. "
                      f"Setelah harga tambang kembali normal, labanya {rp(normal)}, dan di harga yang sama jadi {p2:.0f} kali laba.",
            "sebab": "Ukuran murah ini membagi harga saham dengan laba setahun terakhir. Saat laba sedang luar biasa besar, pembaginya besar, jadi hasilnya kecil dan terlihat murah. "
                     "Pasar tahu laba itu sementara, makanya harga tidak ikut naik setinggi labanya.",
            "arti": "Untuk usaha yang labanya naik-turun, bandingkan harga dengan laba di tahun biasa, bukan laba di tahun terbaiknya."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "harga saham dibanding laba", "big": f"{p1:.0f} kali", "sub": "kelihatan murah banget"}, "n": 2, "warna": "emas",
             "arah": "Saham yang kelihatan murah sekali, padahal bisa jadi mahal. Tanya kok bisa."},
            {"tpl": "angka", "data": {"label": f"harga {rp(harga)}, laba per saham", "nilai": puncak, "teks": rp(puncak), "fmt": "rp", "sub": "saat harga tambang tinggi"}, "n": 3, "warna": "hijau",
             "arah": "Perusahaan tambang contoh saat laba puncak: harga, laba per saham, dan hasil baginya."},
            {"tpl": "banding", "data": {"judul": "harga sama, laba beda", "rows": rows}, "n": 3, "warna": "merah",
             "arah": "Laba kembali normal, harga sama, sekarang jadi berapa kali laba. Jelaskan kenapa: pembaginya mengecil."},
            {"tpl": "hook", "data": {"kicker": "bandingkan dengan", "big": "Laba tahun biasa", "sub": "bukan tahun terbaiknya"}, "n": 3, "warna": "emas",
             "arah": "Kenapa pasar tidak menaikkan harga setinggi labanya, dan cara membacanya."},
            _cta("Pernah beli saham karena kelihatan murah?", "pernah"),
        ],
        "hashtag": ["#saham", "#valuasi"] + HASHTAG,
    }


def laba_buyback(rng):
    """Laba per saham naik tanpa laba naik."""
    laba, n0, n1 = rng.choice([(100e9, 1000e6, 800e6), (60e9, 600e6, 500e6), (90e9, 900e6, 750e6)])
    e0, e1 = laba / n0, laba / n1; naik = (e1 / e0 - 1) * 100
    L = lambda v: f"{v / 1e6:.0f} juta lembar" if v < 1e9 else f"{v / 1e9:.0f} miliar lembar"
    rows = [{"label": "Sebelum", "nilai": e0, "teks": rp(e0), "warna": "biru"}, {"label": "Sesudah", "nilai": e1, "teks": rp(e1), "warna": "emas", "sorot": True}]
    return {
        "topik": "laba_buyback", "judul": f"Laba per saham naik {naik:.0f}%, padahal labanya tidak naik",
        "fakta": {"laba_perusahaan": f"Rp{laba / 1e9:.0f} miliar, tahun ini sama dengan tahun lalu", "jumlah_saham_awal": L(n0), "jumlah_saham_setelah_dibeli_kembali": L(n1),
                  "laba_per_saham_awal": rp(e0), "laba_per_saham_baru": rp(e1), "kenaikan_laba_per_saham": f"{naik:.0f}%"},
        "penjelasan": {
            "inti": "Laba per saham bisa naik walau laba perusahaan tidak bertambah, karena jumlah sahamnya yang berkurang.",
            "dugaan": "Laba per saham naik berarti usahanya makin untung.",
            "contoh": f"Perusahaan contoh laba Rp{laba / 1e9:.0f} miliar dibagi {L(n0)}, jadi {rp(e0)} per saham. Lalu ia membeli kembali sahamnya sendiri dari pasar sampai tersisa {L(n1)}. "
                      f"Labanya tetap, tapi sekarang jadi {rp(e1)} per saham, naik {naik:.0f}%.",
            "sebab": "Laba per saham adalah laba dibagi jumlah saham. Kue labanya sama besar, orang yang membaginya lebih sedikit, jadi potongan tiap saham lebih besar. "
                     "Uang untuk membeli saham itu keluar dari kas perusahaan.",
            "arti": "Saat laba per saham naik, cek juga laba totalnya: ikut naik, atau cuma jumlah sahamnya yang turun."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "laba per saham", "big": f"+{naik:.0f}%", "sub": "laba perusahaan: tetap"}, "n": 2, "warna": "emas",
             "arah": "Laba per saham naik padahal perusahaan tidak makin untung. Tanya kok bisa."},
            {"tpl": "angka", "data": {"label": f"laba dibagi {L(n0)}", "nilai": e0, "teks": rp(e0), "fmt": "rp", "sub": "laba per saham awal"}, "n": 3, "warna": "biru",
             "arah": "Perusahaan contoh: laba total, jumlah saham, laba per saham."},
            {"tpl": "banding", "data": {"judul": "laba per saham", "rows": rows}, "n": 4, "warna": "emas",
             "arah": "Perusahaan membeli kembali sahamnya, jumlah saham berkurang, laba tetap, hasil baginya naik. Pakai perumpamaan kue."},
            {"tpl": "daftar", "data": {"judul": "cek dua angka", "ikon": "nomor", "items": [{"t": "Laba total ikut naik?"}, {"t": "Atau jumlah saham turun?"}]}, "n": 2, "warna": "emas",
             "arah": "Dari mana uangnya (kas perusahaan) dan cara membedakan dua sebab itu."},
            _cta("Kamu biasanya lihat laba total atau laba per saham?", "total / per saham"),
        ],
        "hashtag": ["#buyback", "#saham"] + HASHTAG,
    }


def obligasi_turun(rng):
    """Harga obligasi turun saat bunga pasar naik: nilai kini arus kas."""
    k, y, n = rng.choice([(6, 8, 10), (6, 7, 10), (5, 7, 10)]); m = 100e6
    harga = sum(m * k / 100 / (1 + y / 100) ** t for t in range(1, n + 1)) + m / (1 + y / 100) ** n
    harga = round(harga / 1e6) * 1e6; hilang = m - harga
    rows = [{"label": "Obligasi lama", "nilai": k, "teks": rp_label(m * k / 100) + "/tahun", "warna": "merah"},
            {"label": "Obligasi baru", "nilai": y, "teks": rp_label(m * y / 100) + "/tahun", "warna": "hijau", "sorot": True}]
    return {
        "topik": "obligasi_turun", "judul": "Obligasi aman, kok nilainya turun?",
        "fakta": {"obligasi_contoh": f"{rp(m)}, bunga tetap {k}% setahun, sisa {n} tahun", "bunga_diterima_per_tahun": rp(m * k / 100),
                  "obligasi_baru_yang_terbit": f"bunga {y}% setahun", "bunga_obligasi_baru_per_tahun": rp(m * y / 100), "harga_jual_obligasi_lama": "sekitar " + rp(harga),
                  "selisih_dari_modal": "sekitar " + rp(hilang), "saat_jatuh_tempo": f"uang pokok kembali {rp(m)}"},
        "penjelasan": {
            "inti": "Harga obligasi yang kamu pegang turun saat bunga di pasar naik, karena ada obligasi baru yang membayar lebih besar.",
            "dugaan": "Bunganya tetap dan pembayarannya lancar, jadi nilainya tidak mungkin turun.",
            "contoh": f"Kamu punya obligasi {rp(m)} dengan bunga {k}%, dapat {rp(m * k / 100)} setahun. Lalu terbit obligasi baru berbunga {y}%, yang memberi {rp(m * y / 100)} setahun. "
                      f"Kalau punyamu mau dijual sekarang, harganya sekitar {rp(harga)}.",
            "sebab": "Obligasi artinya meminjamkan uang dengan bunga tetap. Pembeli tidak mau membayar penuh untuk bunga yang lebih kecil kalau ada yang baru dengan bunga lebih besar, "
                     "jadi punyamu hanya laku kalau didiskon.",
            "arti": f"Ruginya nyata hanya kalau dijual sekarang; kalau dipegang sampai jatuh tempo dan penerbitnya membayar, pokok {rp(m)} kembali."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "obligasi " + rp_singkat(m), "big": rp_label(harga), "sub": "harga kalau dijual sekarang"}, "n": 2, "warna": "merah",
             "arah": "Obligasi yang bunganya lancar tapi harga jualnya turun. Tanya kok bisa."},
            {"tpl": "banding", "data": {"judul": "bunga per tahun", "rows": rows}, "n": 4, "warna": "emas",
             "arah": "Jelaskan obligasi itu meminjamkan uang; bunga punyamu, lalu obligasi baru dengan bunga lebih besar."},
            {"tpl": "angka", "data": {"label": "harga jual obligasi lama", "nilai": harga, "teks": rp(harga), "fmt": "rp", "sub": "didiskon supaya ada yang mau"}, "n": 3, "warna": "merah",
             "arah": "Kenapa pembeli minta diskon, lalu harga jualnya."},
            {"tpl": "hook", "data": {"kicker": "dipegang sampai jatuh tempo", "big": rp_label(m), "sub": "pokoknya kembali"}, "n": 2, "warna": "hijau",
             "arah": "Bedakan menjual sekarang dengan memegang sampai jatuh tempo."},
            _cta("Baru tahu harga obligasi bisa turun?", "baru tahu"),
        ],
        "hashtag": ["#obligasi", "#sbn"] + HASHTAG,
    }


def rights_issue(rng):
    """Harga teoretis setelah saham baru murah diterbitkan (1 saham lama dapat hak beli 1 saham baru)."""
    lama, baru = rng.choice([(1000, 500), (2000, 1000), (800, 400)]); t = (lama + baru) / 2; turun = (1 - t / lama) * 100
    rows = [{"label": "Saham lama", "nilai": lama, "teks": rp(lama), "warna": "biru"}, {"label": "Saham baru", "nilai": baru, "teks": rp(baru), "warna": "hijau"},
            {"label": "Harga setelahnya", "nilai": t, "teks": rp(t), "warna": "emas", "sorot": True}]
    return {
        "topik": "rights_issue", "judul": f"Harga saham turun {turun:.0f}% padahal perusahaannya sehat",
        "fakta": {"harga_saham_contoh": rp(lama), "hak": "tiap 1 saham lama boleh membeli 1 saham baru", "harga_saham_baru": rp(baru), "harga_teoretis_setelahnya": rp(t),
                  "penurunan": f"{turun:.0f}%", "istilah": "rights issue = perusahaan menjual saham baru ke pemegang saham lama",
                  "kalau_ikut": f"modal {rp(lama + baru)} jadi 2 saham senilai {rp(2 * t)}", "kalau_haknya_dibiarkan": f"1 saham {rp(lama)} jadi senilai {rp(t)}"},
        "penjelasan": {
            "inti": "Saat perusahaan menjual saham baru dengan harga murah, harga saham lama ikut turun menyesuaikan, dan yang rugi adalah yang membiarkan haknya hangus.",
            "dugaan": "Harga turun drastis pasti karena perusahaannya bermasalah.",
            "contoh": f"Harga saham {rp(lama)}. Tiap 1 saham boleh membeli 1 saham baru di harga {rp(baru)}. Setelah itu ada saham seharga {rp(lama)} dan {rp(baru)}, rata-ratanya {rp(t)}.",
            "sebab": f"Bayangkan satu saham lama bernilai {rp(lama)}. Lalu masuk uang {rp(baru)} untuk satu saham baru. Total nilainya {rp(lama + baru)}, sekarang dibagi dua saham, "
                     f"jadi masing-masing {rp(t)}. Yang ikut membeli impas: keluar {rp(lama + baru)}, punya dua saham senilai {rp(2 * t)}. "
                     f"Yang tidak ikut tetap punya satu saham, tapi nilainya tinggal {rp(t)}.",
            "arti": "Kesempatan membeli saham baru itu ada nilainya; kalau dibiarkan lewat, sebagian nilai sahammu ikut pindah ke pembeli lain."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "harga saham", "big": f"-{turun:.0f}%", "sub": "padahal perusahaannya sehat"}, "n": 2, "warna": "merah",
             "arah": "Harga turun dalam sehari padahal perusahaannya baik-baik saja. Tanya kok bisa."},
            {"tpl": "banding", "data": {"judul": "harga bertemu di tengah", "rows": rows}, "n": 4, "warna": "emas",
             "arah": "Perusahaan menjual saham baru lebih murah ke pemegang lama; harga lama, harga baru, lalu harga setelahnya dan kenapa."},
            {"tpl": "daftar", "data": {"judul": "dua orang, dua hasil", "ikon": "nomor", "items": [{"t": f"Ikut: {rp(lama + baru)} jadi {rp(2 * t)}"}, {"t": f"Hangus: {rp(lama)} jadi {rp(t)}"}]},
             "n": 3, "warna": "emas", "arah": "Yang ikut membeli impas, yang membiarkan haknya hangus rugi, dan sebabnya."},
            {"tpl": "hook", "data": {"kicker": "namanya", "big": "Rights issue", "sub": "haknya punya nilai"}, "n": 2, "warna": "hijau",
             "arah": "Baru sebut istilahnya, lalu artinya saat dapat pemberitahuan seperti ini."},
            _cta("Pernah dapat hak seperti ini lalu dibiarkan?", "pernah"),
        ],
        "hashtag": ["#rightsissue", "#saham"] + HASHTAG,
    }


# riset harian 24 Des 2026: pajak_dividen kini 24.701 views, 471 simpan, 129 bagikan (snapshot 23 Des 19:25 UTC; follower harian Windsor naik
# 2 -> 27 -> 40 pada 19-21 Des). Topik pajak berlawanan intuisi ditambah satu. Fakta dicek 24 Des 2026: PMK 50/2025 Pasal 12 ayat 1 (0,21%,
# final, dipungut PPMSE dalam negeri), Pasal 20 ayat 1 (1% lewat PPMSE luar negeri), Pasal 2 ayat 1 (tanpa PPN), berlaku 1 Agustus 2025
# (jdih.kemenkeu.go.id; pajak.go.id siaran pers 1 Agu 2025 dan artikel "Aspek Pajak Transaksi Kripto Dulu dan Sekarang").

def pajak_kripto(rng):
    """PPh final kripto 0,21% dari NILAI tiap penjualan (1% lewat platform luar negeri): yang sering bolak-balik membayar berkali-kali."""
    m = 10e6
    n = rng.choice([10, 20])
    dn = m * 0.0021; ln = m * 0.01
    tot_dn = dn * n; tot_ln = ln * n
    rows = [{"label": "Platform dalam negeri (0,21%)", "nilai": tot_dn, "teks": rp_label(tot_dn), "warna": "emas"},
            {"label": "Platform luar negeri (1%)", "nilai": tot_ln, "teks": rp_label(tot_ln), "warna": "merah", "sorot": True}]
    return {
        "topik": "pajak_kripto", "judul": f"Jual kripto {n} kali, pajaknya {n} kali",
        "fakta": {"tarif_dalam_negeri": "0,21% dari nilai transaksi, PPh Pasal 22 final, dipungut platform dalam negeri",
                  "tarif_luar_negeri": "1% dari nilai transaksi, final, lewat platform luar negeri",
                  "ppn": "tidak dikenai PPN, kripto dipersamakan dengan surat berharga",
                  "dasar_pajak": "nilai transaksi penjualan atau pertukaran, bukan keuntungan",
                  "modal_contoh": rp(m), "jumlah_jual_contoh": f"{n} kali setahun",
                  "asumsi_contoh": f"tiap kali menjual senilai {rp(m)}",
                  "pajak_per_jual_dalam_negeri": rp(dn), "pajak_per_jual_luar_negeri": rp(ln),
                  "total_pajak_dalam_negeri": rp(tot_dn), "total_pajak_luar_negeri": rp(tot_ln),
                  "total_dalam_negeri_dibanding_modal": _p(tot_dn / m * 100, 1), "total_luar_negeri_dibanding_modal": _p(tot_ln / m * 100),
                  "berlaku": "1 Agustus 2025", "dasar": "PMK 50/2025 Pasal 12 dan Pasal 20"},
        "penjelasan": {"inti": f"Pajak kripto dipotong setiap kali kamu menjual, jadi yang menjual {n} kali membayar pajak {n} kali, untung atau rugi.",
                       "dugaan": "Pajak kripto hanya diambil dari keuntungan, sekali di akhir.",
                       "contoh": (f"Modal {rp(m)}, dijual {n} kali setahun, tiap kali senilai {rp(m)}. Di platform dalam negeri tiap jual dipotong {rp(dn)}, "
                                  f"total {rp(tot_dn)}. Di platform luar negeri tiap jual {rp(ln)}, total {rp(tot_ln)}, atau {_p(tot_ln / m * 100)} dari modal."),
                       "sebab": "Tarifnya dihitung dari nilai transaksi, bukan dari untung. Jadi yang menentukan besar pajak adalah seberapa sering dan seberapa besar kamu menjual.",
                       "arti": f"Pemegang yang jarang menjual nyaris tidak terasa pajaknya; yang bolak-balik di platform luar negeri bisa kehilangan {_p(tot_ln / m * 100)} modal hanya untuk pajak."},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pajak kripto", "big": f"jual {n}x = pajak {n}x", "sub": "untung atau rugi"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: tiap kali menjual kripto, pajak dipotong lagi, untung atau rugi. Kalimat 2: tanya berapa totalnya setahun, belum dijawab."},
            {"tpl": "mitos", "data": {"mitos": "Pajak kripto diambil dari untung", "fakta": "0,21% dari nilai tiap penjualan"},
             "n": 2, "warna": "emas", "arah": "Anggapan umum lalu faktanya: dasar pajaknya nilai transaksi, bukan keuntungan, berlaku sejak 1 Agustus 2025. Sebut PMK 50/2025 sekali."},
            {"tpl": "banding", "data": {"judul": f"{rp_singkat(m)}, jual {n}x setahun", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Contoh dari FAKTA: tiap jual dipotong sekian; dikali jumlah jual jadi total sekian. Lalu platform luar negeri 1%, totalnya sekian. Sebut asumsi tiap jual senilai modal."},
            {"tpl": "angka", "data": {"label": "pajak setahun, platform luar negeri", "nilai": round(tot_ln / m * 100), "teks": _p(tot_ln / m * 100), "fmt": "num", "sub": "dari modal, untung atau rugi"},
             "n": 2, "warna": "merah", "arah": "Sebut persennya dari modal, lalu kenapa: yang dihitung seberapa sering menjual, bukan untungnya."},
            _cta(f"Setahun kamu jual kripto berapa kali?", "angka"),
        ],
        "sumber": "PMK 50/2025 Pasal 2, 12, 20 (jdih.kemenkeu.go.id); DJP (pajak.go.id, 1 Agu 2025)",
        "hashtag": ["#pajakkripto", "#kripto"] + HASHTAG,
    }


# ------------------------------------------------------------------ asing "kabur" (riset harian 26 Des 2026)
def asing_jual(rng):
    """Net sell asing bukan uang yang lenyap dari bursa: tiap lembar yang dijual asing ada pembelinya, jadi jual bersih asing sama persis
    dengan beli bersih investor dalam negeri. Fakta (riset Phintraco Sekuritas, data 2 Jan-11 Des 2026, dimuat Warta Ekonomi, EmitenNews,
    Herald 13 Des 2026): seluruh pasar beli asing Rp1.495,81 triliun, jual Rp1.601,47 triliun, net sell Rp105,66 triliun; IHSG -39,93%
    dari awal tahun. BEI (siaran pers 24 Des 2026) mencatat Rp106,66 triliun sampai 23 Des 2026. Hitungan sendiri: 1.495,81 / 1.601,47 = 93,4%,
    jadi tiap Rp100 yang dijual asing, nilai belinya sekitar Rp93. Ide dari reel MNC Sekuritas 20 Des 2026 ("apakah investor global sudah
    kabur?"); sudutnya diganti: dari sisi pembeli. Alur `sisi_lain` (belum pernah dipakai)."""
    # per Rp100 jual asing: 93 + 7 = 100 (angka triliun dibulatkan angka.bulatkan, 1.500 + 106 tidak pas 1.600 di layar)
    potong = [{"label": "Dijual asing", "nilai": 100, "teks": "Rp100", "warna": "merah"},
              {"label": "Dibeli asing lagi", "nilai": 93, "teks": "Rp93", "warna": "biru"},
              {"label": "Sisanya, dibeli investor lokal", "nilai": 7, "teks": "Rp7", "warna": "emas", "sorot": True}]
    return {
        "topik": "asing_jual", "judul": "Asing jual Rp106 triliun, terus siapa yang beli?",
        "fakta": {"periode": "2 Januari sampai 11 Desember 2026, seluruh pasar (riset Phintraco Sekuritas)",
                  "jual_bersih_asing": "Rp105,66 triliun, dibulatkan Rp106 triliun",
                  "jual_asing": "Rp1.601,47 triliun, sekitar Rp1.601 triliun", "beli_asing": "Rp1.495,81 triliun, sekitar Rp1.496 triliun",
                  "beli_asing_per_Rp100_jual": "sekitar Rp93 dari tiap Rp100 (1.495,81 dibagi 1.601,47 = 93,4%)",
                  "sisa_per_Rp100_jual": "sekitar Rp7 dibeli investor dalam negeri (105,66 dibagi 1.601,47 = 6,6%)",
                  "beli_bersih_investor_dalam_negeri": "sama dengan jual bersih asing, sekitar Rp106 triliun (tiap transaksi punya penjual dan pembeli)",
                  "ihsg": "turun 39,93% (sekitar 40%) dari awal tahun sampai 11 Desember 2026",
                  "bei_23_des": "jual bersih asing Rp106,66 triliun sepanjang 2026 sampai 23 Desember (siaran pers BEI 24 Desember 2026)"},
        "penjelasan": {
            "inti": "Jual bersih asing Rp106 triliun bukan uang yang hilang dari bursa: semua saham itu dibeli investor dalam negeri, jadi yang berpindah adalah pemiliknya.",
            "dugaan": "Asing kabur Rp106 triliun artinya uang sebanyak itu lenyap dari pasar saham.",
            "contoh": "Sepanjang 2026 asing menjual sekitar Rp1.600 triliun dan membeli hampir Rp1.500 triliun. Selisihnya Rp106 triliun dibeli investor lokal. "
                      "Dari tiap Rp100 yang dijual asing, mereka sendiri membeli sekitar Rp93, sisanya Rp7 oleh investor lokal.",
            "sebab": "Setiap transaksi saham butuh penjual dan pembeli, jadi lembar yang dijual asing pasti masuk ke rekening orang lain. "
                     "Harga turun karena penjual lebih terburu-buru daripada pembeli, sehingga transaksi terjadi di harga yang lebih rendah.",
            "arti": "Net sell asing menunjukkan saham berpindah ke tangan lokal di harga yang lebih rendah, bukan jumlah uang yang menguap."},
        "naskah_tetap": {
            "alur": "sisi_lain",
            "adegan": [
                ["Asing jual bersih saham Indonesia **Rp106 triliun** tahun ini.", "Pertanyaannya: lembar saham sebanyak itu dibeli **siapa**?"],
                ["Jawabannya: **investor dalam negeri**, persis senilai itu.", "Tiap transaksi butuh penjual dan pembeli, jadi saham yang dijual tidak hilang.",
                 "Uangnya pindah ke asing, sahamnya pindah ke **pemilik lokal**."],
                ["Asing juga tidak berhenti membeli.", "Mereka menjual sekitar **Rp1.600 triliun** dan membeli hampir **Rp1.500 triliun**.",
                 "Dari tiap **Rp100** yang dijual, **Rp93** dibeli lagi oleh asing, sisanya **Rp7** oleh investor lokal."],
                ["Lalu kenapa IHSG tetap turun sekitar **40%**?", "Karena yang ingin keluar lebih terburu-buru daripada yang ingin masuk.",
                 "Pembeli lokal cuma mau mengambil di harga yang **lebih rendah**."],
                ["Jadi net sell asing bukan uang yang menguap.", "Itu saham yang **pindah tangan** ke lokal, di harga yang lebih rendah dari awal tahun."],
                ["Kalau asing jual, kamu ikut keluar atau jadi **pembelinya**? **Tulis di komen**."]],
            "caption": "Asing jual bersih Rp106 triliun tahun ini, tapi tiap lembarnya ada yang beli 👀\nPembelinya investor lokal, nilainya persis sama.\n"
                       "Kamu di pihak penjual atau pembeli?\n\n#ihsg #investorasing #saham #investasi #valuid",
            "judul_cover": "Asing jual **Rp106 T**, siapa yang beli?"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "jual bersih asing 2026", "big": "Rp106 T", "sub": "dibeli siapa?"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "pelabuhan", "bentuk": "panah"}, "arah": "Angka jual bersih asing lalu pertanyaan siapa pembelinya."},
            {"tpl": "hook", "data": {"kicker": "pembelinya", "big": "investor lokal", "sub": "senilai yang sama"}, "n": 3, "warna": "emas",
             "s3d": {"suasana": "bursa", "bentuk": "dua_arah"}, "arah": "Tiap transaksi punya penjual dan pembeli; uang ke asing, saham ke pemilik lokal."},
            {"tpl": "banding", "data": {"judul": "tiap Rp100 yang dijual asing", "rows": potong}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "pelabuhan", "bentuk": "potong", "bahan": "kaca", "kamera": 1}, "arah": "Rp100 jual asing dipotong jadi Rp93 dibeli asing lagi dan Rp7 dibeli lokal."},
            {"tpl": "hook", "data": {"kicker": "IHSG sejak awal 2026", "big": "-40%", "sub": "penjual lebih terburu-buru"}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "kota"}, "arah": "Harga turun karena penjual lebih terburu-buru daripada pembeli."},
            {"tpl": "daftar", "data": {"judul": "arti net sell asing", "ikon": "nomor", "items": [{"t": "Bukan uang yang menguap"}, {"t": "Saham pindah ke tangan lokal"},
                                                                                                {"t": "Di harga yang lebih rendah"}]},
             "n": 2, "warna": "emas", "s3d": {"suasana": "pilar"}, "arah": "Rangkum arti net sell."},
            _cta("Asing jual, kamu ikut keluar atau beli?", "keluar / beli"),
        ],
        "sumber": "Riset Phintraco Sekuritas data 2 Jan-11 Des 2026 (Warta Ekonomi, EmitenNews, Herald 13 Des 2026); siaran pers BEI 24 Des 2026 (Suara.com)",
        "hashtag": ["#ihsg", "#investorasing", "#saham"] + HASHTAG,
    }



# ------------------------------------------------------------------ pajak marketplace (riset harian 27 Des 2026)
def pajak_marketplace(rng):
    """Pungutan PPh 22 marketplace 0,5% dari omzet (PMK 37/2025 Pasal 8; berjalan 1 Oktober 2026 di Shopee, Tokopedia, Lazada, Blibli, siaran pers
    DJP 1 Okt 2026). Orang pribadi beromzet sampai Rp500 juta setahun tidak dipungut HANYA bila menyampaikan surat pernyataan (Pasal 6 ayat 2,
    Pasal 10 ayat 1a), dan surat itu wajib disampaikan kembali tiap awal tahun pajak (Pasal 6 ayat 5a, omzet tidak melebihi Rp4,8 miliar).
    Rp500 juta pertama orang pribadi dengan PPh final UMKM tidak dikenai PPh (PP 55/2022 Pasal 60 ayat 2, tetap berlaku setelah PP 20/2026; DJP
    29 Sep 2026). Batas Rp500 juta dihitung dari gabungan semua toko (DJP 28 Okt 2026). Tanpa surat, penjual yang berhak bebas bisa tetap
    terpotong (Opini Kemenkeu 15 Okt 2026). Contoh omzet Rp20 juta sebulan = asumsi; 0,5% x Rp20 juta = Rp100.000 sebulan, Rp1,2 juta setahun.
    Alur `dua_orang` (belum pernah dipakai)."""
    rows = [{"label": "Penjual A, kirim surat pernyataan", "nilai": 0.02, "teks": "Rp0", "warna": "hijau"},
            {"label": "Penjual B, tanpa surat", "nilai": 1.2, "teks": "Rp1,2 jt", "warna": "merah", "sorot": True}]
    return {
        "topik": "pajak_marketplace", "judul": "Omzet sama, potongan pajaknya beda",
        "fakta": {"tarif": "0,5% dari omzet (peredaran bruto), bukan dari untung, dipungut marketplace (PMK 37/2025 Pasal 8)",
                  "mulai": "1 Oktober 2026 oleh Shopee, Tokopedia, Lazada, Blibli (siaran pers DJP 1 Oktober 2026)",
                  "omzet_contoh": "Rp20 juta sebulan (asumsi contoh), setahun Rp240 juta",
                  "potongan_sebulan_tanpa_surat": "0,5% x Rp20 juta = Rp100.000", "potongan_setahun_tanpa_surat": "Rp1,2 juta",
                  "potongan_dengan_surat": "Rp0, tidak dipungut",
                  "bebas_pajak": "Rp500 juta pertama omzet setahun orang pribadi dengan PPh final UMKM tidak dikenai PPh (PP 55/2022 Pasal 60 ayat 2, tetap setelah PP 20/2026)",
                  "syarat_tidak_dipungut": "orang pribadi beromzet sampai Rp500 juta setahun DAN menyampaikan surat pernyataan ke marketplace (PMK 37/2025 Pasal 6 ayat 2, Pasal 10 ayat 1a)",
                  "berlaku_surat": "surat pernyataan wajib disampaikan kembali tiap awal tahun pajak (Pasal 6 ayat 5a), jadi surat 2026 harus diperbarui Januari 2027",
                  "batas_gabungan": "batas Rp500 juta dihitung dari gabungan semua toko, bukan per toko (DJP)",
                  "bukan_pajak_baru": "pungutan ini cara pungut baru, bisa jadi kredit pajak atau bagian pelunasan PPh final (DJP); surat diunggah lewat fitur marketplace (Opini Kemenkeu 15 Okt 2026)"},
        "penjelasan": {
            "inti": "Penjual kecil di marketplace bebas potongan 0,5% hanya kalau mengirim surat pernyataan omzet, dan surat itu harus dikirim lagi tiap awal tahun.",
            "dugaan": "Omzet di bawah Rp500 juta otomatis tidak dipotong pajak marketplace.",
            "contoh": "Dua penjual sama-sama beromzet Rp20 juta sebulan. A mengirim surat pernyataan, potongannya Rp0. B tidak, dipotong 0,5% atau Rp100.000 "
                      "sebulan, Rp1,2 juta setahun, padahal omzet setahunnya masih jauh di bawah Rp500 juta.",
            "sebab": "Marketplace tidak tahu total omzetmu di semua toko. Tanpa surat pernyataan, ia wajib memotong 0,5% dari tiap penjualan, "
                     "dan surat itu hanya berlaku untuk satu tahun pajak.",
            "arti": "Pembebasan Rp500 juta tidak berjalan sendiri: yang lupa memperbarui suratnya di Januari ikut dipotong walau pajaknya nol."},
        "naskah_tetap": {
            "alur": "dua_orang",
            "adegan": [
                ["Misalnya ada dua penjual online, omzetnya sama **Rp20 juta** sebulan.", "Yang satu dipotong **Rp100.000** tiap bulan, yang satu lagi **Rp0**."],
                ["Bedanya cuma satu: penjual A mengunggah **surat pernyataan omzet** di akun tokonya.", "Penjual B tidak, jadi marketplace memotong **0,5%** dari omzetnya, bukan dari untungnya.",
                 "Setahun, potongan penjual B jadi **Rp1,2 juta**."],
                ["Padahal dengan pajak UMKM, **Rp500 juta** pertama omzet setahun tidak kena pajak.", "Tapi marketplace tidak tahu omzetmu di toko lain.",
                 "Tanpa surat itu, ia **wajib memotong** dari tiap penjualan."],
                ["Yang sering terlewat: surat ini cuma berlaku **satu tahun**.", "Tiap awal tahun pajak harus dikirim lagi, jadi surat yang dikirim tahun 2026 tidak berlaku lagi mulai **Januari 2027**.",
                 "Batas **Rp500 juta** juga dihitung dari gabungan semua toko, bukan per toko."],
                ["Potongan **0,5%** ini bukan pajak tambahan: ia dihitung sebagai cicilan pajakmu sendiri.", "Tapi bebasnya **tidak jalan sendiri**: yang lupa memperbarui surat ikut dipotong."],
                ["Kamu jualan di berapa marketplace? **Tulis di komen**."]],
            "caption": "Omzet sama-sama Rp20 juta sebulan, tapi yang satu dipotong Rp100.000, yang satu Rp0 🧾\nBedanya cuma satu surat, dan surat itu harus dikirim lagi tiap Januari.\n"
                       "Kamu jualan di berapa marketplace?\n\n#pajakmarketplace #umkm #jualanonline #pajak #valuid",
            "judul_cover": "Omzet sama, **potongannya beda**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "omzet sama Rp20 juta sebulan", "big": "Rp100.000 vs Rp0", "sub": "potongan tiap bulan"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "gudang", "bentuk": "dua_arah"}, "arah": "Dua penjual beromzet sama, potongannya berbeda."},
            {"tpl": "banding", "data": {"judul": "potongan setahun, omzet sama", "rows": rows}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "gudang", "bentuk": "timbangan", "kamera": 1}, "arah": "Satu surat membedakan Rp0 dan Rp1,2 juta setahun."},
            {"tpl": "hook", "data": {"kicker": "omzet setahun tidak kena pajak", "big": "Rp500 juta", "sub": "pertama, pajak UMKM"}, "n": 3, "warna": "hijau",
             "s3d": {"suasana": "pilar"}, "arah": "Rp500 juta pertama bebas, tetapi marketplace tidak tahu omzet di toko lain."},
            {"tpl": "daftar", "data": {"judul": "surat pernyataan omzet", "ikon": "nomor", "items": [{"t": "Berlaku satu tahun pajak"}, {"t": "Dikirim lagi tiap Januari"},
                                                                                                  {"t": "Batas dihitung gabungan semua toko"}]},
             "n": 3, "warna": "emas", "s3d": {"suasana": "arsip"}, "arah": "Surat berlaku setahun, dihitung gabungan semua toko."},
            {"tpl": "hook", "data": {"kicker": "potongan marketplace", "big": "0,5%", "sub": "bebasnya tidak otomatis"}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "brankas"}, "arah": "Bukan pajak baru, tetapi pembebasan tidak berjalan sendiri."},
            _cta("Kamu jualan di berapa marketplace?", "angka"),
        ],
        "sumber": "PMK 37/2025 Pasal 6, 8, 10 (peraturan.bpk.go.id, jdih.kemenkeu.go.id); siaran pers DJP 1 Okt 2026; DJP pajak.go.id 29 Sep, 28 Okt, 12 Nov 2026; "
                  "PP 55/2022 Pasal 60 ayat 2 jo. PP 20/2026; Opini Kemenkeu 22 Sep dan 15 Okt 2026",
        "hashtag": ["#pajakmarketplace", "#umkm"] + HASHTAG,
    }

# ------------------------------------------------------------------ angka viral yang diluruskan (permintaan pemilik 27 Des 2026 14:02)
def juara_judol(rng):
    """Peringkat judol dan pinjol yang viral dihitung ulang per penduduk. Pemain judol 2025 (PPATK, dikutip ANTARA; GoodStats, Cryptowave, Pojoksatu,
    Info Aceh Timur Nov-Des 2026): Jabar 2.927.602 = 5,77% penduduk, urutan 7; Sumatera Selatan 645.228 = 7,23%, urutan 1; Jambi 7,19%.
    Pinjaman daring Des 2025 (OJK, Statistik LPBBTI; Databoks, Trenasia): Jabar Rp23,94 T, DKI Jakarta Rp15,62 T. Penduduk 2025 dari jumlah pemain dibagi
    persentasenya: Jabar 50,7 juta, Jakarta 10,7 juta (cocok dengan BPS 2026: 51,16 dan 10,67 juta). Utang per penduduk = hitungan sendiri:
    23,94 T / 50,7 jt = Rp472 ribu; 15,62 T / 10,7 jt = Rp1,46 juta; 3,1 kali. Orangnya tidak dihakimi: yang dibahas cara membaca peringkat."""
    judol = [{"label": "Jawa Barat, urutan 7", "nilai": 5.77, "teks": "sekitar 6", "warna": "biru"},
             {"label": "Sumatera Selatan, urutan 1", "nilai": 7.23, "teks": "lebih dari 7", "warna": "merah", "sorot": True}]
    utang = [{"label": "Jawa Barat, per penduduk", "nilai": 0.472, "teks": "Rp470 rb", "warna": "biru"},
             {"label": "Jakarta, per penduduk", "nilai": 1.46, "teks": "Rp1,5 jt", "warna": "merah", "sorot": True}]
    return {
        "topik": "juara_judol", "judul": "Jabar juara judol, tapi coba dibagi penduduk",
        "fakta": {"pemain_judol_jabar": "2,9 juta orang pada 2025, terbanyak di Indonesia", "penduduk_jabar": "sekitar 51 juta, terbanyak di Indonesia",
                  "per_100_penduduk_jabar": "sekitar 6 orang (5,77%), urutan ketujuh", "per_100_penduduk_sumsel": "lebih dari 7 orang (7,23%), urutan pertama",
                  "utang_pinjol_jabar": "hampir Rp24 triliun, terbesar di Indonesia (Desember 2025)", "utang_per_penduduk_jabar": "sekitar Rp470.000",
                  "utang_per_penduduk_jakarta": "sekitar Rp1,5 juta, tiga kali Jawa Barat"},
        "penjelasan": {
            "inti": "Jawa Barat nomor satu di jumlah pemain judol dan utang pinjol terutama karena penduduknya terbanyak. Dibagi jumlah penduduk, juaranya provinsi lain.",
            "dugaan": "Jabar juara judol, berarti orang Jabar paling suka judi.",
            "contoh": "Dari tiap 100 penduduk, di Jabar sekitar 6 yang main judol (urutan ketujuh), di Sumatera Selatan lebih dari 7 (urutan pertama). "
                      "Utang pinjol per penduduk: Jabar sekitar Rp470.000, Jakarta sekitar Rp1,5 juta.",
            "sebab": "Provinsi berpenduduk terbanyak hampir selalu juara di hitungan jumlah. Yang adil adalah membaginya dengan jumlah penduduk.",
            "arti": "Sebelum percaya peringkat daerah, cek dulu apakah angkanya sudah dibagi jumlah penduduk."},
        "naskah_tetap": {
            "alur": "penyelidikan",
            "adegan": [
                ["Jawa Barat lagi disebut **juara judi online**, pemainnya **2,9 juta orang**.", "Tapi benarkah orang Jabar **paling doyan** judi online?"],
                ["Dugaan pertama: pemainnya terbanyak, berarti warganya paling kecanduan.", "Masalahnya, penduduk Jabar juga **terbanyak** se-Indonesia, sekitar **51 juta orang**.",
                 "Provinsi paling ramai hampir pasti juara di hitungan **jumlah** apa pun."],
                ["Coba hitung ulang: dari tiap **seratus** warga Jabar, yang main sekitar **6 orang**, urutan **ketujuh**.",
                 "Nomor satunya justru **Sumatera Selatan**, lebih dari **7 orang** per seratus."],
                ["Pinjol juga begitu: utang warga Jabar terbesar, hampir **Rp24 triliun**.", "Nah, coba angka itu dibagi ke **semua penduduknya**."],
                ["Di Jawa Barat jatuhnya sekitar **Rp470.000** per orang.", "Di Jakarta sekitar **Rp1,5 juta** per orang, **tiga kali** lipatnya."],
                ["Bukan berarti Jabar aman, **2,9 juta orang** itu tetap banyak.", "Tapi terbanyak **belum tentu** paling parah.",
                 "Jadi tiap lihat peringkat daerah, tanya dulu: sudah **dibagi penduduknya** belum?"],
                ["Menurutmu provinsimu urutan berapa? **Tulis di komen**."]],
            "caption": "Jabar juara judol dan pinjol? Coba dibagi jumlah penduduk dulu, plot twist 👀\nJuara judolnya pindah ke Sumatera, juara utang pinjolnya pindah ke Jakarta.\n"
                       "Provinsimu kira-kira urutan berapa?\n\n#judol #pinjol #jawabarat #keuanganpribadi #valuid",
            "judul_cover": "Jabar juara judol? **Hitung ulang**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pemain judi online Jawa Barat", "big": "2,9 juta", "sub": "paling doyan judi?"}, "n": 2, "warna": "merah",
             "nyata": {"jenis": "klip", "pasti": [54607], "maksud": "mesin slot, rolet, atau dadu yang berputar, atau HP menyala di tempat gelap; suasana waswas, tanpa wajah",
                       "cari": ["slot machine", "roulette wheel", "smartphone dark", "dice rolling"]},
             "s3d": {"suasana": "kota"}, "arah": "Jabar disebut juara judol. Benarkah warganya paling doyan?"},
            {"tpl": "hook", "data": {"kicker": "penduduk Jawa Barat", "big": "51 juta", "sub": "terbanyak se-Indonesia"}, "n": 3, "warna": "emas",
             "nyata": {"jenis": "foto", "gaya": "sobek", "pasti": [1948146, 6839388, 4660555], "maksud": "kota, permukiman padat, atau jalan ramai di Indonesia dari jauh, tanpa orang dari dekat dan tanpa anak",
                       "cari": ["bandung city", "jakarta traffic", "jakarta skyline", "indonesia village houses", "java indonesia city"]},
             "s3d": {"suasana": "kota"}, "arah": "Jumlah terbanyak wajar karena penduduknya terbanyak."},
            {"tpl": "banding", "data": {"judul": "dari tiap 100 penduduk, yang main judol", "rows": judol}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "arsip", "bentuk": "seratus"}, "arah": "Per 100 penduduk: Jabar sekitar 6, Sumatera Selatan lebih dari 7."},
            {"tpl": "hook", "data": {"kicker": "utang pinjol Jawa Barat", "big": "Rp24 T", "sub": "coba dibagi penduduknya"}, "n": 2, "warna": "emas",
             "nyata": {"jenis": "foto", "gaya": "tumpuk", "pasti": [3431769, 7304261, 7406000], "cari": ["rupiah", "indonesian money", "rupiah banknotes", "indonesia currency"]},
             "s3d": {"suasana": "brankas"}, "arah": "Utang pinjol Jabar juga terbesar secara jumlah."},
            {"tpl": "banding", "data": {"judul": "utang pinjol per penduduk", "rows": utang}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "brankas", "bentuk": "rebah"}, "arah": "Per penduduk, Jakarta tiga kali Jawa Barat."},
            {"tpl": "hook", "data": {"kicker": "sebelum percaya peringkat", "big": "bagi penduduk", "sub": "terbanyak belum tentu paling parah"}, "n": 3, "warna": "hijau",
             "nyata": {"jenis": "klip", "pasti": [155109], "maksud": "kota atau jalan ramai di Indonesia",
                       "cari": ["jakarta city", "indonesia city", "bandung", "jakarta traffic"]},
             "s3d": {"suasana": "langit"}, "arah": "Terbanyak belum tentu paling parah."},
            _cta("Provinsimu urutan berapa?", "Sumsel / Jakarta"),
        ],
        "sumber": "PPATK 2025 lewat ANTARA, GoodStats, Pojoksatu, Info Aceh Timur; OJK Statistik LPBBTI Desember 2025 lewat Databoks dan Trenasia; BPS",
        "hashtag": ["#judol", "#pinjol"] + HASHTAG,
    }


def arisan_terakhir(rng):
    """Arisan setoran sama rata: yang dapat duluan berutang ke yang belum dapat, dan yang dapat terakhir menanggung risiko paling besar. Hitungan sendiri,
    tanpa asumsi: 12 orang x Rp1 juta. Bubar sesudah kocokan bulan ke-11: penerima pertama setor 11, dapat 12 = lebih Rp1 juta; penerima terakhir setor 11,
    dapat 0 = hilang Rp11 juta. Rina dan Dewi orang contoh. Naskah v1 dan v2 (rugi bunga Rp660.000) ditolak juri meja.py: temuannya sudah diketahui investor."""
    nasib = [{"label": "Rina, dapat pertama", "nilai": 1, "teks": "+Rp1 juta", "warna": "hijau"},
             {"label": "Dewi, dapat terakhir", "nilai": 11, "teks": "-Rp11 juta", "warna": "merah", "sorot": True}]
    return {
        "topik": "arisan_terakhir", "judul": "Siapa yang paling kena kalau arisan bubar",
        "fakta": {"anggota": "12 orang (contoh)", "setoran": "Rp1 juta per bulan, sama rata", "dapat_sekali_kocok": "Rp12 juta",
                  "Rina_dapat_pertama": "baru setor Rp1 juta, sudah pegang Rp12 juta; Rp11 juta di antaranya uang teman-temannya",
                  "Dewi_dapat_terakhir": "sampai bulan ke-11 sudah setor Rp11 juta dan belum pegang apa pun",
                  "bubar_di_bulan_kesebelas": "Rina setor Rp11 juta dan sudah dapat Rp12 juta, jadi masih lebih Rp1 juta; Dewi setor Rp11 juta dan dapat Rp0, jadi hilang Rp11 juta",
                  "jaminan": "tidak ada jaminan dan tidak ada bunga"},
        "penjelasan": {
            "inti": "Di arisan, yang dapat duluan sebenarnya berutang ke yang belum dapat. Yang dapat paling akhir menanggung risiko paling besar kalau ada yang kabur atau arisannya bubar.",
            "dugaan": "Dapat terakhir itu cuma kurang hoki, hasilnya toh sama.",
            "contoh": "12 orang setor Rp1 juta per bulan. Rina dapat pertama, Dewi dapat terakhir. Kalau bubar di bulan ke-11, Rina masih lebih Rp1 juta, Dewi hilang Rp11 juta.",
            "sebab": "Uang yang dibawa pulang penerima awal berasal dari setoran orang yang belum dapat, tanpa bunga dan tanpa jaminan. Makin belakang giliranmu, makin banyak uangmu yang masih dipegang orang lain.",
            "arti": "Urutan arisan bukan soal hoki, tetapi soal siapa yang menanggung risiko. Dapat belakangan di grup yang tidak dikenal paling berbahaya."},
        "naskah_tetap": {
            "alur": "dua_orang",
            "adegan": [
                ["Di arisanmu ada satu orang yang **paling kena** kalau ada yang kabur.", "Dan biasanya dia **nggak sadar**."],
                ["Misalnya **12 orang** setor **Rp1 juta** tiap bulan, lalu gantian bawa pulang semuanya.", "Bulan pertama, **Rina** yang dapat."],
                ["Rina baru setor **Rp1 juta**, tapi pulang bawa **Rp12 juta**.", "Yang **Rp11 juta** itu uang teman-temannya, jadi Rina sebenarnya baru saja **ngutang**."],
                ["Nah, **Dewi** kebagian paling akhir.", "Sebelas bulan dia setor, total **Rp11 juta**, dan belum pegang apa-apa.", "Uangnya dipegang orang lain, tanpa bunga dan **tanpa jaminan**."],
                ["Sekarang bayangkan arisannya **bubar** di bulan kesebelas.", "Rina masih lebih **Rp1 juta**, karena dia sudah dapat duluan.", "Dewi? Hilang **Rp11 juta**."],
                ["Setorannya sama persis, tapi yang satu untung, yang satu **habis**.", "Jadi dapat belakangan di grup yang **nggak kamu kenal** itu paling berbahaya."],
                ["Siapa yang dapat **paling akhir** di arisanmu? Kirim ini ke dia."]],
            "caption": "Dapat arisan paling akhir itu bukan soal hoki. Dia yang paling kena kalau grupnya bubar 😬\n"
                       "Setorannya sama, nasibnya bisa beda jauh banget.\nDi grupmu siapa yang dapat paling akhir?\n\n#arisan #keuanganpribadi #literasikeuangan #valuid",
            "judul_cover": "Arisan bubar, siapa yang **habis**?"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "kalau ada yang kabur", "big": "siapa yang kena?", "sub": "biasanya dia nggak sadar"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "ruang", "bentuk": "lingkaran", "arah": 0, "kamera": 2}, "arah": "Ada satu orang yang paling kena kalau arisan bermasalah."},
            {"tpl": "hook", "data": {"kicker": "12 orang x Rp1 juta", "big": "Rp12 juta", "sub": "gantian tiap bulan"}, "n": 2, "warna": "emas",
             "nyata": {"jenis": "foto", "gaya": "kliping", "maksud": "uang kertas rupiah, kalender, amplop uang, atau gulungan kertas undian; tanpa wajah orang",
                       "cari": ["indonesian rupiah", "calendar", "envelope money", "lottery paper jar"]},
             "s3d": {"suasana": "ruang"}, "arah": "Aturan mainnya, lalu Rina dapat di bulan pertama."},
            {"tpl": "hook", "data": {"kicker": "Rina, dapat pertama", "big": "Rp11 juta", "sub": "uang teman-temannya"}, "n": 2, "warna": "hijau",
             "s3d": {"suasana": "kota", "bentuk": "lingkaran", "arah": 1, "kamera": 0}, "arah": "Penerima pertama memegang uang anggota lain, artinya berutang."},
            {"tpl": "hook", "data": {"kicker": "Dewi, dapat terakhir", "big": "tanpa jaminan", "sub": "uangnya dipegang orang lain"}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "brankas", "bentuk": "lingkaran", "arah": -1, "kamera": 1}, "arah": "Penerima terakhir setor 11 bulan tanpa memegang uang."},
            {"tpl": "banding", "data": {"judul": "kalau bubar di bulan ke-11", "rows": nasib}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "arsip", "bentuk": "tabung"}, "arah": "Rina lebih Rp1 juta, Dewi hilang Rp11 juta."},
            {"tpl": "hook", "data": {"kicker": "setoran sama persis", "big": "urutan = risiko", "sub": "bukan soal hoki"}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "langit", "bentuk": "pendulum"}, "arah": "Dapat belakangan di grup yang tidak dikenal paling berbahaya."},
            _cta("Siapa yang dapat paling akhir?", "kirim ke dia"),
        ],
        "sumber": "hitungan sendiri dari contoh 12 orang x Rp1 juta",
        "hashtag": ["#arisan"] + HASHTAG,
    }


def jatuh_80(rng):
    """Saham yang sudah jatuh 80% dari puncak: hampir sama banyak yang terbelah dua lagi dan yang naik dua kali lipat. Hitungan sendiri 27 Des 2026
    (pipeline/hitung_jatuh80.py, data/jatuh80.json): 914 saham BEI yang terbaca, 2000 sampai 23 Des 2026; 618 pernah jatuh 80%; 316 di antaranya kemudian
    tinggal separuh lagi; mana yang lebih dulu: 291 naik dua kali lipat, 258 tinggal separuh, 69 belum keduanya. Tanpa harga beli di bawah Rp50: 281 dari 540.
    Saham yang sudah dihapus dari bursa tidak ikut, jadi kenyataannya kemungkinan lebih buruk. Naskah v1 sampai v3 (hitungan saja) ditolak juri: bukan temuan."""
    bursa = [{"label": "Pernah jatuh 80%", "nilai": 618, "teks": "618", "warna": "emas"},
             {"label": "Lalu kebelah dua lagi", "nilai": 316, "teks": "316", "warna": "merah", "sorot": True}]
    uang = [{"label": "Kamu beli", "nilai": 200, "teks": "Rp200", "warna": "emas"}, {"label": "Turun lagi", "nilai": 100, "teks": "Rp100", "warna": "merah"},
            {"label": "Sisa", "nilai": 100, "teks": "Rp100", "warna": "merah", "sorot": True}]
    duluan = [{"label": "Naik dua kali lipat", "nilai": 291, "teks": "291 saham", "warna": "hijau"}, {"label": "Kebelah dua", "nilai": 258, "teks": "258 saham", "warna": "merah", "sorot": True}]
    return {
        "topik": "jatuh_80", "judul": "Saham sudah jatuh 80%, lebih dari separuhnya terbelah dua lagi",
        "fakta": {"saham_dicek": "914 saham di bursa kita, data harga sejak tahun 2000", "pernah_jatuh_80": "618 saham pernah jatuh 80% dari puncaknya",
                  "terbelah_dua_lagi": "316 dari 618 saham itu kemudian harganya tinggal separuh lagi, lebih dari separuhnya",
                  "yang_duluan": "291 saham naik dua kali lipat duluan, 258 saham kebelah dua duluan, hampir sama banyak",
                  "contoh": "harga puncak Rp1.000, beli di Rp200, turun Rp100 lagi = setengah uang hilang",
                  "sebab": "harga mengikuti kondisi perusahaan, bukan besarnya penurunan; kalau laba terus menyusut, harga yang sudah rendah pun masih kemahalan (penjelasan umum, bukan hasil hitungan)"},
        "penjelasan": {
            "inti": "Lebih dari separuh saham yang sudah jatuh 80% kemudian jatuh separuh lagi, jadi harga yang sudah jatuh dalam bukan tanda aman.",
            "dugaan": "Sudah jatuh 80%, sisa turunnya tinggal sedikit.",
            "contoh": "Harga puncak Rp1.000, beli di Rp200. Turun Rp100 lagi terlihat kecil dari puncak, tetapi itu setengah uang pembelinya.",
            "sebab": "Harga mengikuti kondisi perusahaan, bukan besarnya penurunan. Kalau laba terus menyusut, harga yang sudah jatuh jauh pun masih bisa kemahalan, lalu turun lagi.",
            "arti": "Peluang naik dua kali lipat dan terbelah dua hampir sama, seperti lempar koin. Yang perlu dicari adalah alasan harganya jatuh."},
        "naskah_tetap": {
            "alur": "penyelidikan",
            "adegan": [
                ["Lebih dari separuh saham yang udah jatuh **80%**, ternyata **kebelah dua lagi**.", "Padahal yang beli pasti mikir, ini udah **paling bawah**."],
                ["Aku cek **914 saham** di bursa kita, dan **618** pernah jatuh sedalam itu.", "Habis itu, **316** di antaranya masih tinggal separuh lagi."],
                ["Kenapa bisa? Karena harga ngikutin **kondisi perusahaannya**, bukan udah turun berapa.", "Kalau labanya terus menyusut, harga **Rp200** pun masih kemahalan.", "Begitu turun ke **Rp100**, **setengah uangmu** hilang."],
                ["Terus yang balik naik ada nggak? Ada, **291 saham** naik dua kali lipat duluan.", "Tapi **258 saham** kebelah dua duluan, jadi hampir kayak **lempar koin**."],
                ["Makanya jatuh dalam itu **bukan diskon**.", "Kalau kamu nggak tahu **kenapa** dia jatuh, kamu cuma ikut lempar koinnya."],
                ["Punya teman yang hobi **nyerok** saham jatuh? Kirim ini sebelum dia nyerok lagi."]],
            "caption": "\"Udah turun 80%, mau turun ke mana lagi?\" Ke setengahnya lagi, bestie 😭\n"
                       "Aku cek 914 saham, dan hasilnya hampir kayak lempar koin.\nPernah nyerok terus makin dalam? Cerita dong.\n\n#saham #investorpemula #belajarsaham #valuid",
            "judul_cover": "Udah jatuh 80%, masih **kebelah dua**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "saham yang udah jatuh 80%", "big": "kebelah dua lagi", "sub": "lebih dari separuhnya"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "kota", "bentuk": "runtuh", "kamera": 2}, "arah": "Lebih dari separuh saham yang sudah jatuh 80% masih jatuh separuh lagi."},
            {"tpl": "banding", "data": {"judul": "dari 914 saham di bursa", "rows": bursa}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "bursa", "bentuk": "tabung"}, "arah": "618 pernah jatuh 80%, 316 di antaranya terbelah dua lagi."},
            {"tpl": "banding", "data": {"judul": "dulu harganya Rp1.000", "rows": uang}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "brankas", "bentuk": "potong", "bahan": "kaca"}, "arah": "Laba terus menyusut, harga Rp200 masih kemahalan, turun ke Rp100."},
            {"tpl": "banding", "data": {"judul": "mana yang duluan?", "rows": duluan}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "langit", "bentuk": "timbangan"}, "arah": "Hampir sama banyak yang naik dua kali lipat dan yang terbelah dua."},
            {"tpl": "hook", "data": {"kicker": "sebelum beli, tanya", "big": "kenapa jatuh?", "sub": "bukan udah jatuh berapa"}, "n": 2, "warna": "hijau",
             "nyata": {"jenis": "foto", "gaya": "kliping", "pasti": [5245329, 1863880, 1853262], "maksud": "grafik harga saham di layar atau koran, kaca pembesar, laporan keuangan; tanpa wajah orang",
                       "cari": ["stock chart screen", "magnifying glass newspaper", "financial newspaper stock", "financial report paper"]},
             "s3d": {"suasana": "ruang"}, "arah": "Cari alasan harganya jatuh."},
            _cta("Hobi nyerok saham jatuh?", "kirim ke temanmu"),
        ],
        "sumber": "hitungan sendiri dari harga penutupan 914 saham BEI, 2000 sampai 23 Des 2026",
        "hashtag": ["#saham"] + HASHTAG,
    }


def bunga_lps(rng):
    """Bunga simpanan di atas tingkat bunga penjaminan (TBP) LPS: SELURUH simpanan (pokok dan bunga) tidak dijamin, bukan hanya kelebihan bunganya.
    Fakta dicek 28 Des 2026 (riset harian):
    - TBP 1 Des 2026 sampai 31 Jan 2027: bank umum rupiah 4,25%, BPR 6,50%, valas 2,00% (lps.go.id beranda; ANTARA, Kompas, Bisnis 30 Nov 2026; RDK LPS 23 Nov 2026).
    - Bunga di atas TBP = pihak yang diuntungkan secara tidak wajar, klaim tidak layak bayar; pemberian uang dari bank terkait penghimpunan dana
      (cashback) diperhitungkan sebagai bunga (PLPS 1/2023 tentang Program Penjaminan Simpanan; FAQ lps.go.id: "tidak dijamin oleh LPS secara keseluruhan
      (baik pokok maupun bunga)"). Batas Rp2 miliar per nasabah per bank (PLPS 1/2023 Pasal 29).
    - 20 BPR/BPRS dicabut izin usahanya oleh OJK sepanjang 2026 sampai 18 Des 2026 (CNBC Indonesia 25 Des 2026; Literasi Hukum 27 Des 2026; 19 per 17 Des
      menurut Warta Ekonomi dan Herald 19 Des 2026).
    Contoh deposito Rp100 juta bunga 7% di BPR = hitungan sendiri. TBP berlaku sampai 31 Jan 2027: produksi sesudah itu wajib cek ulang angkanya."""
    m, r, tbp = 100e6, 7.0, 6.5
    lebih = m * (r - tbp) / 100   # Rp500.000 setahun
    batas = [{"label": "Bank umum", "nilai": 4.25, "teks": "4,25%", "warna": "biru"},
             {"label": "BPR", "nilai": 6.5, "teks": "6,5%", "warna": "emas"},
             {"label": "Bunga yang ditawarkan", "nilai": r, "teks": "7%", "warna": "merah", "sorot": True}]
    tukar = [{"label": "Tambahan bunga setahun", "nilai": lebih, "teks": rp(lebih), "warna": "hijau"},
             {"label": "Jaminan yang dilepas", "nilai": m, "teks": rp(m), "warna": "merah", "sorot": True}]
    return {
        "topik": "bunga_lps", "judul": "Bunga deposito kelewat tinggi, jaminan LPS hilang semua",
        "fakta": {"jaminan": "simpanan di bank dijamin LPS paling banyak Rp2 miliar per nasabah per bank",
                  "batas_bunga": "tingkat bunga penjaminan LPS 1 Desember 2026 sampai 31 Januari 2027: bank umum 4,25%, BPR 6,5% setahun",
                  "aturan": "bunga di atas batas itu: seluruh simpanan, pokok dan bunga, tidak dijamin LPS, bukan hanya kelebihannya",
                  "alasan_resmi": "menurut aturan LPS, nasabah yang dapat bunga di atas batas dianggap diuntungkan secara tidak wajar",
                  "cashback": "cashback atau uang lain dari bank untuk simpanan dihitung sebagai bunga",
                  "bank_tutup": "20 BPR dicabut izin usahanya oleh OJK sepanjang 2026, sampai 18 Desember",
                  "contoh": f"deposito Rp100 juta di BPR berbunga 7%, batasnya 6,5%: tambahan bunga 0,5% = {rp(lebih)} setahun, jaminan Rp100 juta lepas",
                  "sebab": "batas bunga mengikuti bunga pasar; bank yang menawarkan jauh di atasnya sedang berani membayar mahal untuk dana, dan LPS tidak mau ikut menanggung taruhan itu (penjelasan umum, bukan kutipan LPS)"},
        "penjelasan": {
            "inti": "Kalau bunga simpananmu melewati batas LPS, seluruh simpanan itu tidak dijamin, bukan cuma kelebihan bunganya.",
            "dugaan": "Semua uang di bank dijamin LPS sampai Rp2 miliar, jadi pilih bunga paling tinggi saja.",
            "contoh": f"Deposito Rp100 juta di BPR berbunga 7%, batasnya 6,5%. Tambahannya cuma {rp(lebih)} setahun, tapi kalau banknya tutup, Rp100 juta itu tidak dijamin.",
            "sebab": "Aturan LPS menganggap bunga di atas batas sebagai keuntungan tidak wajar, jadi simpanan itu keluar dari penjaminan seluruhnya.",
            "arti": "Bunga di atas batas bukan bonus gratis: itu harga untuk melepas jaminan uangmu. Dan bank kecil yang tutup itu nyata, 20 BPR sepanjang 2026."},
        "naskah_tetap": {
            "alur": "tabrakan",
            "adegan": [
                ["Deposito **Rp100 juta** di bank, banknya tutup, LPS **nggak ganti sepeser pun**.", "Padahal LPS jamin sampai **Rp2 miliar**, jauh di atas uangnya."],
                ["Sekarang batas bunga yang dijamin **4,25%** di bank umum, dan **6,5%** di BPR.", "Deposito tadi ada di BPR yang nawarin **7%**."],
                ["Lewat **0,5%** aja, yang lepas bukan kelebihannya, tapi **seluruh simpanan**, pokok sama bunganya.",
                 "Itu bunyi aturannya: bunga segitu dianggap **untung yang nggak wajar**."],
                [f"Coba hitung: tambahan bunganya cuma **{rp(lebih)}** setahun.",
                 f"Jadi kamu nukar jaminan **Rp100 juta** sama tambahan **{rp(lebih)}**."],
                ["Dan bank tutup itu bukan cerita lama: sepanjang 2026, **20 BPR** dicabut izinnya.",
                 "Bunga di atas batas itu **bukan bonus**, itu harga buat ngelepas jaminanmu."],
                ["Punya orang tua yang hobi pindah deposito cari **bunga paling tinggi**? Kirim ini ke mereka."]],
            "caption": "Deposito Rp100 juta, bunga 7%, eh pas banknya tutup nggak diganti sepeser pun 😶\n"
                       "Lewat batas bunga LPS dikit aja, yang lepas jaminannya semua, bukan cuma kelebihannya.\n"
                       "Kamu pernah cek bunga depositomu di bawah batas atau belum?\n\n#deposito #lps #tabungan #valuid",
            "judul_cover": "Bunga **7%**, jaminan **Rp0**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "deposito Rp100 juta", "big": "nggak dijamin", "sub": "padahal di bank"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "brankas", "bentuk": "retakan", "kamera": 1}, "arah": "Dijamin sampai Rp2 miliar, tapi deposito Rp100 juta ini tidak dijamin."},
            {"tpl": "banding", "data": {"judul": "batas bunga yang dijamin", "rows": batas}, "n": 3, "warna": "emas",
             "s3d": {"suasana": "pilar", "bentuk": "menara"}, "arah": "Batas 4,25% bank umum, 6,5% BPR; tawaran 7% melewati batas."},
            {"tpl": "hook", "data": {"kicker": "lewat batas sedikit", "big": "lepas semua", "sub": "pokok dan bunganya"}, "n": 3, "warna": "merah",
             "s3d": {"suasana": "arsip", "bentuk": "gerbang"}, "arah": "Lewat 0,5% saja, seluruh simpanan keluar dari penjaminan."},
            {"tpl": "banding", "data": {"judul": "yang kamu tukar", "rows": tukar}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "brankas", "bentuk": "timbangan"}, "arah": f"{rp(lebih)} setahun lawan jaminan Rp100 juta."},
            {"tpl": "angka", "data": {"label": "BPR dicabut izinnya sepanjang 2026", "nilai": 20, "teks": "20", "fmt": "num", "sub": "sampai 18 Desember"},
             "n": 2, "warna": "merah", "s3d": {"suasana": "kota", "bentuk": "tabung"}, "arah": "20 BPR ditutup tahun ini; bunga di atas batas bukan bonus."},
            _cta("Bunga depositomu di bawah batas LPS?", "kirim ke ortu"),
        ],
        "sumber": "LPS (lps.go.id, TBP 1 Des 2026-31 Jan 2027; FAQ; PLPS 1/2023); ANTARA, Kompas, Bisnis 30 Nov 2026; CNBC Indonesia 25 Des 2026; Literasi Hukum 27 Des 2026",
        "hashtag": ["#deposito", "#lps"] + HASHTAG,
        "izin_kata": ["dijamin"],
        "angka_pasti": True,  # 4,25% dan 6,5% adalah batas resmi; dibulatkan jadi 4% dan 7% ceritanya salah
    }


def naik_gaji_ter(rng):
    """Naik gaji Rp100.000, gaji bersih bulanan malah turun Rp30.000; setahun tetap untung Rp1.020.000.
    Fakta dicek 29 Des 2026 (riset harian), minimal dua sumber:
    - TER bulanan kategori A (TK/0, TK/1, K/0): di atas Rp11.600.000 s.d. Rp12.500.000 = 4%; di atas Rp12.500.000 s.d. Rp13.750.000 = 5%; tarif dikali penghasilan
      bruto sebulan (Lampiran PP 58/2023 di pajak.go.id; buku "Cermat Pemotongan PPh 21/26" DJP; IAI 24 Jan 2024; kawanpajak.com 19 Nov 2026).
    - Januari-November dipotong TER; Desember dihitung ulang setahun dengan tarif Pasal 17 (5% s.d. Rp60 juta, 15% di atasnya s.d. Rp250 juta) setelah biaya
      jabatan 5% (maks Rp6 juta setahun) dan PTKP TK/0 Rp54 juta (PMK 168/2023; DJP di Kompas 24 Nov 2026 dan CNBC Indonesia 16 Des 2026; akuntansimandiri.com 29 Nov 2026).
    Hitungan sendiri (TK/0, tanpa bonus, THR, dan iuran pensiun): Rp12.500.000 x 4% = Rp500.000; Rp12.600.000 x 5% = Rp630.000; bersih Rp12.000.000 lawan Rp11.970.000.
    Setahun: Rp150 juta - 6 juta - 54 juta = PKP 90 juta, pajak Rp7.500.000; Rp151,2 juta - 6 juta - 54 juta = PKP 91,2 juta, pajak Rp7.680.000.
    Selisih: gaji +Rp1.200.000, pajak +Rp180.000, bersih setahun +Rp1.020.000.
    Versi pertama topik ini (pph21_desember: potongan Desember membengkak) ditolak ruang naskah dua kali: temuannya sudah ramai dijelaskan DJP."""
    g0, g1 = 12_500_000, 12_600_000
    p0, p1 = g0 * 4 // 100, g1 * 5 // 100           # Rp500.000, Rp630.000
    b0, b1 = g0 - p0, g1 - p1                         # Rp12.000.000, Rp11.970.000
    def setahun(g):
        pkp = 12 * g - min(12 * g * 5 // 100, 6_000_000) - 54_000_000
        return 60_000_000 * 5 // 100 + (pkp - 60_000_000) * 15 // 100
    t0, t1 = setahun(g0), setahun(g1)                 # Rp7.500.000, Rp7.680.000
    naik_g, naik_t = 12 * (g1 - g0), t1 - t0          # Rp1.200.000, Rp180.000
    untung = naik_g - naik_t                          # Rp1.020.000
    turun = b0 - b1                                   # Rp30.000
    assert (p0, p1, b0 - b1, t0, t1, untung) == (500_000, 630_000, 30_000, 7_500_000, 7_680_000, 1_020_000)
    bersih = [{"label": "Gaji Rp12,5 juta, bersih", "nilai": b0, "teks": rp(b0), "warna": "hijau"},
              {"label": "Naik jadi Rp12,6 juta, bersih", "nilai": b1, "teks": rp(b1), "warna": "merah", "sorot": True}]
    potong = [{"label": "Pajak bulanan sebelum naik", "nilai": p0, "teks": rp(p0), "warna": "biru"},
              {"label": "Pajak bulanan sesudah naik", "nilai": p1, "teks": rp(p1), "warna": "merah", "sorot": True}]
    tarif = [{"label": "Sampai Rp12,5 juta", "nilai": 4, "teks": "4%", "warna": "biru"},
             {"label": "Lewat Rp12,5 juta", "nilai": 5, "teks": "5% dari semuanya", "warna": "merah", "sorot": True}]
    tahun = [{"label": "Gaji setahun nambah", "nilai": naik_g, "teks": rp(naik_g), "warna": "hijau", "sorot": True},
             {"label": "Pajak setahun nambah", "nilai": naik_t, "teks": rp(naik_t), "warna": "merah"}]
    return {
        "topik": "naik_gaji_ter", "judul": "Naik gaji Rp100.000, gaji bersih malah turun",
        "fakta": {"contoh": "karyawan lajang tanpa tanggungan, gaji Rp12,5 juta sebulan naik Rp100.000 jadi Rp12,6 juta, tanpa bonus, THR, dan iuran pensiun",
                  "tarif_bulanan": "pajak gaji Januari sampai November = gaji kotor sebulan x tarif bulanan bertingkat; sampai Rp12,5 juta 4%, di atas Rp12,5 juta sampai Rp13,75 juta 5%",
                  "potongan": f"Rp12,5 juta x 4% = {rp(p0)}; Rp12,6 juta x 5% = {rp(p1)}",
                  "bersih": f"gaji bersih {rp(b0)} jadi {rp(b1)}, turun {rp(turun)} sebulan",
                  "desember": "Desember kantor menghitung ulang pajak setahun dengan tarif progresif setelah biaya jabatan dan PTKP, lalu dikurangi potongan Januari sampai November",
                  "setahun": f"pajak setahun {rp(t0)} jadi {rp(t1)}: gaji setahun nambah {rp(naik_g)}, pajak setahun nambah {rp(naik_t)}",
                  "untung": f"setahun tetap lebih banyak {rp(untung)}",
                  "sebab": "tarif bulanan berlaku untuk seluruh gaji kotor, jadi lewat batas sedikit membuat semua gaji kena tarif lebih tinggi; tarif setahun hanya mengenakan tarif tinggi pada bagian di atas batasnya"},
        "penjelasan": {
            "inti": "Naik gaji sedikit bisa membuat gaji bersih bulanan turun, karena tarif pajak bulanan dikenakan ke seluruh gaji, tapi setahun tetap untung karena Desember dihitung ulang.",
            "dugaan": "Gaji naik, gaji bersih pasti ikut naik; atau sebaliknya, naik gaji bisa bikin rugi karena pajak.",
            "contoh": f"Gaji Rp12,5 juta naik Rp100.000. Pajak bulanan lompat dari {rp(p0)} ke {rp(p1)}, gaji bersih turun {rp(turun)}. Setahun gaji nambah {rp(naik_g)}, pajak cuma nambah {rp(naik_t)}.",
            "sebab": "Tarif bulanan bertingkat dikali seluruh gaji kotor, jadi lewat batas Rp12,5 juta semua gaji kena 5%. Di Desember pajak dihitung ulang dengan tarif setahun yang hanya mengenakan tarif tinggi pada bagian di atas batas.",
            "arti": f"Turunnya gaji bersih bulanan cuma sementara; setahun kenaikan Rp100.000 itu tetap jadi {rp(untung)} lebih banyak."},
        "naskah_tetap": {
            "alur": "penyelidikan",
            "adegan": [
                [f"Gajinya naik **Rp100.000**, eh bulan depannya gaji bersihnya malah **turun {rp(turun)}**.",
                 "Gajinya **Rp12,5 juta**, lajang, dan nggak ada potongan lain yang berubah."],
                ["Dugaan pertama, HRD salah hitung. Ternyata **nggak salah**.",
                 f"Potongan pajaknya memang lompat dari **{rp(p0)}** ke **{rp(p1)}**."],
                ["Pajak bulanan itu tarifnya bertingkat, dan tarifnya dikali **seluruh gaji kotor**.",
                 "Lewat dikit dari **Rp12,5 juta**, semua gajinya kena **5%**, bukan **4%** lagi."],
                ["Jadi naik gaji malah rugi? Tunggu Desember.",
                 "Di situ kantor ngitung ulang pajak setahun, dan tarif tinggi cuma kena **bagian yang lewat batas**."],
                [f"Setahun gajinya nambah **{rp(naik_g)}**, pajaknya cuma nambah **{rp(naik_t)}**.",
                 f"Seratus ribu tadi tetap jadi **{rp(untung)}** setahun, ruginya cuma di slip bulanan."],
                ["Punya teman yang takut naik gaji gara-gara pajak? Kirim ini ke dia."]],
            "caption": f"Gaji naik Rp100.000, eh gaji bersihnya malah turun {rp(turun)} 🫠\n"
                       f"Tenang, setahun tetap untung {rp(untung)}. Rahasianya ada di hitungan Desember.\n"
                       "Gajimu pernah naik tapi slipnya malah turun?\n\n#pph21 #gaji #slipgaji #pajak #valuid",
            "judul_cover": "Naik gaji, bersihnya **turun?**"},
        "adegan": [
            {"tpl": "banding", "data": {"judul": "gaji naik Rp100.000, bersihnya", "rows": bersih}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "kota", "bentuk": "rebah", "kamera": 1}, "arah": f"Gaji naik Rp100.000, gaji bersih malah turun {rp(turun)}."},
            {"tpl": "banding", "data": {"judul": "bukan salah hitung", "rows": potong}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "arsip", "bentuk": "lensa"}, "arah": f"Dugaan salah hitung gugur: pajak memang {rp(p0)} jadi {rp(p1)}."},
            {"tpl": "banding", "data": {"judul": "tarif bulanan dikali semua gaji", "rows": tarif}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "pilar", "bentuk": "undakan"}, "arah": "Lewat Rp12,5 juta, seluruh gaji kena 5%, bukan 4%."},
            {"tpl": "banding", "data": {"judul": "dihitung ulang setahun", "rows": tahun}, "n": 2, "warna": "hijau",
             "s3d": {"suasana": "brankas", "bentuk": "timbangan"}, "arah": f"Desember dihitung ulang: setahun gaji nambah {rp(naik_g)}, pajak nambah {rp(naik_t)}."},
            {"tpl": "angka", "data": {"label": "tetap lebih banyak setahun", "nilai": untung, "teks": rp(untung), "fmt": "rp", "sub": "dari kenaikan Rp100.000"},
             "n": 2, "warna": "hijau", "s3d": {"suasana": "ruang", "bentuk": "dua_arah"}, "arah": f"Bulanan kelihatan rugi, setahun tetap {rp(untung)} lebih banyak."},
            _cta("Gajimu pernah naik tapi slipnya turun?", "kirim ke temanmu"),
        ],
        "sumber": "Lampiran PP 58/2023 (pajak.go.id), PMK 168/2023, buku Cermat Pemotongan PPh 21/26 DJP; DJP lewat Kompas 24 Nov 2026 dan CNBC Indonesia 16 Des 2026; hitungan sendiri",
        "hashtag": ["#pph21", "#gaji"] + HASHTAG,
        "angka_pasti": True,  # tarif 4% dan 5%, Rp12,5 juta: batas resmi
    }


def pajak_undian(rng):
    """Hadiah Rp20 juta: dari undian dipotong 25% (Rp5.000.000), dari lomba 5% (Rp1.000.000). Menang karena beruntung dipajaki lima kali lipat.
    Fakta dicek 30 Des 2026 (riset harian), minimal dua sumber:
    - Hadiah undian dalam bentuk apa pun: PPh final 25% dari jumlah bruto; hadiah barang (natura, misalnya mobil) dinilai dengan nilai pasar; wajib dipotong
      penyelenggara (PP 132/2000 Pasal 1-3 dan penjelasannya, pajak.go.id; PER-11/PJ/2015 Pasal 3 ayat 1). Pemotongan wajib dilakukan SEBELUM hadiah diserahkan
      (Buku Saku DJP "Petunjuk Pengenaan PPh bagi Penyelenggara Hadiah Undian", pajak.go.id 2023). Doorprize dan giveaway acak = undian (DDTCNews 27 Okt 2026; Taxnow 8 Des 2026).
    - Hadiah perlombaan untuk orang pribadi dalam negeri (bukan pegawai tetap penyelenggara): PPh 21 tarif Pasal 17 x jumlah bruto, tanpa PTKP; lapisan pertama
      sampai Rp60 juta 5% (PER-11/PJ/2015 Pasal 3 ayat 2a; PMK 168/2023; DDTCNews; kawanpajak.com 26 Des 2026). Tidak final: jadi kredit pajak di SPT Tahunan.
    Hitungan sendiri: Rp20 juta x 25% = Rp5.000.000; Rp20 juta x 5% = Rp1.000.000. Motor seharga Rp20 juta = contoh ilustrasi, bukan harga merek tertentu."""
    h = 20_000_000
    undian, lomba = h * 25 // 100, h * 5 // 100      # Rp5.000.000, Rp1.000.000
    assert (undian, lomba, undian // lomba) == (5_000_000, 1_000_000, 5)
    iris = [{"label": "Menang undian", "nilai": undian, "teks": rp(undian), "warna": "merah", "sorot": True},
            {"label": "Menang lomba", "nilai": lomba, "teks": rp(lomba), "warna": "hijau"}]
    return {
        "topik": "pajak_undian", "judul": "Menang undian Rp20 juta, pajaknya lima kali hadiah lomba",
        "fakta": {"contoh": "menang doorprize motor seharga Rp20 juta (ilustrasi)",
                  "undian": f"hadiah undian, termasuk doorprize dan giveaway acak, kena pajak final 25% dari nilai penuh hadiah: Rp20 juta x 25% = {rp(undian)}",
                  "barang": "hadiah berupa barang dinilai dengan harga pasarnya; pajaknya wajib dipotong penyelenggara sebelum hadiah diserahkan",
                  "tunai": "motor tidak bisa dipotong seperempat, jadi pajaknya harus dibayar tunai oleh pemenang, kecuali penyelenggara menanggungnya; itu biasanya tertulis di syarat undian",
                  "lomba": f"hadiah lomba untuk orang pribadi dipotong tarif bertingkat mulai 5% untuk Rp60 juta pertama: Rp20 juta x 5% = {rp(lomba)}",
                  "selisih": f"uang hadiahnya sama Rp20 juta, pajak undian {rp(undian)} lawan lomba {rp(lomba)}: lima kali lipat",
                  "final": "pajak undian bersifat final: sekali potong selesai, tidak dihitung ulang di SPT Tahunan",
                  "sebab": "aturan memisahkan keduanya: hadiah undian kena tarif rata 25%, hadiah lomba ikut tarif bertingkat seperti penghasilan lain"},
        "penjelasan": {
            "inti": "Hadiah yang sama besar dipajaki lima kali lebih berat kalau didapat dari undian daripada dari lomba.",
            "dugaan": "Hadiah ya hadiah, pajaknya sama; atau hadiah gratis tidak ada pajaknya.",
            "contoh": f"Motor Rp20 juta dari doorprize: pajak 25% = {rp(undian)}, disetor sebelum kunci diserahkan. Rp20 juta dari menang lomba: pajak 5% = {rp(lomba)}.",
            "sebab": "Hadiah undian kena tarif rata 25% yang final, sedangkan hadiah lomba ikut tarif bertingkat yang lapisan pertamanya 5%.",
            "arti": "Menang karena beruntung dipajaki lebih mahal daripada menang karena jago, dan kalau hadiahnya barang, pemenang harus siap uang tunai kecuali penyelenggara menanggung pajaknya."},
        "naskah_tetap": {
            "alur": "jejak_uang",
            "adegan": [
                ["Menang doorprize motor **Rp20 juta**, malah disuruh setor **Rp5 juta**.",
                 "Itu bukan pungli kalau penyelenggaranya resmi, itu **pajak hadiahnya**."],
                ["Hadiah undian kena pajak **25%** dari nilai penuhnya, dan wajib dipotong **sebelum** hadiahnya diserahkan.",
                 "Motor nggak bisa dipotong seperempat, jadi **Rp5 juta** itu harus tunai, kecuali penyelenggara yang nanggung."],
                ["Sekarang bayangin **Rp20 juta** yang sama, tapi kamu dapat dari **menang lomba**.",
                 f"Pajaknya cuma **5%**, jadi **{rp(lomba)}**."],
                ["Uang hadiahnya sama, pajaknya beda **lima kali**.",
                 "Hadiah undian kena tarif rata **25%**, hadiah lomba ikut tarif bertingkat yang mulai dari **5%**."],
                ["Jadi yang menang karena **beruntung** bayar lebih mahal daripada yang menang karena **jago**.",
                 "Makanya di syarat undian selalu ada satu baris kecil: pajak ditanggung **pemenang** atau **penyelenggara**."],
                ["Punya teman yang baru menang doorprize tahun baru? Kirim ini ke dia."]],
            "caption": "Menang doorprize motor, eh disuruh setor Rp5 juta dulu sebelum dapat kuncinya 🏍️\n"
                       f"Itu pajak undian 25%. Kalau Rp20 juta yang sama didapat dari lomba, pajaknya cuma {rp(lomba)}.\n"
                       "Kamu pernah menang doorprize apa?\n\n#doorprize #pajak #hadiah #valuid",
            "judul_cover": "Menang undian, pajaknya **5x** lomba"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "menang motor Rp20 juta", "big": "setor Rp5 juta", "sub": "sebelum kunci diserahkan"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "ruang", "kamera": 1}, "arah": "Hadiah motor Rp20 juta, pemenang diminta setor Rp5 juta dulu: itu pajaknya."},
            {"tpl": "angka", "data": {"label": "pajak hadiah undian", "nilai": 25, "teks": "25%", "fmt": "num", "sub": "dari nilai penuh, sebelum diserahkan"},
             "n": 2, "warna": "merah", "s3d": {"suasana": "pilar"}, "arah": "25% dari nilai penuh, dipotong sebelum hadiah diserahkan; barang berarti bayar tunai."},
            {"tpl": "angka", "data": {"label": "Rp20 juta dari menang lomba", "nilai": lomba, "teks": rp(lomba), "fmt": "rp", "sub": "pajak 5%"},
             "n": 2, "warna": "hijau", "s3d": {"suasana": "kota"}, "arah": f"Rp20 juta yang sama dari lomba: pajak 5% = {rp(lomba)}."},
            {"tpl": "banding", "data": {"judul": "hadiah sama Rp20 juta, pajaknya", "rows": iris, "utuh": h}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "brankas", "bentuk": "iris"}, "arah": f"Dua hadiah Rp20 juta dipotong: undian {rp(undian)}, lomba {rp(lomba)}, lima kali lipat."},
            {"tpl": "hook", "data": {"kicker": "beruntung lawan jago", "big": "cek syaratnya", "sub": "pajak ditanggung siapa"}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "arsip"}, "arah": "Yang beruntung bayar lebih mahal; syarat undian menentukan siapa menanggung pajak."},
            _cta("Kamu pernah menang doorprize apa?", "kirim ke temanmu"),
        ],
        "sumber": "PP 132/2000 dan penjelasannya (pajak.go.id); PER-11/PJ/2015; Buku Saku DJP Pajak atas Hadiah Undian (2023); PMK 168/2023; DDTCNews 27 Okt 2026; kawanpajak.com 26 Des 2026; Taxnow 8 Des 2026; hitungan sendiri",
        "hashtag": ["#doorprize", "#pajak"] + HASHTAG,
        "angka_pasti": True,  # tarif resmi 25% dan 5%
    }

def tarif_transjakarta(rng):
    """Tarif Transjakarta naik 43% (Rp3.500 jadi Rp5.000), tetapi diukur dengan menit kerja upah minimum bebannya hanya kembali ke tahun 2020,
    dan masih seperenam dibanding 2005. Tarif yang dikunci 21 tahun diam-diam makin ringan tiap UMP naik.
    Fakta dicek 31 Des 2026 (riset harian), minimal dua sumber:
    - Tarif Rp3.500 berlaku sejak 2005 (SK Gubernur DKI 1912/2005; Kompas.id 30 Sep 2026; kliping BPK Perwakilan DKI 3 Des 2026; CNN Indonesia 29 Des 2026).
      Mulai 1 Januari 2027 maksimal Rp5.000 untuk perjalanan sampai 3 jam termasuk pindah BRT, non-BRT, Mikrotrans; terasa 2 Januari karena 1 Januari tarif Rp1
      (Pergub DKI 31/2026; Dishub DKI 26 Des 2026; Kompas.com 28 Des 2026; CNN Indonesia 26 Des 2026).
    - UMP DKI 2005 Rp711.843 (BPS, Indikator Tingkat Hidup Pekerja 2006-2007 tabel 3.2; detikNews 1 Nov 2005; Tempo 1 Nov 2005).
      UMP DKI 2020 Rp4.276.349 (Pergub DKI 121/2019; CNBC Indonesia 1 Nov 2019; CNN Indonesia 31 Okt 2020).
      UMP DKI 2026 Rp5.729.876 dan 2027 Rp6.136.941 (Kepgub DKI 1270/2026; siaran pers Pemprov DKI 20 Nov 2026; Antara 20 Nov 2026).
    - Upah sejam = 1/173 x upah sebulan (PP 35/2021 Pasal 32 ayat 2).
    Hitungan sendiri (menit = tarif x 173 x 60 / UMP): 2005 51,0; 2020 8,5; 2026 6,3; 2027 8,5. 51,0 / 8,5 = 6 (seperenam). Dulu biaya layanan sekitar
    Rp13.200 per penumpang (Kompas.id) disimpan di fakta saja; juri menilai kalimat subsidi tidak menambah apa pun (uji-naskah 31 Des 2026, v1 4,68)."""
    tarif = {2005: 3_500, 2020: 3_500, 2026: 3_500, 2027: 5_000}
    ump = {2005: 711_843, 2020: 4_276_349, 2026: 5_729_876, 2027: 6_136_941}
    mnt = {y: tarif[y] * 173 * 60 / ump[y] for y in tarif}            # menit kerja upah minimum per tiket
    assert [round(mnt[y], 1) for y in (2005, 2020, 2026, 2027)] == [51.0, 8.5, 6.3, 8.5]
    assert round(mnt[2005] / mnt[2027]) == 6 and round((5_000 / 3_500 - 1) * 100) == 43
    teks = {2005: "51 menit", 2020: "8,5 menit", 2026: "6,3 menit", 2027: "8,5 menit"}
    sama = [{"label": "2020, tiket Rp3.500", "nilai": round(mnt[2020], 1), "teks": teks[2020], "warna": "emas"},
            {"label": "2027, tiket Rp5.000", "nilai": round(mnt[2027], 1), "teks": teks[2027], "warna": "emas"}]
    jauh = [{"label": "2005, tiket Rp3.500", "nilai": round(mnt[2005], 1), "teks": teks[2005], "warna": "merah"},
            {"label": "2026, tiket Rp3.500", "nilai": round(mnt[2026], 1), "teks": teks[2026], "warna": "hijau"}]
    return {
        "topik": "tarif_transjakarta", "judul": "Transjakarta naik 43%, bebannya cuma balik ke 2020",
        "fakta": {"tarif_lama": "tarif Transjakarta Rp3.500 dikunci sejak 2005, sekitar 21 tahun",
                  "tarif_baru": "mulai 2 Januari 2027 tarifnya maksimal Rp5.000, naik 43%, sudah termasuk pindah bus sampai 3 jam",
                  "jam_kerja": "upah sejam dihitung sebagai upah sebulan dibagi 173, sesuai aturan pengupahan",
                  "menit_2027": "upah minimum Jakarta 2027 Rp6.136.941, jadi tiket Rp5.000 setara 8,5 menit kerja",
                  "menit_2020": "upah minimum Jakarta 2020 Rp4.276.349, jadi tiket Rp3.500 waktu itu juga setara 8,5 menit kerja",
                  "menit_2026": "upah minimum Jakarta 2026 Rp5.729.876, jadi tiket Rp3.500 setara 6,3 menit kerja",
                  "menit_2005": "upah minimum Jakarta 2005 Rp711.843, jadi tiket Rp3.500 setara 51 menit kerja",
                  "sebab": "tarif dikunci di angka yang sama sementara upah minimum naik tiap tahun, jadi tiket makin ringan tiap tahun",
                  "hasil": "kenaikan 43% hanya mengembalikan beban tiket ke tingkat tahun 2020; dibanding 2005 masih seperenam",
                  "biaya": "biaya layanan sebenarnya sekitar Rp13.200 per penumpang, selisihnya ditanggung subsidi Pemprov"},
        "penjelasan": {
            "inti": "Harga yang tidak naik sebenarnya turun bila diukur menit kerja upah minimum: tiket Transjakarta dari 51 menit (2005) jadi 6,3 menit (2026), dan kenaikan ke Rp5.000 hanya balik ke 8,5 menit seperti 2020.",
            "dugaan": "Tarif naik 43% berarti naik bus jauh lebih berat bagi pekerja dibanding sebelumnya.",
            "contoh": "Tiket Rp5.000 dengan UMP 2027 Rp6.136.941 = 8,5 menit kerja; tiket Rp3.500 dengan UMP 2020 Rp4.276.349 juga 8,5 menit. Tahun 2026 6,3 menit, tahun 2005 51 menit.",
            "sebab": "Tarif dikunci di Rp3.500 selama 21 tahun sementara upah minimum naik tiap tahun, jadi tiket diam-diam makin ringan; kenaikan ini mengambil balik sebagian.",
            "arti": "Dibanding 2026 memang lebih berat, tetapi bebannya hanya balik ke 2020, dan Rp5.000 sekarang sudah termasuk pindah bus sampai 3 jam."},
        "naskah_tetap": {
            "alur": "tabrakan",
            "adegan": [
                ["Tarif Transjakarta **21 tahun** nggak naik, tapi harganya turun terus."],
                ["Hitungnya simpel: harga tiket dibagi upah minimum Jakarta per menit kerja."],
                ["Tahun 2005 satu tiket makan **51 menit** kerja, tahun 2026 cuma **6,3 menit**."],
                ["Tarifnya diam, upah minimum naik tiap tahun, jadi menit kerja buat satu tiket makin sedikit."],
                ["Mulai **2 Januari**, **Rp5.000** itu **8,5 menit** kerja, sama persis kayak tiket tahun **2020**."],
                ["Bedanya, **Rp5.000** sekarang sudah termasuk pindah bus sampai **3 jam**."],
                ["Kirim ke temanmu yang tiap hari naik Transjakarta."]],
            "caption": "Transjakarta naik jadi Rp5.000, tapi coba hitung pakai menit kerja UMP 🚌\n"
                       "2005: 51 menit. 2026: 6,3 menit. 2027: 8,5 menit, sama persis dengan 2020.\n"
                       "Kamu dulu pertama naik Transjakarta bayar berapa?\n\n#transjakarta #ump #jakarta #valuid",
            "judul_cover": "Naik 43%, bebannya **balik ke 2020**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "Transjakarta 21 tahun Rp3.500", "big": "turun tiap tahun", "sub": "kok bisa?"}, "n": 1, "warna": "merah",
             "s3d": {"suasana": "kota", "bentuk": "gerbang"}, "arah": "Tarif tidak naik 21 tahun, tetapi turun tiap tahun bila diukur menit kerja."},
            {"tpl": "hook", "data": {"kicker": "cara hitung", "big": "menit kerja", "sub": "tiket dibagi upah minimum per menit"}, "n": 1, "warna": "emas",
             "s3d": {"suasana": "pilar"}, "arah": "Harga tiket dibagi upah minimum per menit."},
            {"tpl": "banding", "data": {"judul": "satu tiket = menit kerja UMP", "rows": jauh, "satuan": "menit", "penuh": 60}, "n": 1, "warna": "hijau",
             "s3d": {"suasana": "arsip", "bentuk": "pasir"}, "arah": "2005 51 menit, 2026 6,3 menit; dua jam pasir."},
            {"tpl": "hook", "data": {"kicker": "tarif diam", "big": "UMP naik", "sub": "tiap tahun"}, "n": 1, "warna": "emas",
             "s3d": {"suasana": "ruang"}, "arah": "Tarif tetap, upah naik: tiket makin ringan."},
            {"tpl": "banding", "data": {"judul": "satu tiket = menit kerja UMP", "rows": sama}, "n": 1, "warna": "emas",
             "s3d": {"suasana": "bursa", "bentuk": "timbangan"}, "arah": "2027 dan 2020 sama: 8,5 menit kerja; timbangan seimbang."},
            {"tpl": "hook", "data": {"kicker": "Rp5.000 sekarang", "big": "3 jam", "sub": "termasuk pindah bus"}, "n": 1, "warna": "hijau",
             "s3d": {"suasana": "langit"}, "arah": "Bedanya, Rp5.000 sudah termasuk pindah bus sampai 3 jam."},
            _cta("Kirim ke temanmu yang tiap hari naik Transjakarta.", "kirim ke teman"),
        ],
        "sumber": "Pergub DKI 31/2026; Dishub DKI 26 Des 2026; Kompas.id 30 Sep 2026; Kompas.com 28 Des 2026; CNN Indonesia 26 dan 29 Des 2026; kliping BPK DKI 3 Des 2026; "
                  "BPS Indikator Tingkat Hidup Pekerja 2006-2007; detikNews dan Tempo 1 Nov 2005; Pergub DKI 121/2019; CNBC Indonesia 1 Nov 2019; Kepgub DKI 1270/2026; "
                  "Antara 20 Nov 2026; PP 35/2021 Pasal 32; hitungan sendiri",
        "hashtag": ["#transjakarta", "#ump"] + HASHTAG,
        "angka_pasti": True,  # tarif dan UMP resmi, tidak dibulatkan
    }


def pnbp_tambang(rng):
    """PMK 95/2026: biaya tambang hanya diakui sampai 50% penjualan, jadi tagihan negara bisa dihitung dari untung yang tidak pernah ada.
    Fakta dicek 31 Des 2026 (permintaan pemilik), minimal dua sumber:
    - TPN = 60% x TM - PN; TM = penerimaan negara + laba bersih tertentu. COGS, khususnya mining cost, paling tinggi 50% dari pendapatan usaha; kelebihannya
      ditambahkan ke laba bersih. Berlaku 28 Des 2026. Hanya badan usaha yang ditetapkan Menteri ESDM; penetapan pertama oleh Menteri Keuangan
      (Kontan 29 Des; Katadata 29 Des; IDN Times 30 Des 2026).
    - Bahlil, Rabu 30 Des 2026: "Saya coba baca dulu ya, saya belum baca"; ia menyebut aturan ini menaikkan pendapatan negara (Suara.com, Warta Ekonomi 30 Des).
    - APBI: komponen biaya belum jelas, royalti sekarang masuk COGS (CNBC Indonesia 29 Des). Apindo: berpotensi berdampak ke iklim investasi (Kontan 29 Des).
      Belum ada sumber yang menyebut PHK: naskah tidak boleh mengatakan PHK terjadi.
    - Simulasi Stockbit 9M26 (29 Des): tambahan setoran / laba bersih AADI 77% (semua COGS) sampai 16% (hanya biaya tambang); PTBA 156% sampai 16%.
      Hanya berlaku bila ditetapkan; daftar resmi belum ada.
    - MIND ID (BUMN) memegang 65,93% PTBA per 30 Jun 2026 (EmitenNews; Kontan 23 Feb 2026).
    Versi 2 (pemilik 31 Des 2026 15:12): buka dari kebijakannya, bukan AADI; angka di narasi dan layar dibuang supaya mudah dipahami.
    Contoh Rp100 = ilustrasi sendiri, dipakai menentukan tinggi balok saja. Tidak menilai pemerintah; pertanyaan penutup netral dua sisi."""
    jual, biaya, setor = 100, 70, 15
    asli = jual - biaya - setor; lebih = biaya - jual * 50 // 100; versi = asli + lebih; tagih = (setor + versi) * 60 // 100 - setor
    assert (asli, lebih, versi, tagih) == (15, 20, 35, 15)
    dagang = [{"label": "Hasil jualan", "nilai": jual, "teks": "laris", "warna": "biru"},
              {"label": "Modal dan setoran", "nilai": biaya + setor, "teks": "gede", "warna": "merah"},
              {"label": "Untung", "nilai": asli, "teks": "tipis", "warna": "hijau", "sorot": True}]
    buku = [{"label": "Untung asli", "nilai": asli, "teks": "tipis", "warna": "hijau"},
            {"label": "Untung di hitungan", "nilai": versi, "teks": "gede", "warna": "merah", "sorot": True}]
    return {
        "topik": "pnbp_tambang", "judul": "Aturan baru tambang: ditagih dari untung yang nggak pernah ada",
        "fakta": {"saham": "saham tambang termasuk AADI dan PTBA turun tajam pada 29 Desember 2026, sehari setelah aturan diundangkan",
                  "aadi_turun": "saham AADI turun 7% (6,89%) pada 29 Desember 2026, sehari setelah aturan diundangkan; media dan analis menyebut aturan ini pemicunya",
                  "aturan": "PMK 95/2026 berlaku 28 Desember 2026: setoran tambang ke negara minimal 60% dari total manfaat, yaitu setoran ditambah laba bersih versi aturan",
                  "batas_biaya": "biaya tambang hanya diakui paling tinggi 50% dari penjualan, sisanya ditambahkan ke untung",
                  "contoh": f"ilustrasi jualan gorengan: laku Rp{jual} ribu, modal Rp{biaya} ribu, setoran Rp{setor} ribu, untung asli Rp{asli} ribu; modal diakui Rp50 ribu, jadi Rp{lebih} ribu dianggap untung dan untung versi aturan Rp{versi} ribu",
                  "tagihan": f"60% dari Rp50 ribu = Rp30 ribu, sudah setor Rp{setor} ribu, kurang Rp{tagih} ribu: sama dengan seluruh untung asli",
                  "bahlil": "Rabu 30 Desember 2026 Menteri ESDM Bahlil Lahadalia, yang menurut aturan menetapkan perusahaan yang kena, berkata belum membaca aturan itu; penetapan pertama oleh Menteri Keuangan",
                  "belum_jelas": "arti biaya belum jelas dan daftar perusahaan belum keluar, jadi belum ada yang pasti kena",
                  "aadi": "simulasi satu sekuritas: tambahan setoran setara 16% sampai 77% laba AADI, tergantung arti biaya",
                  "ptba": "simulasi yang sama untuk PTBA: 16% sampai 156%, lebih dari seluruh labanya",
                  "pekerja": "asosiasi pengusaha memperingatkan dampak ke investasi tambang; belum ada kabar PHK karena aturan ini",
                  "rakyat": "kalau berjalan, kas negara bertambah; tetapi sekitar 66% saham PTBA dipegang BUMN, jadi sebagian setorannya mengurangi laba milik negara sendiri"},
        "penjelasan": {
            "inti": "Aturan baru membatasi biaya tambang yang diakui, jadi negara bisa menagih dari untung di atas kertas dan tagihannya bisa menghabiskan untung asli.",
            "dugaan": "Negara cuma minta 60% dari untung tambang.",
            "contoh": f"Jualan gorengan laku Rp{jual} ribu, modal Rp{biaya} ribu, setoran Rp{setor} ribu, untung Rp{asli} ribu. Modal diakui Rp50 ribu, jadi untung versi aturan Rp{versi} ribu dan tagihan tambahannya Rp{tagih} ribu.",
            "sebab": "Biaya di atas separuh penjualan tidak diakui dan ditambahkan ke untung, padahal uangnya sudah keluar.",
            "arti": "Dampak ke AADI, PTBA, pekerja, dan kas negara tergantung arti kata biaya dan daftar perusahaan yang belum keluar."},
        "naskah_tetap": {
            "alur": "tabrakan",
            "adegan": [
                ["Pemerintah baru aja bikin aturan baru buat perusahaan **tambang**.",
                 "Mereka bisa ditagih setoran tambahan, bahkan dari **untung yang nggak pernah ada**."],
                ["Bayangin kamu jualan gorengan, laris, tapi modalnya gede dan untungnya **tipis**.",
                 "Terus ada aturan, modal yang diakui paling banyak **separuh** dari hasil jualan."],
                ["Sisa modalmu dianggap untung, padahal duitnya udah habis buat belanja tepung sama cabe.",
                 "Kamu ditagih dari hitungan itu, jadi untung aslimu bisa **habis**."],
                ["Makanya saham tambang kayak **AADI** dan **PTBA** langsung rontok.",
                 "Padahal daftar yang kena belum keluar, dan Menteri ESDM ngaku **belum baca** aturannya."],
                ["Buat rakyat ada bagusnya, kas negara bisa **nambah**.",
                 "Tapi kalau tambangnya nggak untung, siapa yang mau buka **lapangan kerja** baru?"],
                ["Kirim ke temanmu yang kerja di tambang, menurut kalian ini **adil** atau **kebablasan**?"]],
            "caption": "Jualan laris, modal gede, untung tipis. Eh, sebagian modalnya nggak diakui ⛏️\n"
                       "Kira-kira begitu cara hitung aturan baru buat perusahaan tambang.\n"
                       "Hasil tambang memang harus balik ke rakyat. Tapi cara hitungnya, menurutmu adil atau kebablasan?\n\n#tambang #aadi #ptba #valuid",
            "judul_cover": "Tambang ditagih dari **untung yang nggak ada**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "aturan baru tambang", "big": "ditagih lagi", "sub": "dari untung yang nggak ada"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "pilar", "bentuk": "gerbang"}, "arah": "Aturan baru: tambang bisa ditagih setoran tambahan, dihitung dari untung di atas kertas."},
            {"tpl": "banding", "data": {"judul": "jualan gorengan", "rows": dagang}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "ruang", "bentuk": "potong"}, "arah": "Laris, modal gede, untung tipis; modal diakui paling banyak separuh hasil jualan."},
            {"tpl": "banding", "data": {"judul": "untung siapa yang ditagih?", "rows": buku}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "arsip", "bentuk": "menara"}, "arah": "Sisa modal dianggap untung, tagihannya bisa menghabiskan untung asli."},
            {"tpl": "hook", "data": {"kicker": "AADI, PTBA", "big": "rontok", "sub": "daftar yang kena belum keluar"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "bursa", "bentuk": "runtuh"}, "arah": "Saham tambang turun walau daftar belum keluar dan menteri mengaku belum baca."},
            {"tpl": "hook", "data": {"kicker": "kas negara nambah", "big": "pekerjanya?", "sub": "siapa mau buka lapangan kerja"}, "n": 2, "warna": "hijau",
             "s3d": {"suasana": "kota", "bentuk": "pendulum"}, "arah": "Rakyat: kas negara bertambah. Pekerja: lapangan kerja baru jadi taruhan."},
            _cta("Menurutmu adil atau kebablasan?", "adil / kebablasan"),
        ],
        "sumber": "PMK 95/2026; Investing.com 29 Des 2026 (AADI -6,89%); Kontan 29 Des 2026; Katadata 29 Des 2026; IDN Times 30 Des 2026; CNBC Indonesia 29 Des 2026; Suara.com dan Warta Ekonomi 30 Des 2026; "
                  "simulasi Stockbit Sekuritas 29 Des 2026 (data 9M26); EmitenNews (kepemilikan PTBA 30 Jun 2026); hitungan sendiri",
        "hashtag": ["#tambang", "#aadi", "#ptba"] + HASHTAG,
        "angka_pasti": True, "tanpa_tokoh": True,
    }


def dua_saham_ihsg(rng):
    """IHSG 2026 hilang 3.495,45 poin (-40,42%); dua saham dari 521 menyumbang 595,73 poin (17%), sepuluh saham 1.656,65 poin (47,40%).
    Fakta dicek 1 Jan 2027 (riset harian), minimal dua sumber:
    - IHSG 8.646,94 (akhir 2025) ke 5.151,49 (30 Des 2026), turun 3.495,45 poin atau 40,42% (Okezone/RTI 30 Des 2026; Bareksa 30 Des 2026; CNBC Indonesia 31 Des 2026).
    - DSSA -301,09 poin dan BREN -294,64 poin terhadap IHSG sepanjang 2026, sekitar 17% penurunan (CNBC Indonesia Research 31 Des 2026; Bareksa dari IDX Daily
      Statistics 30 Des 2026; chatnews.id 31 Des 2026). Sepuluh penekan terbesar 1.656,65 poin = 47,40% (Bareksa; demokratis.co.id 31 Des 2026). Data Stockbit
      (Investor Daily) sedikit berbeda (302,4 dan 295,7 poin): naskah memakai angka BEI olahan Bareksa.
    - 521 saham konstituen IHSG (Bareksa). Metodologi IHSG: Capped Free Float Adjusted Market Capitalization Weighted, cap 9% (Panduan Indeks COMPOSITE,
      idx.co.id; Peng-00201/BEI.POP/10-2026).
    - Akhir 2025 (30 Des 2025): BREN kapitalisasi terbesar Rp1.298 triliun (8,19% bursa), BBCA kedua, DSSA ketiga Rp778 triliun (4,91%) (IDX Daily Statistics
      30 Des 2025; Kontan 11 Jan dan 13 Jul 2026).
    - IDX High Dividend 20 turun 17,43% sepanjang 2026, koreksi paling dangkal di antara indeks utama (Bareksa; Katadata Databoks 31 Des 2026).
    Hitungan sendiri: 301,09 + 294,64 = 595,73; 595,73 / 3.495,45 = 17%; 1.656,65 - 595,73 = 1.060,92 (delapan saham berikutnya); 3.495,45 - 1.656,65 = 1.838,80."""
    total, dssa, bren, sepuluh = 349_545, 30_109, 29_464, 165_665     # dalam 0,01 poin
    dua = dssa + bren; delapan = sepuluh - dua; sisa = total - sepuluh
    assert (dua, delapan, sisa, round(100 * dua / total), round(10000 * sepuluh / total)) == (59_573, 106_092, 183_880, 17, 4739)
    iris = [{"label": "DSSA", "nilai": 301.09, "teks": "301 poin", "warna": "merah", "sorot": True},
            {"label": "BREN", "nilai": 294.64, "teks": "295 poin", "warna": "merah"}]
    potong = [{"label": "IHSG hilang setahun", "nilai": 3495.45, "teks": "3.495 poin", "warna": "emas"},
              {"label": "Dari 10 saham", "nilai": 1656.65, "teks": "1.657 poin", "warna": "merah", "sorot": True},
              {"label": "Dari 511 saham lain", "nilai": 1838.80, "teks": "1.839 poin", "warna": "biru"}]
    bobot = [{"label": "BREN, terbesar", "nilai": 8.19, "teks": "8,19% nilai bursa", "warna": "merah", "sorot": True},
             {"label": "DSSA, nomor tiga", "nilai": 4.91, "teks": "4,91% nilai bursa", "warna": "merah"}]
    indeks = [{"label": "IHSG", "nilai": 40.42, "teks": "-40,42%", "warna": "merah"},
              {"label": "20 saham rajin dividen", "nilai": 17.43, "teks": "-17,43%", "warna": "hijau", "sorot": True}]
    return {
        "topik": "dua_saham_ihsg", "judul": "IHSG turun 40%, seperenamnya dari dua saham",
        "fakta": {"ihsg": "IHSG akhir 2025 di 8.646,94, ditutup 30 Desember 2026 di 5.151,49: turun 40,42% atau 40%, hilang 3.495,45 poin (sekitar 3.495 poin)",
                  "isi": "IHSG berisi 521 saham",
                  "dua_saham": "dua saham, DSSA dan BREN, menyumbang 301,09 poin dan 294,64 poin, jumlahnya 595,73 poin (sekitar 596 poin), 17% dari seluruh penurunan, sekitar seperenam",
                  "sepuluh_saham": "sepuluh saham penekan terbesar menyumbang 1.656,65 poin (sekitar 1.657 poin), 47,40% atau hampir separuh penurunan; delapan saham sesudah DSSA dan BREN 1.060,92 poin",
                  "sisanya": "511 saham lainnya bersama-sama 1.838,80 poin (sekitar 1.839 poin), separuh lebih sedikit",
                  "cara_hitung": "bobot tiap saham di IHSG sebesar nilai sahamnya (harga dikali jumlah lembar saham yang beredar di publik), dibatasi paling tinggi 9%; saham bernilai besar menggerakkan indeks jauh lebih kuat",
                  "raksasa": "akhir 2025 BREN saham dengan nilai terbesar di bursa (8,19% nilai seluruh bursa), DSSA nomor tiga (4,91%); sepanjang 2026 harga keduanya jatuh dalam",
                  "pembanding": "indeks 20 saham yang rajin membagi dividen tunai (IDX High Dividend 20) turun 17,43% sepanjang 2026, paling dangkal di antara indeks utama",
                  "sebab": "IHSG ditimbang dengan nilai saham, jadi beberapa saham raksasa yang jatuh dalam menentukan sebagian besar angka indeks"},
        "penjelasan": {
            "inti": "Turun 40% IHSG tahun 2026 sebagian besar datang dari segelintir saham raksasa: dua saham saja seperenam, sepuluh saham hampir separuh.",
            "dugaan": "IHSG turun 40% berarti hampir semua saham turun sekitar 40%, jadi semua investor saham rugi sebesar itu.",
            "contoh": "IHSG hilang 3.495 poin. DSSA dan BREN menyumbang 596 poin, sekitar 17%. Sepuluh saham menyumbang 1.657 poin, 511 saham lainnya bersama-sama 1.839 poin.",
            "sebab": "Bobot tiap saham di IHSG sebesar nilai sahamnya di pasar. Akhir 2025 BREN saham terbesar di bursa dan DSSA nomor tiga, jadi saat harganya jatuh dalam, indeks ikut terseret.",
            "arti": "Angka 40% itu terutama cerita saham raksasa; indeks 20 saham rajin dividen hanya turun 17,43%, jadi hasil tiap portofolio bisa jauh dari angka IHSG."},
        "naskah_tetap": {
            "alur": "mundur",
            "adegan": [
                ["Portofoliomu merah, terus kamu mikir: wajar, IHSG aja minus **40%**.",
                 "Masalahnya, minus 40% itu sebenarnya nasib siapa?"],
                ["Pemicunya cuma dua saham, **DSSA** dan **BREN**: mereka berdua menyumbang sekitar **seperenam** turunnya IHSG."],
                ["Tambah delapan saham lagi, sepuluh saham itu menyumbang **hampir separuh**.",
                 "Padahal isi IHSG ada **521 saham**."],
                ["Kenapa segelintir saham bisa seberat itu? Di IHSG, suara tiap saham sebesar **nilainya di pasar**.",
                 "Akhir 2025 **BREN** saham paling gede di bursa, **DSSA** nomor tiga, lalu harga keduanya jatuh dalam."],
                ["Indeks yang isinya beda, misalnya **20 saham** rajin bagi dividen, cuma turun **17,43%**.",
                 "Jadi minus **40%** itu terutama nasib pemegang saham raksasa, bukan ukuran portofoliomu."],
                ["Punya teman yang bilang 'pantes rugi, IHSG aja minus 40%'? Kirim ini ke dia."]],
            "caption": "IHSG 2026 turun 40%, tapi seperenamnya cuma dari dua saham 👀\n"
                       "Sepuluh saham nyumbang hampir separuh. Sisanya dibagi 511 saham lain.\n"
                       "Portofoliomu tahun ini lebih dalam atau lebih dangkal dari IHSG?\n\n#ihsg #saham #bursaefekindonesia #investasi #valuid",
            "judul_cover": "IHSG -40%, **seperenamnya** dua saham"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "IHSG 2026", "big": "-40%", "sub": "hilang 3.495 poin"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "bursa", "kamera": 1}, "arah": "IHSG 2026 turun 40%, hilang 3.495 poin; kesannya semua saham ambruk."},
            {"tpl": "banding", "data": {"judul": "dua saham, dari 3.495 poin", "rows": iris, "utuh": 3495.45}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "arsip", "bentuk": "iris"}, "arah": "Dua irisan dari 3.495 poin: DSSA 301, BREN 295, bersama seperenam."},
            {"tpl": "banding", "data": {"judul": "10 saham lawan 511 saham", "rows": potong}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "kota", "bentuk": "potong"}, "arah": "3.495 poin dipotong dua: 10 saham 1.657 poin, 511 saham lain 1.839 poin."},
            {"tpl": "banding", "data": {"judul": "nilai di bursa, akhir 2025", "rows": bobot}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "pilar", "bentuk": "menara"}, "arah": "Bobot sebesar nilai saham: BREN 8,19% nilai bursa, DSSA 4,91%."},
            {"tpl": "banding", "data": {"judul": "turun sepanjang 2026", "rows": indeks}, "n": 2, "warna": "hijau",
             "s3d": {"suasana": "brankas", "bentuk": "timbangan"}, "arah": "IHSG -40,42% lawan indeks 20 saham rajin dividen -17,43%."},
            _cta("Punya teman yang bilang pantes rugi, IHSG aja minus 40%?", "kirim ke temanmu"),
        ],
        "sumber": "Okezone/RTI 30 Des 2026; Bareksa 30 Des 2026 (IDX Daily Statistics); CNBC Indonesia Research 31 Des 2026; Katadata Databoks 31 Des 2026; "
                  "IDX Daily Statistics 30 Des 2025; Kontan 11 Jan 2026; Panduan Indeks COMPOSITE (idx.co.id); hitungan sendiri",
        "hashtag": ["#ihsg", "#saham"] + HASHTAG,
        "angka_pasti": True,  # angka indeks resmi BEI
    }


def truk_odol(rng):
    """Zero ODOL berlaku 1 Januari 2027: truk kelebihan muatan dilarang; ongkos yang tadinya tersembunyi di jalan rusak pindah ke harga barang.
    Permintaan pemilik 1 Jan 2027 ("post berikutnya bawa isu pergantian tahun"). Fakta dicek 1 Jan 2027:
    - Berlaku serentak 1 Januari 2027 (CNN Indonesia 1 Jan 2027; detikFinance 28-29 Des 2026). Penindakan di tol, non-tol, pelabuhan (Samudrafakta 1 Jan 2027).
    - Kerusakan jalan akibat ODOL Rp43,45 triliun per tahun (kajian lintas lembaga, detikFinance 29 Des 2026; Tempo Nov 2026 Rp43,47 triliun; Kementerian PU Rp43 triliun).
      Angka taksiran, bukan anggaran yang pasti keluar: naskah memakai kata "ditaksir".
    - Simulasi Asosiasi Pengusaha Truk: 300 ton, muatan 25 ton = 12 rit, 15 ton = 20 rit; ongkos per ton Rp200.000 jadi Rp333.333 bila tarif per rit tetap (Samudrafakta).
    - Perkiraan pemerintah: biaya logistik naik sementara 4,58%, inflasi bulanan tambahan 0,01-0,16% (detikFinance; Liputan6). Maka naskah: "naik sedikit".
    - Daya rusak jalan mengikuti pangkat 4 beban sumbu (Jurnal Teknik Sipil ITB 2025, VDF4; sebagian memakai pangkat 5; opini Bisnis.com menyebut 3-4): "sekitar 16 kali".
    - Penduduk 287,19 juta, proyeksi BPS pertengahan 2026 (GNFI; GoodStats). Hitungan sendiri: Rp43,45 triliun / 287,19 juta = sekitar Rp151 ribu, dibulatkan Rp150 ribu.
    Netral dua sisi: tidak menyalahkan sopir, tidak menilai pemerintah."""
    ton, lebih, patuh, orang = 300, 25, 15, 43.45e12 / 287.19e6
    assert (ton // lebih, ton // patuh, 2 ** 4, round(orang / 1e4) * 10) == (12, 20, 16, 150)
    jalan = [{"label": "Muatan sesuai aturan", "nilai": 20, "teks": "20 kali jalan", "warna": "biru"},
             {"label": "Muatan berlebihan", "nilai": 12, "teks": "12 kali jalan", "warna": "merah", "sorot": True}]
    rusak = [{"label": "Beban roda normal", "nilai": 1, "teks": "1 kali", "warna": "hijau"},
             {"label": "Beban roda dua kali lipat", "nilai": 16, "teks": "16 kali", "warna": "merah", "sorot": True}]
    return {
        "topik": "truk_odol", "judul": "Truk kelebihan muatan dilarang: ongkosnya selama ini kamu yang bayar",
        "fakta": {"aturan": "mulai 1 Januari 2027 truk kelebihan muatan dan kelebihan ukuran (ODOL) dilarang dan ditindak di seluruh Indonesia",
                  "contoh": "contoh hitungan pengusaha truk: barang 300 ton butuh 20 kali jalan dengan muatan sesuai aturan, cukup 12 kali jalan dengan muatan berlebihan",
                  "rusak": "daya rusak jalan mengikuti pangkat empat beban roda: beban 2 kali lipat (dua kali lipat) merusak jalan sekitar 16 kali lipat (16 kali lebih cepat), bukan dua kali",
                  "biaya_jalan": "kerusakan jalan akibat truk kelebihan muatan ditaksir Rp43 triliun setahun, ditanggung uang negara",
                  "per_orang": "dibagi rata ke sekitar 287 juta penduduk, sekitar Rp150 ribu per orang setahun",
                  "harga": "pemerintah memperkirakan biaya logistik naik sementara 4,58% dan harga barang ikut naik sedikit, tambahan inflasi bulanan 0,01% sampai 0,16%",
                  "sebab": "muatan dipangkas, truk harus jalan lebih sering, jadi ongkos angkut per barang naik; sebaliknya jalan tidak cepat rusak"},
        "penjelasan": {
            "inti": "Ongkos angkut yang irit karena truk kelebihan muatan selama ini dibayar semua orang lewat biaya jalan rusak; setelah dilarang, ongkos itu pindah ke harga barang.",
            "dugaan": "Larangan truk kelebihan muatan cuma urusan sopir, atau cuma bikin harga barang naik.",
            "contoh": "Barang yang mestinya butuh 20 kali jalan beres dalam 12 kali. Ongkosnya irit, tapi jalan rusak ditaksir Rp43 triliun setahun, sekitar Rp150 ribu per orang.",
            "sebab": "Beban roda dua kali lipat merusak jalan sekitar 16 kali lipat, dan yang memperbaiki jalan uang negara, bukan pemilik barang.",
            "arti": "Harga barang bisa naik sedikit, tetapi ongkosnya bukan baru: dulu tersembunyi di jalan rusak, sekarang terlihat di harga."},
        "naskah_tetap": {
            "alur": "sisi_lain",
            "adegan": [
                ["Mulai tahun baru ini, truk **kelebihan muatan** dilarang jalan di seluruh Indonesia.",
                 "Kedengarannya urusan sopir, padahal selama ini **kamu** ikut bayar muatannya."],
                ["Selama ini truk sengaja diisi berlebihan, biar ongkos kirimnya **irit**.",
                 "Barang yang mestinya butuh **20 kali** jalan, beres dalam **12 kali**."],
                ["Tapi aspal itu nggak kuat nahan beban lebih.",
                 "Kalau beban rodanya dua kali lipat, jalannya rusak sekitar **16 kali** lebih cepat."],
                ["Kerusakannya ditaksir **Rp43 triliun** setahun, ditambal pakai **uang negara**, bukan uang pemilik barang.",
                 "Dibagi rata, kamu nanggung sekitar **Rp150 ribu** setahun, walau nggak punya truk."],
                ["Setelah dilarang, truk harus bolak-balik, ongkos kirim **naik**, dan harga barang bisa ikut naik sedikit.",
                 "Jadi ongkos yang dulu kamu bayar lewat jalan rusak, sekarang **pindah** ke harga barang."],
                ["Kirim ke temanmu yang tiap hari lewat jalan rusak, dia pilih **harga naik dikit** atau **jalan bolong**?"]],
            "caption": "Truk kelebihan muatan resmi dilarang mulai tahun baru 🚚\n"
                       "Harga barang bisa naik dikit. Tapi selama ini kita juga udah bayar, lewat jalan yang bolong lagi bolong lagi.\n"
                       "Kamu pilih mana, harga naik dikit atau jalan rusak terus?\n\n#odol #truk #hargabarang #2027 #valuid",
            "judul_cover": "Truk kelebihan muatan, **kamu yang bayar**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "mulai 1 Januari 2027", "big": "dilarang", "sub": "truk kelebihan muatan"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "pelabuhan", "bentuk": "truk", "arah": -1}, "arah": "Aturan tahun baru: truk kelebihan muatan dilarang; ternyata semua orang ikut bayar muatannya."},
            {"tpl": "banding", "data": {"judul": "mengangkut barang yang sama", "rows": jalan}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "gudang", "bentuk": "tabung"}, "arah": "Barang yang sama: 20 kali jalan bila patuh, 12 kali bila kelebihan muatan."},
            {"tpl": "banding", "data": {"judul": "kerusakan jalan", "rows": rusak}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "kota", "bentuk": "menara"}, "arah": "Beban roda dua kali lipat, rusaknya sekitar 16 kali lipat."},
            {"tpl": "hook", "data": {"kicker": "jalan rusak setahun", "big": "Rp43 triliun", "sub": "sekitar Rp150 ribu per orang"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "pilar", "bentuk": "pusaran", "arah": -1}, "arah": "Kerusakan ditaksir Rp43 triliun setahun, sekitar Rp150 ribu per orang."},
            {"tpl": "hook", "data": {"kicker": "ongkosnya pindah", "big": "ke harga barang", "sub": "dulu di jalan berlubang"}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "gudang", "bentuk": "truk", "arah": 1}, "arah": "Muatan dipangkas, truk lebih sering jalan, harga bisa naik sedikit; ongkosnya hanya pindah tempat."},
            _cta("Pilih harga naik dikit, atau jalan bolong terus?", "harga / jalan"),
        ],
        "sumber": "CNN Indonesia 1 Jan 2027; detikFinance 28-29 Des 2026 (kajian lintas lembaga); Tempo Nov 2026; Samudrafakta 1 Jan 2027 (simulasi asosiasi pengusaha truk); "
                  "Liputan6 29 Des 2026; Jurnal Teknik Sipil ITB 2025 (VDF pangkat 4); proyeksi penduduk BPS 2026; hitungan sendiri",
        "hashtag": ["#odol", "#truk", "#hargabarang"] + HASHTAG,
        "angka_pasti": True, "tanpa_tokoh": True,
    }


def garis_miskin(rng):
    """Garis kemiskinan BPS dihitung per orang; keluarga dengan belanja sama bisa beda status hanya karena jumlah anggotanya.
    Riset harian 2 Jan 2027 (angka_viral: "Rp22 ribu sehari tidak miskin"). Fakta dicek 2 Jan 2027 di dua sumber atau lebih:
    - Garis kemiskinan nasional Maret 2026 Rp669.235 per kapita per bulan (BPS siaran pers 5 Agu 2026; ANTARA, CNBC Indonesia, Kompas 5 Agu 2026).
    - Rata-rata rumah tangga miskin 4,62 anggota; garis per rumah tangga miskin Rp3.091.866 per bulan (BPS Profil Kemiskinan Maret 2026 Tabel 5;
      Bisnis.com dan CNBC Indonesia 5 Agu 2026). Rumah tangga tidak miskin rata-rata 3,73 anggota (BPS, Penghitungan dan Analisis Kemiskinan Makro 2026).
    - BPS: garis disusun bulanan dan lebih tepat dibaca per rumah tangga karena belanja dilakukan bersama (Deputi BPS, Bisnis.com/CNBC 5 Agu 2026).
    - Yang diukur pengeluaran (konsumsi), bukan gaji. Garis berbeda per provinsi dan kota/desa; naskah memakai garis nasional.
    Hitungan sendiri (contoh): belanja Rp2,7 juta sebulan: 4 orang Rp675.000 per orang (di atas garis), 5 orang Rp540.000 (di bawah).
    Rp669.235 / 30 hari = Rp22.308, "sekitar Rp22 ribu". Netral: tidak menilai keluarga besar, tidak menilai pemerintah."""
    garis, belanja = 669235, 2_700_000
    ump = {"NTT": 2602441, "Jawa Tengah": 2655454, "DI Yogyakarta": 2725000, "Jawa Timur": 2730000, "NTB": 2921059, "Jawa Barat": 3000000,
           "Bengkulu": 3059085, "Lampung": 3285152}  # UMP 2027 (Kemnaker lewat Bakom RI; Katadata 9 Des 2026, Liputan6 10 Des 2026); Lampung batas atas
    assert sum(v < 3091866 for v in ump.values()) == 7 and round(ump["Jawa Tengah"] / 4.62 / 1000) == 575
    assert (belanja // 4, belanja // 5, round(garis / 30 / 1000), belanja // 4 > garis > belanja // 5) == (675000, 540000, 22, True)
    dua = [{"label": "4 orang, per kepala", "nilai": 675, "teks": "Rp675 rb", "warna": "hijau"},
           {"label": "Tambah 1 bayi", "nilai": 540, "teks": "Rp540 rb", "warna": "merah", "sorot": True}]
    rumah = [{"label": "Satu rumah, sebulan", "nilai": 3091866, "teks": "Rp3,09 juta", "warna": "emas"},
             {"label": "Jatah satu orang", "nilai": 669235, "teks": "Rp669 rb", "warna": "biru", "sorot": True}]
    return {
        "topik": "garis_miskin", "judul": "Rp22 ribu sehari tidak miskin? Itu jatah satu orang",
        "fakta": {"garis": "garis kemiskinan nasional BPS Maret 2026: Rp669.235 per orang per bulan (sekitar Rp669 ribu)",
                  "harian": "dibagi 30 hari sekitar Rp22 ribu sehari; BPS menyusunnya sebagai angka bulanan",
                  "yang_diukur": "yang diukur belanja (pengeluaran) rumah tangga dibagi semua anggotanya, termasuk bayi, anak kecil, dan orang tua: tiap anggota satu kepala penuh; bukan gaji",
                  "rumah_tangga": "rumah tangga miskin rata-rata berisi 4,62 orang (4 sampai 5 orang), jadi garisnya sekitar Rp3,09 juta (Rp3.091.866) sebulan per rumah tangga",
                  "contoh": "contoh hitungan: dua keluarga sama-sama belanja Rp2,7 juta sebulan; isi 4 orang = Rp675 ribu per orang, di atas garis; "
                            "isi 5 orang (misalnya karena bayi baru lahir) = Rp540 ribu per orang, di bawah garis",
                  "bps_baca": "BPS menyatakan garis kemiskinan lebih tepat dibaca per rumah tangga karena belanja dilakukan bersama (sewa, listrik, beras)",
                  "ump": "garis nasional satu rumah tangga miskin (Rp3,09 juta) lebih tinggi dari UMP 2027 di tujuh provinsi: NTT Rp2.602.441, Jawa Tengah Rp2.655.454, "
                         "DI Yogyakarta Rp2.725.000, Jawa Timur Rp2.730.000, NTB Rp2.921.059, Jawa Barat Rp3.000.000, Bengkulu Rp3.059.085; di Pulau Jawa empat dari enam provinsi (Jabar, Jateng, DIY, Jatim), hanya DKI Jakarta dan Banten di atasnya",
                  "ump_per_kepala": "contoh: UMP Jawa Tengah Rp2.655.454 dibagi 4,62 orang sekitar Rp575 ribu per kepala, di bawah garis nasional Rp669 ribu; garis tiap provinsi berbeda",
                  "sebab": "garisnya per orang, jadi tambah satu anggota membagi belanja yang sama ke lebih banyak kepala"},
        "penjelasan": {
            "inti": "Rp22 ribu sehari itu garis kemiskinan per orang; dikali isi rumah tangga miskin rata-rata jadi Rp3,09 juta sebulan, lebih tinggi dari UMP 2027 di tujuh provinsi.",
            "dugaan": "Rp22 ribu sehari itu batas miskin untuk satu keluarga, jadi garisnya tidak masuk akal.",
            "contoh": "Dua keluarga sama-sama belanja Rp2,7 juta sebulan. Isi empat orang: Rp675 ribu per orang, di atas garis Rp669 ribu. Isi lima orang: Rp540 ribu, di bawah garis.",
            "sebab": "Belanja keluarga dibagi ke semua kepala, termasuk anak kecil dan orang tua; satu anggota tambahan menurunkan jatah tiap orang.",
            "arti": "Rp22 ribu sehari itu jatah satu orang; untuk rumah tangga miskin yang rata-rata 4,62 orang, garisnya sekitar Rp3,09 juta sebulan."},
        "naskah_tetap": {
            "alur": "dua_orang",
            "adegan": [
                ["Kamu pasti pernah lihat ejekan ini: hidup **Rp22 ribu** sehari kok dianggap **nggak miskin**.",
                 "Aku hitung ulang, dan ternyata yang keliru bukan angkanya, tapi cara kita membacanya."],
                ["Rp22 ribu itu jatah **satu orang**, dan di rumah, bayi pun dihitung satu orang penuh.",
                 "Rumah tangga miskin rata-rata isinya 4 sampai 5 orang, jadi garisnya ikut dikali segitu."],
                ["Misalnya keluarga empat orang belanja **Rp2,7 juta** sebulan, masih di atas garis.",
                 "Tambah satu bayi, jatah tiap kepala turun dari **Rp675 ribu** ke **Rp540 ribu**, dan keluarga itu langsung tercatat **miskin**."],
                ["Dikali isi rumah tadi, garis satu rumah tangga jadi sekitar **Rp3,09 juta** sebulan.",
                 "Angka itu lebih tinggi dari UMP 2027 di **tujuh provinsi**, termasuk **Jawa Tengah** dan **Jawa Timur**."],
                ["Jadi Rp22 ribu yang diejek itu, dikali satu rumah, justru lebih besar dari gaji minimum di sebagian besar **Pulau Jawa**."],
                ["Kirim ke teman yang pernah ngetawain angka Rp22 ribu, di rumahnya garisnya jadi berapa? **Tulis di komen**."]],
            "caption": "Rp22 ribu sehari dibilang nggak miskin? Angkanya bener, tapi itu jatah SATU orang 👀\n"
                       "Dikali isi satu rumah, garisnya Rp3,09 juta. Itu lebih tinggi dari UMP 2027 di tujuh provinsi.\n"
                       "Di rumahmu, garisnya jadi berapa?\n\n#garismiskin #bps #keuangankeluarga #valuid",
            "judul_cover": "Rp22 ribu sehari? **Itu per orang**"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "klaim yang ramai", "big": "Rp22 rb sehari", "sub": "dianggap tidak miskin?"}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "ruang", "bentuk": "retakan"}, "arah": "Klaim Rp22 ribu sehari tidak miskin; angkanya benar, bacanya salah."},
            {"tpl": "hook", "data": {"kicker": "Rp669 ribu sebulan", "big": "per kepala", "sub": "bayi pun dihitung satu orang"}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "kota", "bentuk": "pendulum"}, "arah": "Rp22 ribu itu jatah satu orang; tiap anggota, bayi pun, satu kepala."},
            {"tpl": "banding", "data": {"judul": "Rp2,7 juta dibagi per kepala", "rows": dua}, "n": 2, "warna": "merah",
             "s3d": {"suasana": "ruang", "bentuk": "timbangan"}, "arah": "Garis Rp669 ribu per kepala; empat orang Rp675 ribu di atas, lima orang Rp540 ribu di bawah."},
            {"tpl": "banding", "data": {"judul": "garis satu rumah tangga miskin", "rows": rumah, "bagi": 4.62}, "n": 2, "warna": "emas",
             "s3d": {"suasana": "gudang", "bentuk": "bagi"}, "arah": "Rp3,09 juta sebulan dibagi 4,62 kepala, tiap kepala Rp669 ribu."},
            {"tpl": "hook", "data": {"kicker": "satu gaji UMP, satu keluarga", "big": "di bawah garis", "sub": "dibagi per kepala"}, "n": 1, "warna": "hijau",
             "s3d": {"suasana": "arsip"}, "arah": "Gaji UMP di tujuh provinsi itu, dibagi keluarga rata-rata, belum sampai garis nasional."},
            _cta("Di rumahmu, garisnya jadi berapa?", "Rp2 juta / Rp3 juta"),
        ],
        "sumber": "BPS siaran pers 5 Agu 2026 dan Profil Kemiskinan di Indonesia Maret 2026 (Tabel 5); BPS Penghitungan dan Analisis Kemiskinan Makro 2026; "
                  "ANTARA, CNBC Indonesia, Bisnis.com, Kompas 5 Agu 2026; hitungan sendiri",
        "hashtag": ["#garismiskin", "#bps"] + HASHTAG,
        "angka_pasti": True, "tanpa_tokoh": True,
    }


def _bungkus(f):
    def g(rng):
        b = f(rng)
        b.setdefault("disclaimer", "Ilustrasi hitungan, bukan nasihat keuangan.")
        b.setdefault("tanpa_tokoh", False)
        return b
    g.__name__ = f.__name__; g.__doc__ = f.__doc__
    return g


_DASAR = {"volatility_drag": volatility_drag, "investor_rugi": investor_rugi, "biaya_kecil": biaya_kecil, "jebakan_dividen": jebakan_dividen,
           "pajak_dividen": pajak_dividen, "pinjol_setahun": pinjol_setahun, "deposito_riil": deposito_riil, "urutan_return": urutan_return,
           "desember_ihsg": desember_ihsg, "trading_ai": trading_ai,
           "pajak_jual_rugi": pajak_jual_rugi, "pajak_reksadana": pajak_reksadana, "pajak_kripto": pajak_kripto,
           "sering_menang": sering_menang, "per_puncak": per_puncak, "laba_buyback": laba_buyback, "obligasi_turun": obligasi_turun,
           "rights_issue": rights_issue, "asing_jual": asing_jual, "pajak_marketplace": pajak_marketplace, "juara_judol": juara_judol, "arisan_terakhir": arisan_terakhir,
          "jatuh_80": jatuh_80, "bunga_lps": bunga_lps,
          "naik_gaji_ter": naik_gaji_ter, "pajak_undian": pajak_undian, "tarif_transjakarta": tarif_transjakarta, "pnbp_tambang": pnbp_tambang,
          "dua_saham_ihsg": dua_saham_ihsg, "truk_odol": truk_odol, "garis_miskin": garis_miskin}
PEMBUAT = {k: _bungkus(v) for k, v in _DASAR.items()}
