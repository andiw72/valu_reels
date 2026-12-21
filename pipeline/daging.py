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
    m = rng.choice([10e6, 100e6]); a, b = rng.choice([(1.0, -0.5), (0.6, -0.4), (0.8, -0.45)])
    rata = (a + b) / 2 * 100; akhir = m * (1 + a) * (1 + b); maj = (math.sqrt((1 + a) * (1 + b)) - 1) * 100
    rows = [{"label": "Tahun 1", "nilai": abs(a) * 100, "teks": "+" + _p(a * 100), "warna": "hijau"},
            {"label": "Tahun 2", "nilai": abs(b) * 100, "teks": "-" + _p(-b * 100), "warna": "merah"},
            {"label": "Rata-rata", "nilai": abs(rata), "teks": "+" + _p(rata), "warna": "emas", "sorot": True}]
    return {
        "topik": "rata_rata_semu", "judul": f"Rata-rata +{_p(rata)}, uangmu tetap segini",
        "fakta": {"tahun_1": "+" + _p(a * 100), "tahun_2": "-" + _p(-b * 100), "rata_rata_return": "+" + _p(rata), "modal_contoh": rp(m),
                  "akhir": rp(akhir), "hasil_majemuk_per_tahun": _p(maj, 1)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "rata-rata return", "big": "+" + _p(rata), "sub": "tapi coba lihat saldonya"}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: sebuah produk mengiklankan rata-rata return tinggi. Kalimat 2: tapi saldo nyatanya beda jauh, kok bisa?"},
            {"tpl": "banding", "data": {"judul": "dua tahun", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Tahun pertama naik, tahun kedua turun, rata-ratanya terlihat bagus. Sebut angkanya."},
            {"tpl": "angka", "data": {"label": f"saldo akhir dari {rp_singkat(m)}", "nilai": akhir, "teks": rp(akhir), "fmt": "rp",
                                      "sub": f"hasil majemuk {_p(maj, 1)} per tahun"},
             "n": 3, "warna": "merah", "arah": "Saldo akhir dan hasil majemuk per tahun yang sebenarnya. Jelaskan: rata-rata biasa tidak sama dengan hasil yang kamu terima."},
            {"tpl": "daftar", "data": {"judul": "yang harus ditanya", "items": [{"t": "Hasil majemuk (CAGR)"}, {"t": "Bukan rata-rata tahunan"},
                                                                              {"t": "Turun terdalam berapa"}]},
             "n": 3, "warna": "emas", "arah": "Tiga pertanyaan yang dipakai analis profesional untuk membaca klaim return. Tanpa angka baru, tanpa nasihat umum."},
            _cta("Pernah lihat iklan return rata-rata tinggi?", "pernah"),
        ],
        "hashtag": ["#return", "#reksadana"] + HASHTAG,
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
                  "rumus": "dividend yield = dividen per saham / harga saham",
                  "catatan": "pada tanggal cum-ex dividen, harga saham biasanya turun kira-kira sebesar dividennya"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "dividend yield", "big": _p(y1), "sub": "kenapa bisa setinggi ini?"}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: ada saham dengan dividend yield sangat tinggi. Kalimat 2: pertanyaan, dari mana angka itu datang?"},
            {"tpl": "banding", "data": {"judul": f"dividen sama, {rp(d)} per saham", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Rumusnya dividen dibagi harga. Dividen tidak berubah, harganya yang jatuh setengah, yield jadi dua kali lipat. Sebut angkanya."},
            {"tpl": "daftar", "data": {"judul": "dua jebakan", "items": [{"t": "Yield naik karena harga jatuh"}, {"t": "Dividen tahun lalu, bukan janji"},
                                                                       {"t": "Harga turun saat cum-ex"}]},
             "n": 3, "warna": "merah", "arah": ("Mekanisme: yield memakai dividen tahun lalu, padahal pasar menjatuhkan harga karena memperkirakan laba turun. "
                                                 "Pada tanggal cum-ex harga biasanya turun kira-kira sebesar dividen. Tanpa angka baru.")},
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
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pajak jual saham", "big": "rugi tetap bayar", "sub": "kok bisa?"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: jual saham dalam keadaan rugi, tetap dipotong pajak. Kalimat 2: pertanyaan kenapa, tanpa menjawab dulu."},
            {"tpl": "mitos", "data": {"mitos": "Pajak saham dihitung dari untung", "fakta": "Dihitung 0,1% dari nilai jual, untung atau rugi"},
             "n": 2, "warna": "emas", "arah": "Anggapan umum lalu faktanya: dasar pajaknya nilai jual bruto, bukan keuntungan. Sebut nama aturannya sekali."},
            {"tpl": "banding", "data": {"judul": f"beli {rp_singkat(beli)}", "rows": rows}, "n": 3, "warna": "emas",
             "arah": "Dua contoh dari FAKTA: jual rugi tetap dipotong sekian; jual untung dipotong sekian. Sebut nominalnya persis."},
            {"tpl": "angka", "data": {"label": "pajak dibanding untung", "nilai": efektif, "teks": _p(efektif, 1), "fmt": "num",
                                      "sub": "sisi lain pajak final"},
             "n": 2, "warna": "hijau", "arah": ("Belokan: saat untung, pajaknya justru hanya sekian persen dari untung (angka di FAKTA). "
                                                 "Implikasi: kerugian tidak bisa dikurangkan karena final. Tanpa nasihat.")},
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


def _bungkus(f):
    def g(rng):
        b = f(rng)
        b.setdefault("disclaimer", "Ilustrasi hitungan, bukan nasihat keuangan.")
        b.setdefault("tanpa_tokoh", False)
        return b
    g.__name__ = f.__name__; g.__doc__ = f.__doc__
    return g


_DASAR = {"volatility_drag": volatility_drag, "rata_rata_semu": rata_rata_semu, "biaya_kecil": biaya_kecil, "jebakan_dividen": jebakan_dividen,
           "pajak_dividen": pajak_dividen, "pinjol_setahun": pinjol_setahun, "deposito_riil": deposito_riil, "urutan_return": urutan_return,
           "desember_ihsg": desember_ihsg, "trading_ai": trading_ai,
           "pajak_jual_rugi": pajak_jual_rugi, "pajak_reksadana": pajak_reksadana}
PEMBUAT = {k: _bungkus(v) for k, v in _DASAR.items()}
