"""Bank topik. Tiap topik menghitung angkanya sendiri (rumus di sini, bukan dari AI) dan menyusun rencana adegan:
template, data visual, jumlah kalimat, dan arahan isi kalimat. Gemini hanya menulis kalimatnya (naskah.py).

Kunci keluaran `bahan`:
  topik, judul, fakta (teks angka yang boleh dipakai), adegan [{tpl, data, n, arah, warna}], disclaimer, hashtag
"""
import math
import datetime as dt
import json
import os
import random

from angka import durasi, durasi_label, num, pct, rp, rp_label, rp_singkat

HASHTAG_DASAR = ["#keuanganpribadi", "#literasikeuangan", "#valuid"]


def _fv(bulanan, th, r):
    i, n = r / 12, int(round(th * 12))
    return bulanan * n if i == 0 else bulanan * ((1 + i) ** n - 1) / i


def _bulan_ke_target(target, bulanan, r):
    if r == 0:
        return target / bulanan
    i = r / 12
    return math.log(1 + target * i / bulanan) / math.log(1 + i)


def _cta(tanya, ketik):
    return {"tpl": "cta", "data": {"tanya": tanya, "ketik": ketik}, "n": 1,
            "arah": f"Ajak penonton menjawab di komentar: '{tanya}'. Satu kalimat pendek, sebut 'tulis di komen'.", "warna": "hijau"}


# ------------------------------------------------------------------ topik berangka
def cicilan_flat(rng):
    barang, harga = rng.choice([("HP baru", 6e6), ("laptop", 9e6), ("HP baru", 4.5e6), ("motor", 22e6), ("TV", 5e6)])
    r = rng.choice([0.0195, 0.0225, 0.0249, 0.0295]); n = rng.choice([12, 12, 18, 24])
    cic = harga / n + harga * r; total = cic * n; bunga = total - harga
    lo, hi = 0.0, 1.0
    for _ in range(100):  # bunga efektif per bulan (anuitas setara)
        m = (lo + hi) / 2
        lo, hi = (m, hi) if harga < cic * (1 - (1 + m) ** -n) / m else (lo, m)
    ef = round(lo * 100); eft = ef * 12
    pr = num(r * 100, 2)
    return {
        "topik": "cicilan_flat", "judul": f"Bunga cicilan {pr}% sebulan",
        "fakta": {"barang": barang, "harga": rp(harga), "harga_singkat": rp_singkat(harga), "bunga_flat": pr + "% per bulan",
                  "tenor": f"{n} bulan", "cicilan_per_bulan": rp(cic), "total_bayar": rp(total), "total_bunga": rp_singkat(bunga),
                  "bunga_efektif": f"±{ef}% per bulan", "bunga_efektif_tahun": f"±{eft}% per tahun"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "bunga cuma", "big": pr + "%", "strike": True, "kicker2": "aslinya", "big2": f"±{ef}%",
                                     "sub": "per bulan"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: tawaran cicilan '{pr}% sebulan' terdengar kecil. Kalimat 2: kalau dihitung, bunga aslinya ±{ef}% per bulan."},
            {"tpl": "angka", "data": {"label": "total bayar", "nilai": total, "teks": rp(total), "fmt": "rp",
                                      "sub": f"{barang} {rp(harga)}, cicil {n}x",
                                      "bagian": [{"label": "Harga", "nilai": harga, "teks": rp_label(harga), "warna": "biru"},
                                                 {"label": "Bunga", "nilai": bunga, "teks": rp_label(bunga), "warna": "emas"}]},
             "n": 2, "warna": "emas", "arah": f"Kalimat 1: {barang} {rp(harga)} dicicil {n} kali, totalnya {rp(total)}. "
                                                f"Kalimat 2: bunganya saja {rp_singkat(bunga)}."},
            {"tpl": "mitos", "data": {"mitos": "Bunga dihitung dari sisa utang", "fakta": "Bunga flat dihitung dari harga awal, padahal utangmu terus turun"},
             "n": 2, "warna": "biru", "arah": "Kalimat 1: banyak yang kira bunga dihitung dari sisa utang. Kalimat 2: bunga flat tetap dihitung dari harga awal, "
                                              f"makanya efektifnya ±{eft}% per tahun."},
            _cta("Bunga cicilanmu berapa persen?", f"{pr}% sebulan"),
        ],
        "disclaimer": "Ilustrasi bunga flat, tanpa biaya admin. Bukan nasihat keuangan.",
        "hashtag": ["#cicilan", "#paylater"] + HASHTAG_DASAR,
    }


def target_tabungan(rng):
    target = rng.choice([50e6, 100e6, 100e6, 200e6]); r = 0.06
    setoran = sorted(rng.sample([500e3, 1e6, 1.5e6, 2e6, 3e6, 5e6], 4))
    rows = []
    for s in setoran:
        b = _bulan_ke_target(target, s, r)
        rows.append({"label": rp_label(s), "nilai": b, "teks": durasi_label(b), "warna": "emas" if b > 60 else "hijau"})
    rows[-1]["sorot"] = True
    b0, b1 = _bulan_ke_target(target, setoran[0], 0), _bulan_ke_target(target, setoran[0], r)
    return {
        "topik": "target_tabungan", "judul": f"{rp_singkat(target)} pertama",
        "fakta": {"target": rp(target), "target_singkat": rp_singkat(target), "return": "6% per tahun",
                  **{f"setor_{i}": f"{rp_singkat(s)} per bulan = {durasi(_bulan_ke_target(target, s, r))}" for i, s in enumerate(setoran)},
                  "tanpa_investasi_setoran_terkecil": durasi(b0), "dengan_investasi_setoran_terkecil": durasi(b1)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "target", "big": rp(target), "sub": "lebih cepat, caranya?"}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: mau {rp_singkat(target)} pertama lebih cepat? Kalimat 2: kuncinya ternyata besar setoran, bukan return."},
            {"tpl": "banding", "data": {"judul": f"setoran per bulan, return 6%", "rows": rows}, "n": 3, "warna": "hijau",
             "arah": "Bacakan baris paling atas, satu di tengah, dan baris terbawah (yang disorot), dengan durasinya. Tiga kalimat."},
            {"tpl": "angka", "data": {"label": f"setor {rp_singkat(setoran[0])}/bulan", "nilai": b0 / 12, "teks": durasi(b0), "fmt": "num",
                                      "dec": 1, "sub": f"tanpa investasi; dengan 6%: {durasi(b1)}"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: tanpa investasi, setoran {rp_singkat(setoran[0])} butuh {durasi(b0)}. Kalimat 2: dengan return 6% jadi {durasi(b1)}; "
                     "di awal, setoran lebih berpengaruh."},
            _cta("Setoranmu per bulan berapa?", rp_label(setoran[1])),
        ],
        "disclaimer": "Ilustrasi matematis, return 6%/th majemuk bulanan. Bukan jaminan.",
        "hashtag": ["#nabung", "#investasipemula"] + HASHTAG_DASAR,
    }


def jajan_harian(rng):
    apa, x = rng.choice([("kopi kekinian", 25e3), ("jajan online", 30e3), ("kopi", 20e3), ("ongkir dan jajan", 35e3)])
    th = rng.choice([5, 10]); setahun = x * 365; bulanan = x * 30; fv = _fv(bulanan, th, 0.06); pokok = bulanan * th * 12
    return {
        "topik": "jajan_harian", "judul": f"{apa} {rp_singkat(x)} sehari",
        "fakta": {"jajan": apa, "per_hari": rp(x), "per_hari_singkat": rp_singkat(x), "setahun": rp(setahun), "per_bulan": rp(bulanan),
                  "tahun": f"{th} tahun", "diinvestasikan": rp(fv), "diinvestasikan_singkat": rp_singkat(fv), "setoran_total": rp_singkat(pokok)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"{apa} sehari", "big": rp(x), "sub": "kecil? coba hitung"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: {apa} {rp_singkat(x)} sehari kelihatan kecil. Kalimat 2: coba kita hitung."},
            {"tpl": "angka", "data": {"label": "setahun", "nilai": setahun, "teks": rp(setahun), "fmt": "rp", "sub": f"{rp_singkat(x)} x 365 hari"},
             "n": 2, "warna": "emas", "arah": f"Kalimat 1: setahun jadi {rp(setahun)}. Kalimat 2: kalimat penegas singkat, tanpa angka baru."},
            {"tpl": "banding", "data": {"judul": f"{th} tahun, {rp_label(bulanan)}/bulan", "rows": [
                {"label": "Habis", "nilai": 0.0001, "teks": "Rp0", "warna": "abu"},
                {"label": "Ditabung", "nilai": pokok, "teks": rp_label(pokok), "warna": "biru"},
                {"label": "Investasi 6%", "nilai": fv, "teks": rp_label(fv), "warna": "hijau", "sorot": True}]}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: kalau {rp_singkat(bulanan)} per bulan itu diinvestasikan 6% selama {th} tahun. Kalimat 2: hasilnya sekitar {rp_singkat(fv)}."},
            _cta("Pengeluaran kecil harianmu apa?", "kopi tiap pagi"),
        ],
        "disclaimer": "Ilustrasi 30 hari/bulan, return 6%/th. Bukan jaminan hasil.",
        "hashtag": ["#hematpangkal", "#nabung"] + HASHTAG_DASAR,
    }


def inflasi(rng):
    uang = rng.choice([10e6, 50e6, 100e6]); p = 0.03
    rows = [{"label": "Sekarang", "nilai": uang, "teks": rp_label(uang), "warna": "hijau"}]
    for th in (10, 20):
        v = uang / (1 + p) ** th
        rows.append({"label": f"{th} tahun", "nilai": v, "teks": rp_label(v), "warna": "emas"})
    v20 = uang / (1 + p) ** 20
    return {
        "topik": "inflasi", "judul": "Uang diam di rekening",
        "fakta": {"uang": rp(uang), "uang_singkat": rp_singkat(uang), "inflasi": "3% per tahun",
                  "nilai_10_tahun": rows[1]["teks"].replace(" jt", " juta"), "nilai_20_tahun": rp_singkat(v20)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "uang diam di rekening", "big": rp(uang), "sub": "nilainya pelan-pelan turun"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: {rp_singkat(uang)} disimpan saja, jumlahnya tetap. Kalimat 2: tapi daya belinya turun tiap tahun."},
            {"tpl": "banding", "data": {"judul": "daya beli, inflasi 3%/th", "rows": rows}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: dengan inflasi 3% per tahun, 10 tahun lagi daya belinya tinggal sekitar {rows[1]['teks'].replace(' jt', ' juta')}. "
                     f"Kalimat 2: 20 tahun lagi tinggal sekitar {rp_singkat(v20)}."},
            {"tpl": "daftar", "data": {"judul": "biar tidak tergerus", "items": [
                {"t": "Pisahkan dana darurat"}, {"t": "Sisanya jangan cuma diam"}, {"t": "Pilih instrumen sesuai tujuan"}]}, "n": 3, "warna": "hijau",
             "arah": "Tiga kalimat pendek, satu per poin daftar, tanpa angka dan tanpa menyebut produk tertentu."},
            _cta("Uang daruratmu disimpan di mana?", "tabungan biasa"),
        ],
        "disclaimer": "Ilustrasi inflasi 3%/th tetap. Bukan nasihat keuangan.",
        "hashtag": ["#inflasi"] + HASHTAG_DASAR,
    }


def dana_darurat(rng):
    e = rng.choice([3e6, 4e6, 5e6, 6e6])
    rows = [{"label": "Lajang", "nilai": 3 * e, "teks": rp_label(3 * e), "warna": "hijau"},
            {"label": "Menikah", "nilai": 6 * e, "teks": rp_label(6 * e), "warna": "hijau"},
            {"label": "Ada anak", "nilai": 9 * e, "teks": rp_label(9 * e), "warna": "emas"},
            {"label": "Freelance", "nilai": 12 * e, "teks": rp_label(12 * e), "warna": "emas", "sorot": True}]
    return {
        "topik": "dana_darurat", "judul": "Dana darurat idealmu",
        "fakta": {"pengeluaran": rp(e) + " per bulan", "lajang": "3x pengeluaran = " + rp_singkat(3 * e), "menikah": "6x = " + rp_singkat(6 * e),
                  "ada_anak": "9x = " + rp_singkat(9 * e), "freelance": "12x = " + rp_singkat(12 * e)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pengeluaran per bulan", "big": rp(e), "sub": "dana daruratmu harus berapa?"}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: pengeluaranmu {rp_singkat(e)} sebulan. Kalimat 2: dana daruratmu idealnya berapa?"},
            {"tpl": "banding", "data": {"judul": "patokan umum", "rows": rows}, "n": 3, "warna": "hijau",
             "arah": "Tiga kalimat: lajang 3 kali pengeluaran, menikah 6 kali, freelance 12 kali, sebut nominalnya. Sebut ini patokan umum."},
            {"tpl": "daftar", "data": {"judul": "simpan di tempat yang", "items": [{"t": "Mudah dicairkan"}, {"t": "Nilainya stabil"},
                                                                                   {"t": "Terpisah dari rekening harian"}]}, "n": 3, "warna": "hijau",
             "arah": "Tiga kalimat pendek tentang syarat tempat menyimpan dana darurat, satu per poin, tanpa menyebut produk."},
            _cta("Dana daruratmu sudah berapa kali pengeluaran?", "baru 2x"),
        ],
        "disclaimer": "Patokan umum, sesuaikan kondisimu. Bukan nasihat keuangan.",
        "hashtag": ["#danadarurat"] + HASHTAG_DASAR,
    }


def mulai_umur(rng):
    s = rng.choice([500e3, 1e6]); r = 0.06; akhir = 55
    a, b = rng.choice([(25, 35), (22, 32), (25, 30)])
    fa, fb = _fv(s, akhir - a, r), _fv(s, akhir - b, r)
    return {
        "topik": "mulai_umur", "judul": f"Mulai umur {a} vs {b}",
        "fakta": {"setoran": rp_singkat(s) + " per bulan", "return": "6% per tahun", "sampai_umur": str(akhir),
                  f"mulai_{a}": rp_singkat(fa), f"mulai_{b}": rp_singkat(fb), "selisih": rp_singkat(fa - fb)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "telat mulai", "big": f"{b - a} tahun", "sub": "bedanya bisa ratusan juta"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: telat mulai investasi {b - a} tahun, apa bedanya? Kalimat 2: ternyata selisihnya besar."},
            {"tpl": "banding", "data": {"judul": f"{rp_label(s)}/bulan sampai umur {akhir}", "rows": [
                {"label": f"Mulai {a}", "nilai": fa, "teks": rp_label(fa), "warna": "hijau", "sorot": True},
                {"label": f"Mulai {b}", "nilai": fb, "teks": rp_label(fb), "warna": "emas"}]}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: {rp_singkat(s)} per bulan dari umur {a} sampai {akhir} jadi sekitar {rp_singkat(fa)}. "
                     f"Kalimat 2: mulai umur {b} cuma sekitar {rp_singkat(fb)}."},
            {"tpl": "angka", "data": {"label": "selisihnya", "nilai": fa - fb, "teks": rp(fa - fb), "fmt": "rp", "sub": "padahal setorannya sama"},
             "n": 2, "warna": "hijau", "arah": f"Kalimat 1: selisihnya {rp_singkat(fa - fb)}. Kalimat 2: waktu adalah modal terbesar."},
            _cta("Kamu mulai investasi umur berapa?", f"umur {a}"),
        ],
        "disclaimer": "Ilustrasi return 6%/th majemuk bulanan. Bukan jaminan hasil.",
        "hashtag": ["#investasipemula"] + HASHTAG_DASAR,
    }


def anggaran_503020(rng):
    g = float(os.environ["GAJI"]) if os.environ.get("GAJI") else rng.choice([4e6, 5e6, 6e6, 8e6, 10e6])
    rows = [{"label": "Kebutuhan", "nilai": 0.5 * g, "teks": rp_label(0.5 * g), "warna": "biru"},
            {"label": "Keinginan", "nilai": 0.3 * g, "teks": rp_label(0.3 * g), "warna": "emas"},
            {"label": "Tabungan", "nilai": 0.2 * g, "teks": rp_label(0.2 * g), "warna": "hijau", "sorot": True}]
    return {
        "topik": "anggaran_503020", "judul": f"Gaji {rp_singkat(g)} dibagi ke mana",
        "fakta": {"gaji": rp(g), "gaji_singkat": rp_singkat(g), "kebutuhan_50": rp_singkat(0.5 * g), "keinginan_30": rp_singkat(0.3 * g),
                  "tabungan_20": rp_singkat(0.2 * g), "tabungan_setahun": rp_singkat(0.2 * g * 12)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "gaji sebulan", "big": rp(g), "sub": "habis sebelum akhir bulan?"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: gaji {rp_singkat(g)} tapi selalu habis? Kalimat 2: coba aturan 50 30 20."},
            {"tpl": "banding", "data": {"judul": "aturan 50/30/20", "rows": rows}, "n": 3, "warna": "hijau",
             "arah": "Tiga kalimat: 50% kebutuhan, 30% keinginan, 20% tabungan, masing-masing dengan nominalnya."},
            {"tpl": "angka", "data": {"label": "tabungan setahun", "nilai": 0.2 * g * 12, "teks": rp(0.2 * g * 12), "fmt": "rp",
                                      "sub": "kalau disiplin tiap bulan"}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: setahun terkumpul {rp_singkat(0.2 * g * 12)}. Kalimat 2: kuncinya sisihkan di awal, bukan sisa."},
            _cta("Gajimu habis paling banyak buat apa?", "makan di luar"),
        ],
        "disclaimer": "Aturan praktis, sesuaikan kondisimu. Bukan nasihat keuangan.",
        "hashtag": ["#atur keuangan".replace(" ", ""), "#budgeting"] + HASHTAG_DASAR,
    }


def kpr_tenor(rng):
    P = rng.choice([300e6, 500e6, 750e6]); r = 0.08
    rows = []
    for th in (10, 15, 20):
        i, n = r / 12, th * 12; pay = P * i / (1 - (1 + i) ** -n); rows.append((th, pay, pay * n - P))
    return {
        "topik": "kpr_tenor", "judul": f"KPR {rp_singkat(P)}: 10 vs 20 tahun",
        "fakta": {"pinjaman": rp_singkat(P), "bunga": "8% per tahun (ilustrasi tetap)",
                  **{f"tenor_{th}": f"cicilan {rp_singkat(p)}/bulan, total bunga {rp_singkat(b)}" for th, p, b in rows}},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "pinjaman kpr", "big": rp(P), "sub": "pilih 10 atau 20 tahun?"}, "n": 2, "warna": "biru",
             "arah": f"Kalimat 1: KPR {rp_singkat(P)}, pilih tenor 10 atau 20 tahun? Kalimat 2: cicilan kecil belum tentu murah."},
            {"tpl": "banding", "data": {"judul": "total bunga, 8%/th", "rows": [
                {"label": f"{th} tahun", "nilai": b, "teks": rp_label(b), "warna": "hijau" if th == 10 else "emas", "sorot": th == 20}
                for th, p, b in rows]}, "n": 3, "warna": "emas",
             "arah": "Tiga kalimat: total bunga tenor 10, 15, dan 20 tahun dengan nominalnya."},
            {"tpl": "angka", "data": {"label": "cicilan 20 tahun", "nilai": rows[2][1], "teks": rp(rows[2][1]), "fmt": "rp",
                                      "sub": f"10 tahun: {rp(rows[0][1])}/bulan"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: tenor 20 tahun cicilannya {rp_singkat(rows[2][1])} per bulan, lebih ringan. Kalimat 2: tapi total bunganya "
                     f"{rp_singkat(rows[2][2])}, jauh lebih besar dari 10 tahun."},
            _cta("Kamu pilih tenor berapa tahun?", "15 tahun"),
        ],
        "disclaimer": "Ilustrasi bunga tetap 8%/th, tanpa biaya lain. Bukan nasihat keuangan.",
        "hashtag": ["#kpr", "#rumahpertama"] + HASHTAG_DASAR,
    }


# ------------------------------------------------------------------ topik checklist dan mitos (tanpa angka hitungan)
CHECKLIST = {
    "akhir_bulan": ("5 hal sebelum gajian berikutnya", ["Catat sisa saldo", "Cek tagihan minggu depan", "Hentikan langganan tak terpakai",
                                                       "Sisihkan tabungan di awal", "Tentukan batas jajan"]),
    "sebelum_cicilan": ("Sebelum ambil cicilan", ["Hitung total bayar", "Cek bunga efektif", "Bandingkan dengan nabung dulu",
                                                 "Cek denda telat bayar", "Pastikan cicilan tidak berat"]),
    "pinjol_ilegal": ("Tanda pinjol ilegal", ["Tidak terdaftar di OJK", "Minta akses kontak dan galeri", "Bunga dan biaya tidak jelas",
                                             "Menawarkan lewat SMS atau WA pribadi", "Penagihan disertai ancaman"]),
    "awal_tahun": ("Cek keuangan awal tahun", ["Hitung total aset dan utang", "Cari 3 pengeluaran terbesar", "Matikan langganan tak terpakai",
                                              "Cek dana darurat", "Tulis 1 target keuangan"]),
    "checkout_promo": ("Sebelum checkout promo", ["Cek harga sebelum promo", "Hitung total plus ongkir", "Hindari cicilan barang konsumtif",
                                                  "Belanja pakai budget, bukan keranjang", "Tunda sehari sebelum bayar"]),
    "gaji_pertama": ("Gaji pertama, lakukan ini", ["Bayar kewajiban dulu", "Sisihkan tabungan otomatis", "Mulai dana darurat",
                                                  "Catat pengeluaran sebulan", "Hindari cicilan konsumtif"]),
}
MITOS = [
    ("Bunga 0% pasti gratis", "Sering ada biaya admin atau harga barang lebih mahal"),
    ("Investasi harus nunggu kaya", "Bisa mulai dari nominal kecil, yang penting rutin"),
    ("Nabung saja sudah cukup", "Tabungan tanpa imbal hasil bisa kalah oleh inflasi"),
    ("Kartu kredit pasti bikin utang", "Bermasalah kalau tagihan tidak dibayar penuh"),
    ("Dana darurat boleh dipakai liburan", "Dana darurat hanya untuk kejadian tak terduga"),
    ("Gaji naik pasti makin kaya", "Kalau gaya hidup ikut naik, sisa uang tetap sama"),
]


def checklist(rng, pilih=None):
    k = pilih or rng.choice([x for x in CHECKLIST if x != "checkout_promo"]); judul, items = CHECKLIST[k]
    return {
        "topik": "checklist_" + k, "judul": judul, "fakta": {"daftar": "; ".join(items)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "simpan dulu", "big": judul.split(",")[0] if len(judul) < 24 else f"{len(items)} langkah",
                                     "sub": judul if len(judul) >= 24 else None}, "n": 1, "warna": "hijau",
             "arah": f"Satu kalimat pembuka yang membuat penasaran tentang '{judul}', ajak simpan video ini."},
            {"tpl": "daftar", "data": {"judul": judul, "items": [{"t": t} for t in items]}, "n": len(items), "warna": "hijau",
             "arah": f"{len(items)} kalimat pendek, satu per poin daftar secara berurutan, mulai dengan 'Satu,', 'Dua,' dst. Tanpa angka lain."},
            _cta("Nomor berapa yang paling susah?", "nomor 3"),
        ],
        "disclaimer": "Informasi umum. Bukan nasihat keuangan.",
        "hashtag": ["#checklistkeuangan"] + HASHTAG_DASAR,
    }


def mitos_fakta(rng):
    m, f = rng.choice(MITOS)
    return {
        "topik": "mitos_fakta", "judul": m, "fakta": {"mitos": m, "fakta": f},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "banyak yang percaya", "big": "MITOS?", "sub": m}, "n": 1, "warna": "emas",
             "arah": f"Satu kalimat: banyak yang percaya '{m}'. Benar nggak?"},
            {"tpl": "mitos", "data": {"mitos": m, "fakta": f}, "n": 2, "warna": "biru",
             "arah": f"Kalimat 1: ulang mitosnya singkat. Kalimat 2: faktanya: {f}."},
            _cta("Mitos apa lagi yang pernah kamu dengar?", "asuransi buang uang"),
        ],
        "disclaimer": "Informasi umum. Bukan nasihat keuangan.",
        "hashtag": ["#mitoskeuangan"] + HASHTAG_DASAR,
    }


# ------------------------------------------------------------------ harga wajar (data model valu.id, 3x seminggu)
PER_KEL = {"A": None, "B": 5, "C": 8, "D": 6, "E": 6}
SUPA = "https://ombpfrcphvcfkmytgrih.supabase.co"
SUPA_KEY = "sb_publishable_NO1kvExavFNtoIx70hYeEg_ERCnrLxp"  # kunci publik (baca saja), sama dengan web valu.id


def emiten_db():
    """Data emiten dari Supabase valu.id/IHSG (baca publik). {kode: data}."""
    import json, urllib.parse, urllib.request
    out, off = {}, 0
    while True:
        q = urllib.parse.urlencode({"koleksi": "eq.emiten", "select": "id,data", "order": "id", "limit": 500, "offset": off})
        r = urllib.request.Request(f"{SUPA}/rest/v1/dok?{q}", headers={"apikey": SUPA_KEY, "Authorization": "Bearer " + SUPA_KEY})
        with urllib.request.urlopen(r, timeout=60) as f:
            rows = json.load(f)
        out.update({x["id"]: x["data"] or {} for x in rows})
        if len(rows) < 500:
            return out
        off += 500


def _kurs(d):
    """Kurs konversi laporan mata uang asing yang dipakai model valu.id (field `kurs`: {v, cur, src, tgl}); None bila IDR/tidak ada."""
    k = d.get("kurs")
    if isinstance(k, str):
        try:
            k = json.loads(k)
        except ValueError:
            return None
    if (d.get("cur") or "IDR") == "IDR" or not isinstance(k, dict) or not k.get("v"):
        return None
    return k


def calon_wajar(db, hindari=()):
    """Emiten likuid dengan data model lengkap; urut nilai transaksi (adv) terbesar."""
    c = []
    for k, d in db.items():
        try:
            p, f, b, rn, fr = (float(d.get(x) or 0) for x in ("p", "f", "bvps", "rn", "froe"))
        except (TypeError, ValueError):
            continue
        pair = d.get("fcfe") if d.get("fam") == "A" else d.get("fper")
        if min(p, f, b, fr) <= 0 or not pair or not (3 < rn <= 30) or k in hindari:
            continue
        if (d.get("cur") or "IDR") != "IDR" and not _kurs(d):  # laporan dolar: model valu.id sudah dikonversi ke rupiah (field kurs)
            continue
        c.append((float(d.get("adv") or 0), k))
    return [k for _, k in sorted(c, reverse=True)]


BEDAH_URUTAN = ["DEWA", "BBCA", ("RATU", "RAJA"), "WIFI", "BMRI"]  # pemilik 13 Des 2026 00:19, setelah antrean detak; lalu aturan biasa
KAITAN = {("RATU", "RAJA"): {"teks": ("PT Rukun Raharja Tbk (RAJA) adalah pemegang saham pengendali PT Raharja Energi Cepu Tbk (RATU), "
                                     "anak usahanya di bisnis hulu migas. Kepemilikan RAJA di RATU 68,68% dan bisa terdilusi menjadi 62,43% "
                                     "bila seluruh saham baru private placement RATU terserap."),
                             "sumber": "Bisnis.com, 31 Juli 2026"}}


def harga_wajar(rng, db=None, hindari=(), kode=None, gaya_lama=False):
    """Bedah saham (sejak 13 Des 2026: isi kartu emiten valu.id + berita terkait, pipeline/kartu.py).
    kode: dari urutan pemilik, antrean permintaan, atau dipaksa; selain itu acak dari 25 terlikuid. Pasangan (tuple) = bedah_duo."""
    db = db or emiten_db()
    if isinstance(kode, (tuple, list)):
        import kartu
        return kartu.bedah_duo(rng, db, kode[0], kode[1], KAITAN[tuple(kode)])
    calon = calon_wajar(db, hindari)[:40]
    if not calon:
        raise RuntimeError("tidak ada emiten dengan data harga wajar lengkap")
    k = kode if kode and kode in db and float(db[kode].get("p") or 0) > 0 and float(db[kode].get("f") or 0) > 0 else rng.choice(calon[:25])
    if not gaya_lama:
        import kartu
        return kartu.bedah_saham(rng, db, k)
    d = db[k]
    p, f, bvps, rn, froe = (float(d[x]) for x in ("p", "f", "bvps", "rn", "froe"))
    bank = d.get("fam") == "A"
    kedua = float(d["fcfe"] if bank else d["fper"])
    eps_n = rn * bvps / 100
    per = None if bank else max(1, round(kedua / eps_n))
    gap = (1 - p / f) * 100  # "x% di bawah harga wajar" = pembagi harga wajar, bukan harga kini (salah sampai 23 Des 2026: 745 vs 1.302 tertulis 75%, benar 43%)
    posisi = "di bawah" if gap > 0 else "di atas"
    asof = str(d.get("asof") or "").split(" ")[0]
    kx = _kurs(d)
    rows = [{"label": "Harga kini", "nilai": p, "teks": rp(p), "warna": "biru"},
            {"label": "Fair ROE", "nilai": froe, "teks": rp(froe), "warna": "abu"},
            {"label": "FCFE" if bank else "Fair PER", "nilai": kedua, "teks": rp(kedua), "warna": "abu"},
            {"label": "Wajar", "nilai": f, "teks": rp(f), "warna": "hijau" if gap > 0 else "emas", "sorot": True}]
    # gaya profesional tanpa tokoh, penuh grafik, penjelasan ringan (keputusan pemilik 10 Des 2026 malam); template di remotion/src/hw.tsx
    adeg2 = ({"tpl": "hw_bar", "data": {"judul": "cara 2: uang untuk pemegang saham", "sub": "khusus bank",
                                        "ket": "arus kas yang bisa dibagikan, dihitung ke nilai hari ini", "hasil": kedua}, "n": 1, "warna": "biru",
              "arah": f"Satu kalimat santai: khusus bank, cara kedua melihat uang yang bisa dibagikan ke pemegang saham, hasilnya sekitar {rp(kedua)}."} if bank else
             {"tpl": "hw_per", "data": {"judul": "cara 2: laba setahun x pengali", "sub": "berapa kali laba setahun yang pantas dibayar",
                                        "eps": eps_n, "per": per, "hasil": kedua}, "n": 2, "warna": "biru",
              "arah": (f"Kalimat 1: tiap lembar saham menghasilkan laba sekitar {rp(eps_n)} setahun. Kalimat 2: kalau pantasnya dihargai {per} kali "
                       f"laba itu, hasilnya sekitar {rp(kedua)}. Bahasa santai, boleh analogi warung, tanpa istilah teknis selain 'laba'.")})
    return {
        "topik": "harga_wajar", "kode": k, "judul": f"Harga wajar {k}",
        "fakta": {"kode": k, "harga": rp(p), "bvps": rp(bvps), "roe_normal": num(rn, 1) + "%", "coe": "15%", "g": "3%",
                  "fair_roe": rp(froe), ("fcfe" if bank else "fair_per"): rp(kedua), **({} if bank else {"eps_normal": rp(eps_n), "per": str(per)}),
                  "harga_wajar": rp(f), "selisih": f"{num(abs(gap), 0)}% {posisi} harga wajar", "data_per": asof,
                  **({"laporan": f"dalam dolar AS, dikonversi kurs {rp(float(kx['v']))} ({kx.get('src', '')}, {kx.get('tgl', '')})"} if kx else {})},
        "adegan": [
            {"tpl": "hw_hook", "data": {"kode": k, "teks": rp(p), "harga": p, "label": "harga saham sekarang", "sub": "harga pantas?"}, "n": 2, "warna": "biru",
             "arah": f"Kalimat 1: harga saham {k} sekarang {rp(p)}. Kalimat 2: tapi pantasnya berapa? Kita hitung pakai 2 cara gampang."},
            {"tpl": "hw_roe", "data": {"judul": "cara 1: modal x kemampuan cetak laba", "sub": "seperti menilai usaha dari modal dan labanya",
                                       "bvps": bvps, "roe": rn, "hasil": froe}, "n": 2, "warna": "biru",
             "arah": (f"Kalimat 1: tiap lembar saham punya modal bersih sekitar {rp(bvps)}, dan dari tiap Rp100 modal perusahaan menghasilkan laba "
                      f"sekitar {num(rn, 1)}% per tahun. Kalimat 2: dari situ harga pantasnya sekitar {rp(froe)}. Bahasa santai, tanpa istilah BVPS/ROE.")},
            adeg2,
            {"tpl": "hw_garis", "data": {"judul": f"{k}, data {asof}", "sub": "rata-rata dua cara", "harga": p, "cara1": froe, "cara2": kedua, "wajar": f,
                                         "lab1": "cara 1", "lab2": "cara 2"}, "n": 2, "warna": "hijau" if gap > 0 else "emas",
             "arah": f"Kalimat 1: rata-rata kedua cara, harga wajar sekitar {rp(f)}. Kalimat 2: harga sekarang {num(abs(gap), 0)}% {posisi} "
                     "harga wajar. Jangan pakai kata beli, jual, murah, mahal, atau rekomendasi."},
            _cta("Emiten apa yang mau dihitung berikutnya?", "TLKM" if k != "TLKM" else "BBRI"),
        ],
        "disclaimer": ("Hitungan model sederhana. " + (f"Laporan keuangan {k} dalam dolar AS, dikonversi kurs {rp(float(kx['v']))} "
                       f"({kx.get('src', '')}, {kx.get('tgl', '')}). " if kx else "") + "Bukan rekomendasi beli/jual."),
        "hashtag": ["#hargawajar", "#saham", "#valuasisaham", "#investasisaham", "#valuid"],
    }


def simpanan_timpang(rng):
    """Riset 12 Des 2026, revisi pemilik (lebih enteng, angka bulat, sedikit angka): distribusi simpanan bank LPS Mei 2026.
    Data berita: total Rp10.330 T, 682,06 juta rekening, tier < Rp100 jt = 98,91% rekening dan 11,06% nominal, tier > Rp5 M = 58,34%
    nominal, tumbuh 21,4% yoy (tier lain < 5%), banyak dana korporasi. Rata-rata tier kecil dihitung: Rp1.142 T / 674,6 juta = Rp1,7 juta."""
    fakta = {"rata_rata_isi_rekening_kecil": "Rp1,7 juta", "porsi_rekening_kecil": "99% rekening", "porsi_uang_rekening_kecil": "11% uang",
             "porsi_uang_rekening_di_atas_5_miliar": "58% uang", "batas_rekening_kecil": "di bawah Rp100 juta", "batas_rekening_besar": "di atas Rp5 miliar",
             "pertumbuhan_uang_besar": "21% setahun", "pertumbuhan_lainnya": "di bawah 5%", "data_per": "Mei 2026"}
    rows = [{"label": "99% rekening", "nilai": 11, "teks": "11% uang", "warna": "biru"},
            {"label": "rekening Rp5 miliar ke atas", "nilai": 58, "teks": "58% uang", "warna": "emas", "sorot": True}]
    return {
        "topik": "simpanan_timpang", "judul": "Isi rekening kebanyakan orang Indonesia", "tanpa_tokoh": True, "fakta": fakta,
        "sumber": "data distribusi simpanan LPS Mei 2026 (diberitakan Bisnis.com, Kontan, Warta Ekonomi); rata-rata dihitung per rekening",
        "nada": ("Enteng, seperti ngobrol, bikin penasaran. Jangan seperti kuliah ekonomi. Jangan menyindir orang kaya atau miskin. "
                 "Sebut bahwa rekening jumbo banyak milik perusahaan."),
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "rata-rata isi rekening", "big": "Rp1,7 juta", "sub": "untuk 99% rekening di Indonesia"}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: rata-rata isi rekening kebanyakan orang Indonesia cuma sekitar Rp1,7 juta. Kalimat 2: terus uang segede itu di bank ke mana?"},
            {"tpl": "banding", "data": {"judul": "siapa pegang uang di bank", "rows": rows}, "n": 2, "warna": "emas",
             "arah": ("Kalimat 1: 99% rekening cuma pegang 11% uang di bank. Kalimat 2: rekening Rp5 miliar ke atas pegang 58%, banyak di antaranya milik perusahaan.")},
            {"tpl": "hook", "data": {"kicker": "uang besar tumbuh", "big": "21%", "sub": "setahun, yang lain di bawah 5%"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: tapi ternyata jaraknya makin lebar, uang besar tumbuh 21% setahun. Kalimat 2: kuncinya, uang mereka kerja, bukan cuma diam."},
            {"tpl": "daftar", "data": {"judul": "biar saldo kamu ikut tumbuh", "items": [{"t": "Sisihkan di awal gajian"},
                                                                                        {"t": "Pisahkan rekening tabungan"}, {"t": "Uang nganggur dikerjakan"}]},
             "n": 3, "warna": "hijau", "arah": "Tiga kalimat pendek tanpa angka, satu per poin, praktis seperti saran teman."},
            _cta("Saldo kamu di atas atau di bawah Rp1,7 juta?", "di atas"),
        ],
        "disclaimer": "Data LPS Mei 2026; satu orang bisa punya banyak rekening. Edukasi, bukan nasihat keuangan.",
        "hashtag": ["#tabungan", "#faktaunik", "#keuanganpribadi", "#literasikeuangan", "#valuid"],
    }


def rapikan_2027(rng):
    """Remake 'rapikan keuangan sebelum 2027' (pemilik 12 Des 2026): hitung mundur, kebocoran langganan, dana darurat, 5 langkah."""
    hari = (dt.date(2027, 1, 1) - dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()).days
    lang = rng.choice([3, 4]); per = rng.choice([49000, 59000, 65000]); setahun = lang * per * 12
    keluar = rng.choice([4_000_000, 5_000_000, 6_000_000]); darurat3, darurat6 = keluar * 3, keluar * 6
    fakta = {"hari_menuju_2027": f"{hari} hari", "langganan": f"{lang} langganan", "per_langganan": rp(per) + " per bulan",
             "langganan_setahun": rp(setahun), "pengeluaran_bulanan": rp(keluar), "dana_darurat_3_bulan": rp(darurat3),
             "dana_darurat_6_bulan": rp(darurat6), "langkah": "5 langkah"}
    rows = [{"label": "3 bulan", "nilai": darurat3, "teks": rp_singkat(darurat3), "warna": "biru"},
            {"label": "6 bulan", "nilai": darurat6, "teks": rp_singkat(darurat6), "warna": "hijau", "sorot": True}]
    return {
        "topik": "rapikan_2027", "judul": "Rapikan keuangan sebelum 2027",
        "fakta": fakta,
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "menuju 2027", "big": f"{hari} hari", "sub": "keuanganmu sudah siap?"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: tinggal {hari} hari lagi ke 2027. Kalimat 2: kalau keuanganmu masih berantakan, ini saatnya dirapikan, simpan video ini."},
            {"tpl": "angka", "data": {"label": f"{lang} langganan x {rp_singkat(per)} x 12 bulan", "nilai": setahun, "teks": rp(setahun), "fmt": "rp",
                                      "sub": "bocor diam-diam setahun"}, "n": 3, "warna": "merah",
             "arah": (f"Kalimat 1: langkah pertama, cek langganan. Kalimat 2: {lang} langganan masing-masing {rp(per)} per bulan, setahun jadi {rp(setahun)}. "
                      "Kalimat 3: tapi ternyata, banyak yang lupa langganannya masih jalan.")},
            {"tpl": "banding", "data": {"judul": f"dana darurat, pengeluaran {rp_singkat(keluar)}/bulan", "rows": rows}, "n": 3, "warna": "hijau",
             "arah": (f"Kalimat 1: langkah kedua, dana darurat. Kalimat 2: kalau pengeluaranmu {rp(keluar)} sebulan, minimal {rp(darurat3)} untuk 3 bulan. "
                      f"Kalimat 3: idealnya {rp(darurat6)} untuk 6 bulan.")},
            {"tpl": "daftar", "data": {"judul": "sisanya sebelum 2027", "items": [{"t": "Catat total aset dan utang"}, {"t": "Bayar utang bunga tertinggi dulu"},
                                                                                   {"t": "Tulis 1 target keuangan 2027"}]},
             "n": 3, "warna": "biru", "arah": "Nah, tiga langkah sisanya: tiga kalimat pendek tanpa angka baru, satu per poin, mulai 'Tiga,', 'Empat,', 'Lima,'."},
            _cta("Langkah nomor berapa yang paling berat buat kamu?", "nomor 2"),
        ],
        "disclaimer": "Ilustrasi angka contoh. Informasi umum, bukan nasihat keuangan.",
        "hashtag": ["#keuanganpribadi", "#resolusi2027", "#danadarurat", "#literasikeuangan", "#valuid"],
    }


def bedah_kilat(rng, db=None, kode=(), hindari=()):
    """Bedah kilat 3 emiten dari antrean request (pemilik 11 Des 2026): tiap emiten harga sekarang, dua cara, harga wajar.
    Dipakai saat antrean valid > permintaan.KILAT, di slot pengisi rotasi. Gaya grafik profesional tanpa tokoh."""
    db = db or emiten_db(); valid = set(calon_wajar(db))
    ks = [k for k in kode if k in valid][:3]
    if len(ks) < 2:
        raise RuntimeError("bedah kilat butuh minimal 2 emiten valid")
    fakta = {"emiten": ", ".join(ks), "coe": "15%", "g": "3%"}; adegan = []
    hook = {"tpl": "hook", "data": {"kicker": "bedah kilat harga wajar", "big": " · ".join(ks)}, "n": 2, "warna": "biru",
            "arah": f"Kalimat 1: kamu minta, kita hitung: {', '.join(ks)} sekaligus. Kalimat 2: masing-masing pakai dua cara yang sama, cepat."}
    adegan.append(hook)
    for k in ks:
        d = db[k]
        p, f, froe = (float(d[x]) for x in ("p", "f", "froe"))
        bank = d.get("fam") == "A"; kedua = float(d["fcfe"] if bank else d["fper"])
        gap = (1 - p / f) * 100; posisi = "di bawah" if gap > 0 else "di atas"; asof = str(d.get("asof") or "").split(" ")[0]
        fakta.update({f"{k}_harga": rp(p), f"{k}_cara1": rp(froe), f"{k}_cara2": rp(kedua), f"{k}_wajar": rp(f),
                      f"{k}_selisih": f"{num(abs(gap), 0)}% {posisi} harga wajar", f"{k}_data_per": asof})
        adegan.append({"tpl": "hw_garis", "data": {"judul": f"{k}, data {asof}", "sub": "cara 1: modal x laba · cara 2: " + ("arus kas" if bank else "laba x pengali"),
                                                    "harga": p, "cara1": froe, "cara2": kedua, "wajar": f, "lab1": "cara 1", "lab2": "cara 2"},
                       "n": 2, "warna": "hijau" if gap > 0 else "emas", "pas": True,
                       "arah": (f"Kalimat 1: {k} sekarang {rp(p)}; cara 1 sekitar {rp(froe)}, cara 2 sekitar {rp(kedua)}. "
                                f"Kalimat 2: rata-ratanya {rp(f)}, harga sekarang {num(abs(gap), 0)}% {posisi} harga wajar. "
                                "Jangan pakai kata beli, jual, murah, mahal, atau rekomendasi.")})
    adegan.append(_cta("Emiten apa yang mau dihitung berikutnya?", "TLKM" if "TLKM" not in ks else "BBRI"))
    return {"topik": "bedah_kilat", "kode_list": ks, "judul": "Bedah kilat " + ", ".join(ks), "fakta": fakta, "adegan": adegan, "tanpa_tokoh": True,
            "disclaimer": "Hitungan model sederhana. Bukan rekomendasi beli/jual.",
            "hashtag": ["#hargawajar", "#saham", "#valuasisaham", "#investasisaham", "#valuid"]}


def kartu_kredit(rng):
    """Bayar minimum kartu kredit: simulasi bulanan sampai lunas (ilustrasi bunga 1,75%/bulan, minimum 10% atau Rp50 ribu)."""
    T = rng.choice([3e6, 5e6, 8e6, 10e6]); r = 0.0175
    sisa, bln, bunga = T, 0, 0.0
    while sisa > 0 and bln < 600:
        b = sisa * r; bunga += b; sisa += b
        bayar = min(sisa, max(0.10 * sisa, 50e3)); sisa -= bayar; bln += 1
    return {
        "topik": "kartu_kredit", "judul": "Bayar minimum kartu kredit",
        "fakta": {"tagihan": rp(T), "tagihan_singkat": rp_singkat(T), "bunga": "1,75% per bulan (ilustrasi)", "minimum": "10% atau Rp50 ribu",
                  "lama_lunas": durasi(bln), "total_bunga": rp_singkat(bunga), "total_bayar": rp_singkat(T + bunga)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "tagihan kartu kredit", "big": rp(T), "sub": "bayar minimum aja?"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: tagihan kartu kredit {rp_singkat(T)}, bayar minimum terasa ringan. Kalimat 2: tapi lunasnya kapan?"},
            {"tpl": "angka", "data": {"label": "lunas dalam", "nilai": bln / 12, "teks": durasi(bln), "fmt": "num", "dec": 1,
                                      "sub": "kalau tiap bulan bayar minimum"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: kalau bayar minimum terus, baru lunas sekitar {durasi(bln)}. Kalimat 2: bunganya saja {rp_singkat(bunga)}."},
            {"tpl": "banding", "data": {"judul": "yang kamu bayar", "rows": [
                {"label": "Tagihan", "nilai": T, "teks": rp_label(T), "warna": "biru"},
                {"label": "Bunga", "nilai": bunga, "teks": rp_label(bunga), "warna": "emas", "sorot": True}]}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: bandingkan tagihan awal dengan bunganya. Kalimat 2: tips: bayar penuh, atau minimal jauh di atas minimum."},
            _cta("Kamu biasa bayar penuh atau minimum?", "bayar penuh"),
        ],
        "disclaimer": "Ilustrasi bunga 1,75%/bln, minimum 10%. Cek ketentuan penerbit.",
        "hashtag": ["#kartukredit", "#utang"] + HASHTAG_DASAR,
    }


def langganan(rng):
    items = [("Streaming film", 55e3), ("Musik", 55e3), ("Penyimpanan cloud", 30e3), ("Game", 50e3), ("Aplikasi edit", 45e3)]
    k = rng.randint(3, 5); pil = items[:k]; bulan = sum(v for _, v in pil); tahun = bulan * 12; fv = _fv(bulan, 5, 0.06)
    return {
        "topik": "langganan", "judul": "Langganan kecil-kecil",
        "fakta": {"langganan": ", ".join(f"{n} {rp_singkat(v)}" for n, v in pil), "per_bulan": rp(bulan), "per_tahun": rp(tahun),
                  "lima_tahun_investasi": rp_singkat(fv)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "langganan per bulan", "big": rp(bulan), "sub": "kecil? coba total setahun"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: langganan kecil-kecil, totalnya {rp_singkat(bulan)} sebulan. Kalimat 2: kelihatan sepele, coba hitung setahun."},
            {"tpl": "daftar", "data": {"judul": "yang sering lupa dicek", "items": [{"t": f"{n}", "s": rp_label(v) + "/bulan"} for n, v in pil]},
             "n": min(3, k), "warna": "emas", "arah": f"{min(3, k)} kalimat pendek menyebut beberapa langganan di daftar dan nominalnya."},
            {"tpl": "angka", "data": {"label": "setahun", "nilai": tahun, "teks": rp(tahun), "fmt": "rp", "sub": f"5 tahun diinvestasikan 6%: {rp_singkat(fv)}"},
             "n": 2, "warna": "hijau", "arah": f"Kalimat 1: setahun jadi {rp(tahun)}. Kalimat 2: kalau dialihkan ke investasi 6% selama 5 tahun, sekitar {rp_singkat(fv)}."},
            _cta("Langganan apa yang mau kamu stop?", "streaming"),
        ],
        "disclaimer": "Ilustrasi nominal dan return 6%/th. Bukan nasihat keuangan.",
        "hashtag": ["#hemat", "#langganan"] + HASHTAG_DASAR,
    }


def tren(rng, data=None):
    """Reel ikut tren (pipeline/tren.py): kenapa ramai, dampak ke dompet, 3 langkah, ajakan komentar. Tanpa angka baru."""
    t = data
    return {
        "topik": "tren", "judul": t["kata_kunci"], "fakta": {"judul_berita": t["judul_asli"], "kaitan": t["sudut"], "tips": "; ".join(t["poin"])},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "lagi rame", "big": t["kata_kunci"]}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: lagi rame soal {t['kata_kunci']}. Kalimat 2: janji jawaban: apa artinya buat dompet kamu."},
            {"tpl": "hook", "data": {"kicker": "kenapa rame", "big": "Apa yang terjadi?"}, "n": 2, "warna": "emas",
             "arah": f"Dua kalimat menjelaskan beritanya dengan bahasa sehari-hari, berdasarkan judul berita di fakta. Tanpa angka."},
            {"tpl": "hook", "data": {"kicker": "efeknya ke kamu", "big": "Dompet ikut kena?"}, "n": 2, "warna": "merah",
             "arah": f"Dua kalimat: {t['sudut']} Beri contoh situasi sehari-hari. Tanpa angka.", "pas": True},
            {"tpl": "daftar", "data": {"judul": "yang perlu kamu cek", "items": [{"t": x} for x in t["poin"][:3]]}, "n": 3, "warna": "hijau",
             "arah": "Tiga kalimat, satu per poin daftar, mulai 'Satu,', 'Dua,', 'Tiga,', masing-masing dengan alasan singkat. Tanpa angka."},
            _cta(t["tanya"][:60], "setuju"),
        ],
        "disclaimer": "Informasi umum dari tren hari ini. Bukan nasihat keuangan.",
        "hashtag": ["#lagirame", "#keuanganpribadi", "#literasikeuangan", "#valuid"],
    }


# ------------------------------------------------------------------ pola referensi viral (10 Des 2026)
def harga_waktu(rng):
    """Harga barang dalam menit/jam kerja (sudut sendiri, 10 Des 2026): gaji -> nilai 1 jam kerja -> jajan dan barang dalam waktu kerja."""
    gaji = rng.choice([4.5e6, 5e6, 6e6, 7e6]); jam = gaji / (22 * 8); menit = jam / 60
    kecil = rng.sample([("kopi kekinian", 25e3), ("ongkir dan jajan online", 40e3), ("tiket nonton plus camilan", 75e3), ("makan siang di mal", 60e3)], 2)
    besar = rng.choice([("HP baru", 6e6), ("liburan singkat", 4e6), ("sepatu lari", 1.5e6)])
    mk = [(n, h, h / menit) for n, h in kecil]; jb = besar[1] / jam; hb = jb / 8
    return {
        "topik": "harga_waktu", "judul": "Harga dalam jam kerja",
        "fakta": {"gaji": rp_singkat(gaji), "jam_kerja": "22 hari x 8 jam", "per_jam": rp(jam), "per_jam_singkat": rp_singkat(jam),
                  "per_menit": rp(menit), **{f"menit_{i}": f"{n} {rp_singkat(h)} = {num(m)} menit kerja" for i, (n, h, m) in enumerate(mk)},
                  "barang_besar": f"{besar[0]} {rp_singkat(besar[1])} = {num(jb)} jam kerja = {num(hb, 1)} hari kerja"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"{mk[0][0]} {rp_singkat(mk[0][1])}", "big": f"{num(mk[0][2])} menit", "sub": "kerja kamu"}, "n": 2,
             "warna": "emas", "arah": (f"Kalimat 1: {mk[0][0]} {rp_singkat(mk[0][1])} itu sebenarnya dibayar pakai {num(mk[0][2])} menit kerja kamu. "
                                        "Kalimat 2: pernah hitung harga barang pakai waktu, bukan rupiah?")},
            {"tpl": "angka", "data": {"label": f"gaji {rp_singkat(gaji)} kalau dihitung per jam kerja", "nilai": jam, "teks": rp(jam), "fmt": "rp",
                                      "sub": "22 hari x 8 jam"}, "n": 2, "warna": "biru",
             "arah": f"Kalimat 1: gaji {rp_singkat(gaji)} sebulan, dibagi 22 hari kali 8 jam, satu jam kerja kamu bernilai sekitar {rp(jam)}. Kalimat 2: itu kurs waktumu."},
            {"tpl": "daftar", "data": {"judul": "dalam waktu kerja", "items": [{"t": n, "s": f"{num(m)} menit"} for n, h, m in mk] +
                                       [{"t": besar[0], "s": f"{num(hb, 1)} hari kerja"}]},
             "n": 3, "warna": "emas", "arah": f"Tiga kalimat pendek, satu per baris daftar: nama barang, harga, dan berapa waktu kerja yang dibutuhkan."},
            {"tpl": "angka", "data": {"label": f"{besar[0]} {rp_singkat(besar[1])}", "nilai": hb, "teks": f"{num(hb, 1)} hari", "fmt": "num", "dec": 1,
                                      "sub": "kerja penuh"}, "n": 2, "warna": "merah",
             "arah": (f"Kalimat 1: {besar[0]} {rp_singkat(besar[1])} setara {num(hb, 1)} hari kerja penuh. "
                      "Kalimat 2: jam kerja ada batasnya, makanya orang menabung dan berinvestasi supaya uangnya ikut bekerja. Tanpa angka baru.")},
            _cta("Barang apa yang paling mahal kalau dihitung jam kerja?", "HP"),
        ],
        "disclaimer": "Ilustrasi 22 hari x 8 jam, belum potong pajak. Bukan nasihat keuangan.",
        "hashtag": ["#hargawaktu", "#gaji", "#hemat"] + HASHTAG_DASAR,
    }


def gaji_habis(rng):
    """Gaji numpang lewat (pola @papaghufron, generasi sandwich): saldo turun pos demi pos, sisa kecil, lalu urutan yang lebih aman."""
    gaji = rng.choice([5e6, 5.5e6, 6e6])
    pos = [("cicilan", rng.choice([1e6, 1.2e6])), ("kirim orang tua", 1e6), ("kos dan listrik", 1.2e6),
           ("uang sekolah adik", 5e5), ("makan dan transport", 0)]
    sisa_awal = gaji - sum(v for _, v in pos[:4]); makan = sisa_awal - rng.choice([1e5, 2e5, 3e5]); pos[4] = ("makan dan transport", makan)
    sisa = gaji - sum(v for _, v in pos); tabung = gaji * 0.1
    return {
        "topik": "gaji_habis", "judul": "Kamu urutan terakhir",
        "fakta": {"gaji": rp(gaji), "gaji_singkat": rp_singkat(gaji), "pos": "; ".join(f"{n} {rp_singkat(v)}" for n, v in pos), "sisa": rp(sisa),
                  "sisa_singkat": rp_singkat(sisa), "tabung_10_persen": rp_singkat(tabung), "porsi_tabung": "10%"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "gaji", "big": rp(gaji), "kicker2": "bagian untukmu", "big2": rp(sisa), "strike": True},
             "n": 2, "warna": "merah",
             "arah": (f"Kalimat 1: gaji {rp_singkat(gaji)} dibagi ke lima pihak, dan kamu sendiri dapat urutan terakhir: {rp_singkat(sisa)}. "
                      "Kalimat 2: tanya penonton kenapa diri sendiri selalu dibayar paling akhir.")},
            {"tpl": "daftar", "data": {"judul": "antrean gajimu", "items": [{"t": n, "s": rp_label(v)} for n, v in pos]}, "n": 3, "warna": "merah",
             "arah": "Tiga kalimat pendek menyebut pos terbesar di daftar beserta nominalnya."},
            {"tpl": "banding", "data": {"judul": "urutan yang lebih aman", "rows": [
                {"label": "Sisa di akhir", "nilai": sisa, "teks": rp_label(sisa), "warna": "abu"},
                {"label": "Tabung 10% di awal", "nilai": tabung, "teks": rp_label(tabung), "warna": "hijau", "sorot": True}]}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: balik urutannya, sisihkan 10% atau {rp_singkat(tabung)} begitu gaji masuk. Kalimat 2: baru sisanya dibagi, walau pos lain dipangkas sedikit."},
            _cta("Gaji kamu paling banyak lari ke mana?", "cicilan"),
        ],
        "disclaimer": "Ilustrasi nominal. Bukan nasihat keuangan.",
        "hashtag": ["#bayardirisendiri", "#gajian", "#generasisandwich"] + HASHTAG_DASAR,
    }


def untung_jualan(rng):
    """Bongkar untung usaha kecil (pola @usaharealistis): omzet, modal, biaya tetap, laba bersih. Semua angka ilustrasi."""
    nama, harga, modal, laku, sewa = rng.choice([("kopi susu", 15e3, 7e3, 60, 2e6), ("roti bakar", 12e3, 6e3, 50, 1e6),
                                                ("cireng isi", 10e3, 4.5e3, 70, 1e6), ("bakso", 18e3, 9e3, 45, 1.5e6), ("seblak", 15e3, 7e3, 55, 1.2e6)])
    hari = 26; omzet = harga * laku * hari; hpp = modal * laku * hari; kotor = omzet - hpp; lain = rng.choice([3e5, 5e5])
    bersih = kotor - sewa - lain; marg = bersih / omzet * 100
    return {
        "topik": "untung_jualan", "judul": f"Omzet {nama} vs isi kantong",
        "fakta": {"jualan": nama, "harga_jual": rp(harga), "harga_singkat": rp_singkat(harga), "modal_per_gelas": rp(modal), "modal_singkat": rp_singkat(modal), "laku_per_hari": f"{laku} porsi", "hari": f"{hari} hari",
                  "omzet": rp(omzet), "omzet_singkat": rp_singkat(omzet), "modal_bahan": rp_singkat(hpp), "sewa": rp_singkat(sewa),
                  "listrik_lain": rp_singkat(lain), "laba_bersih": rp(bersih), "laba_singkat": rp_singkat(bersih), "margin": pct(marg, 0)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"omzet {nama} sebulan", "big": rp_singkat(omzet), "sub": "yang masuk kantong berapa?"}, "n": 2, "warna": "emas",
             "arah": (f"Kalimat 1: warung {nama} {rp_singkat(harga)} seporsi, laku {laku} porsi sehari, omzetnya {rp_singkat(omzet)} sebulan. "
                      "Kalimat 2: kedengarannya besar, tapi omzet itu bukan isi kantong.")},
            {"tpl": "angka", "data": {"label": f"omzet {hari} hari", "nilai": omzet, "teks": rp(omzet), "fmt": "rp", "sub": f"{rp_singkat(harga)} x {laku} x {hari} hari"},
             "n": 2, "warna": "emas", "arah": f"Kalimat 1: omzet sebulan {rp_singkat(omzet)}. Kalimat 2: kedengarannya besar, tapi itu belum untung."},
            {"tpl": "daftar", "data": {"judul": "dikurangi", "items": [{"t": "bahan", "s": rp_label(hpp)}, {"t": "sewa tempat", "s": rp_label(sewa)},
                                                                       {"t": "listrik dan lain-lain", "s": rp_label(lain)}]},
             "n": 3, "warna": "merah", "arah": "Tiga kalimat pendek, satu per biaya di daftar beserta nominalnya."},
            {"tpl": "angka", "data": {"label": "laba bersih", "nilai": bersih, "teks": rp(bersih), "fmt": "rp", "sub": f"sekitar {pct(marg, 0)} dari omzet"},
             "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: bersihnya sekitar {rp_singkat(bersih)} sebulan, kira-kira {pct(marg, 0)} dari omzet. Kalimat 2: makanya yang dihitung itu laba, bukan omzet."},
            _cta("Mau dibongkar jualan apa lagi?", "seblak"),
        ],
        "disclaimer": "Ilustrasi, belum termasuk gaji sendiri. Bukan nasihat bisnis.",
        "hashtag": ["#usahakecil", "#umkm", "#jualan"] + HASHTAG_DASAR,
    }


TOPIK = {"harga_waktu": harga_waktu, "gaji_habis": gaji_habis, "untung_jualan": untung_jualan, "cicilan_flat": cicilan_flat, "target_tabungan": target_tabungan, "jajan_harian": jajan_harian, "inflasi": inflasi,
         "dana_darurat": dana_darurat, "mulai_umur": mulai_umur, "anggaran_503020": anggaran_503020, "kpr_tenor": kpr_tenor,
         "checklist": checklist, "mitos_fakta": mitos_fakta, "kartu_kredit": kartu_kredit, "langganan": langganan, "harga_wajar": harga_wajar, "tren": tren}


# ------------------------------------------------------------------ topik berita (hanya lewat jadwal paksa, tidak ikut rotasi acak)
def rupiah_2027(rng):
    """Proyeksi kurs rupiah 2027 dari analis sekuritas (diberitakan 10 Des 2026; Kontan, Bloomberg Technoz, Katadata).
    Angka proyeksi dari berita; ilustrasi US$100 dihitung dari proyeksi itu. Permintaan pemilik 11 Des 2026."""
    q1, q2, akhir = 18800.0, 19300.0, 19500.0; usd = 100
    rows = [{"label": "Akhir kuartal I", "nilai": q1, "teks": rp(q1), "warna": "biru"},
            {"label": "Akhir kuartal II", "nilai": q2, "teks": rp(q2), "warna": "emas"},
            {"label": "Akhir 2027", "nilai": akhir, "teks": rp(akhir), "warna": "emas", "sorot": True}]
    return {
        "topik": "rupiah_2027", "judul": "Rupiah diproyeksi Rp19.500 per dolar",
        "fakta": {"kurs_akhir_2027": rp(akhir), "kurs_akhir_kuartal_1": rp(q1), "kurs_akhir_kuartal_2": rp(q2), "tahun": "2027",
                  "contoh": f"US${usd}", "contoh_rupiah_akhir": rp(usd * akhir), "contoh_rupiah_kuartal_1": rp(usd * q1),
                  "selisih_contoh": rp(usd * (akhir - q1)), "sumber": "proyeksi analis sekuritas, bukan kepastian"},
        "sumber": "proyeksi Mirae Asset Sekuritas Indonesia, diberitakan media 10 Desember 2026",
        # selingan komedi ringan (permintaan pemilik 11 Des): lelucon sendiri, bukan meniru akun/tokoh lain; tidak mengejek pihak mana pun
        "nada": ("Informatif tapi santai, diselingi 2 sampai 3 humor receh khas obrolan anak muda Indonesia (personifikasi dompet atau dolar, "
                 "plesetan ringan). Humor tidak boleh mengejek orang, lembaga, atau pejabat, tidak menyebut tokoh nyata, dan tidak menambah angka. "
                 "Fakta dan angka tetap disampaikan jelas."),
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "proyeksi kurs akhir 2027", "big": rp(akhir), "sub": "per dolar AS"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: analis sekuritas memproyeksikan rupiah bisa ke {rp(akhir)} per dolar AS di akhir 2027. "
                     "Kalimat 2: humor, personifikasi dompet yang panik, misalnya 'Dompet: tunggu, aku belum siap.' "
                     "Sebut ini proyeksi, bukan kepastian. Jangan sebut nama perusahaan."},
            {"tpl": "banding", "data": {"judul": "jalur proyeksi rupiah 2027", "rows": rows}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: proyeksinya, akhir kuartal I sekitar {rp(q1)}, lalu akhir kuartal II sekitar {rp(q2)}. "
                     f"Kalimat 2: akhir 2027 sekitar {rp(akhir)} per dolar, ditutup humor seperti 'grafiknya naik terus, sayangnya bukan saldo kita'."},
            {"tpl": "angka", "data": {"label": f"US${usd} jadi", "nilai": usd * akhir, "teks": rp(usd * akhir), "fmt": "rp",
                                      "sub": f"kalau kurs {rp(akhir)}"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: contoh, barang atau langganan seharga US${usd} jadi sekitar {rp(usd * akhir)}. "
                     f"Kalimat 2: dibanding kurs {rp(q1)}, selisihnya sekitar {rp(usd * (akhir - q1))} untuk barang yang sama. "
                     "Contoh barang: gadget impor, langganan berbayar dolar, tiket atau kuliah luar negeri. "
                     "Boleh humor ringan seperti 'barangnya sama, yang beda cuma rasa sakitnya'."},
            {"tpl": "daftar", "data": {"judul": "yang bisa disiapkan", "items": [
                {"t": "Cek pengeluaran yang pakai dolar"}, {"t": "Rencanakan pembelian barang impor"}, {"t": "Proyeksi bisa meleset, jangan panik"}]},
             "n": 3, "warna": "hijau", "arah": ("Tiga kalimat pendek, satu per poin daftar, tanpa angka, tanpa menyebut produk atau instrumen tertentu. "
                                                "Poin ketiga boleh humor: 'panik nggak bikin kurs turun, cuma bikin capek'.")},
            _cta("Pengeluaran dolarmu apa? Jujur ya.", "langganan"),
        ],
        "disclaimer": "Proyeksi analis, bisa berubah. Bukan rekomendasi.",
        "hashtag": ["#rupiah", "#kursdolar", "#dolar"] + HASHTAG_DASAR,
    }


def wapres_lhkpn(rng):
    """Wapres baru Andi Amran Sulaiman (dilantik MPR 11 Des 2026; detik, CNN Indonesia, Jawa Pos) dan LHKPN periodik 2025
    (Okezone, Fortune IDN, Pojoksatu). Sudut edukasi: cara membaca laporan kekayaan (aset - utang = kekayaan bersih).
    Tanpa tokoh fiktif (orang nyata tidak digambar), netral, tanpa penilaian. Permintaan pemilik 11 Des 2026."""
    T = 1e12; M = 1e9
    aset, utang, bersih = 2035.282908505 * M, 313.86925 * M, 1721.413658505 * M
    sb, kas, tb = 1113.894 * M, 595.749878155 * M, 304.12093775 * M
    rows = [{"label": "Surat berharga", "nilai": sb / M, "teks": "Rp1,11 triliun", "warna": "emas", "sorot": True},
            {"label": "Kas dan setara kas", "nilai": kas / M, "teks": "Rp595,75 miliar", "warna": "biru"},
            {"label": "Tanah dan bangunan", "nilai": tb / M, "teks": "Rp304,12 miliar", "warna": "hijau"}]
    rumus = [{"label": "Total aset", "nilai": aset / M, "teks": "Rp2,04 triliun", "warna": "biru"},
             {"label": "Dikurangi utang", "nilai": utang / M, "teks": "Rp313,87 miliar", "warna": "merah"},
             {"label": "Kekayaan bersih", "nilai": bersih / M, "teks": "Rp1,72 triliun", "warna": "emas", "sorot": True}]
    porsi = round(sb / aset * 100)
    return {
        "topik": "wapres_lhkpn", "judul": "Membaca harta Wapres baru", "tanpa_tokoh": True,
        "fakta": {"nama": "Andi Amran Sulaiman", "jabatan": "Wakil Presiden, dilantik 11 Desember 2026", "laporan": "LHKPN periodik 2025",
                  "kekayaan_bersih": "Rp1,72 triliun", "total_aset": "Rp2,04 triliun", "utang": "Rp313,87 miliar",
                  "surat_berharga": "Rp1,11 triliun", "kas_setara_kas": "Rp595,75 miliar", "tanah_bangunan": "Rp304,12 miliar",
                  "porsi_surat_berharga": f"{porsi}% dari total aset"},
        "nada": ("Netral dan informatif seperti jurnalis data. Jangan menilai, memuji, menyindir, atau berspekulasi soal pejabat; "
                 "jangan bahas politik. Fokus mengajari cara membaca laporan kekayaan. Tanpa humor tentang orangnya."),
        "sumber": "LHKPN periodik 2025 via pemberitaan media; pelantikan Wapres 11 Desember 2026",
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "wapres baru, LHKPN 2025", "big": "Rp1,72 T", "sub": "kekayaan bersih yang dilaporkan"}, "n": 2, "warna": "emas",
             "arah": "Kalimat 1: Andi Amran Sulaiman resmi dilantik jadi Wakil Presiden, dengan kekayaan bersih Rp1,72 triliun di LHKPN periodik 2025. "
                     "Kalimat 2: kita bedah cara membaca laporan kekayaan seperti ini."},
            {"tpl": "banding", "data": {"judul": "isi asetnya, LHKPN 2025", "rows": rows}, "n": 3, "warna": "emas",
             "arah": f"Tiga kalimat: surat berharga Rp1,11 triliun, sekitar {porsi}% dari total aset; kas dan setara kas Rp595,75 miliar; "
                     "tanah dan bangunan Rp304,12 miliar. Jelaskan singkat: surat berharga itu seperti saham, obligasi, atau reksa dana."},
            {"tpl": "banding", "data": {"judul": "aset dikurangi utang", "rows": rumus}, "n": 2, "warna": "biru",
             "arah": "Kalimat 1: total aset Rp2,04 triliun, dikurangi utang Rp313,87 miliar. Kalimat 2: hasilnya kekayaan bersih Rp1,72 triliun. "
                     "Tekankan rumusnya: aset dikurangi utang."},
            {"tpl": "daftar", "data": {"judul": "pelajaran buat kita", "items": [
                {"t": "Kekayaan bersih = aset - utang"}, {"t": "Catat aset: tabungan, investasi, properti"}, {"t": "Catat semua utang, termasuk cicilan"}]},
             "n": 3, "warna": "hijau", "arah": "Tiga kalimat pendek, satu per poin, tanpa angka: ajak penonton menghitung kekayaan bersihnya sendiri dengan rumus yang sama."},
            _cta("Sudah pernah hitung kekayaan bersihmu?", "hitung"),
        ],
        "disclaimer": "Data LHKPN periodik 2025 yang dilaporkan, bukan nilai terkini. Edukasi, bukan penilaian.",
        "hashtag": ["#lhkpn", "#wakilpresiden", "#kekayaanbersih"] + HASHTAG_DASAR,
    }


BERITA = {"simpanan_timpang": simpanan_timpang, "rapikan_2027": rapikan_2027, "rupiah_2027": rupiah_2027, "wapres_lhkpn": wapres_lhkpn, "bedah_kilat": bedah_kilat}

# pembuat kategori rotasi mingguan (pipeline/rotasi.py) di luar bank cerita: {nama topik: kategori}
import instrumen  # noqa: E402
BERITA.update(instrumen.PEMBUAT)
import berita  # noqa: E402
BERITA.update(berita.PEMBUAT)
KATEGORI_BARU = {**{n: "instrumen" for n in instrumen.PEMBUAT}, **berita.KAT}
# topik "daging" (pemilik 17 Des 2026: konten terlalu normatif; ganti dengan mekanisme keuangan advance dijelaskan simpel)
import daging  # noqa: E402
TOPIK.update(daging.PEMBUAT)
# selingan kasta (pemilik 17 Des 2026 17:01): simulasi gabung-naik-tingkat, 1-2 kali per minggu lewat kuota rotasi `selingan`
import selingan  # noqa: E402
TOPIK.update(selingan.PEMBUAT)
KATEGORI_BARU.update(selingan.KAT)
# aturan main bursa (20 Des 2026, kategori baru dari riset): mekanisme BEI yang berubah 2025-2026
import aturan_main  # noqa: E402
TOPIK.update(aturan_main.PEMBUAT)
KATEGORI_BARU.update(aturan_main.KAT)
# topik pemula yang tidak lagi diputar otomatis (masih bisa dipaksa lewat antrean/jadwal)
PEMULA = {"dana_darurat", "checklist", "anggaran_503020", "target_tabungan", "jajan_harian", "gaji_habis", "langganan", "mitos_fakta",
          "mulai_umur", "inflasi", "harga_waktu", "untung_jualan", "gaji_pertama",
          # 23 Des 2026 (pemilik): basic menabung, investasi, cicilan, pinjol = cuma pengingat, bukan pelajaran baru
          "cicilan_flat", "kpr_tenor", "kartu_kredit", "andai_nabung", "pinjol_setahun", "deposito_riil", "biaya_kecil"}


TOKOH = [  # persona cerita (fiktif); kerja dipilih sesuai topik
    {"nama": "Raka", "baju": "#1F8A70", "kulit": 0, "rambut": 0}, {"nama": "Dinda", "baju": "#C2410C", "kulit": 1, "jilbab": "#3F6E8C"},
    {"nama": "Bima", "baju": "#2563EB", "kulit": 2, "rambut": 1, "kacamata": True}, {"nama": "Sari", "baju": "#7C3AED", "kulit": 1, "jilbab": "#475569"},
    {"nama": "Andi", "baju": "#0F766E", "kulit": 3, "rambut": 2}, {"nama": "Nadia", "baju": "#BE185D", "kulit": 0, "jilbab": "#1F2937"},
    {"nama": "Fajar", "baju": "#4D7C0F", "kulit": 2, "rambut": 0}, {"nama": "Putri", "baju": "#0369A1", "kulit": 1, "jilbab": "#7C2D3E"},
]
KERJA = {"cicilan_flat": ["karyawan", "kasir", "ojol"], "target_tabungan": ["karyawan", "guru"], "jajan_harian": ["karyawan", "mahasiswa"],
         "inflasi": ["karyawan", "freelancer"], "dana_darurat": ["freelancer", "karyawan"], "mulai_umur": ["karyawan", "fresh graduate"],
         "anggaran_503020": ["fresh graduate", "karyawan"], "kpr_tenor": ["karyawan", "PNS"], "harga_wajar": ["investor pemula", "karyawan"],
         "mitos_fakta": ["karyawan", "mahasiswa"], "harga_waktu": ["karyawan", "ojol", "freelancer"],
         "gaji_habis": ["karyawan", "anak pertama"], "untung_jualan": ["pedagang", "mahasiswa"],
         "inst_obligasi": ["karyawan", "PNS"], "inst_emas": ["karyawan", "ibu rumah tangga"], "inst_crypto": ["mahasiswa", "karyawan"],
         "inst_rdpu": ["fresh graduate", "karyawan"], "inst_komoditas": ["karyawan", "investor pemula"]}
LATAR = {"harga_waktu": "kedai", "gaji_habis": "kamar", "untung_jualan": "kedai", "harga_wajar": "kantor", "kpr_tenor": "kantor", "jajan_harian": "kedai", "cicilan_flat": "kamar"}
PROP = {"harga_waktu": {"jenis": "kalender", "teks": "JAM KERJA"}, "gaji_habis": {"jenis": "hp", "teks": "Gaji masuk"},
        "untung_jualan": {"jenis": "kalender", "teks": "OMZET"}, "cicilan_flat": {"jenis": "hp", "teks": "Tagihan cicilan jatuh tempo"}, "jajan_harian": {"jenis": "hp", "teks": "Pesanan kopi diterima"},
        "anggaran_503020": {"jenis": "amplop", "teks": "GAJI"}, "dana_darurat": {"jenis": "hp", "teks": "Saldo tinggal sedikit"},
        "target_tabungan": {"jenis": "kalender", "teks": "TARGET"}, "mulai_umur": {"jenis": "kalender", "teks": "UMUR"},
        "kpr_tenor": {"jenis": "amplop", "teks": "KPR"}, "inflasi": {"jenis": "amplop", "teks": "TABUNGAN"},
        "inst_obligasi": {"jenis": "kalender", "teks": "KUPON"}, "inst_emas": {"jenis": "amplop", "teks": "EMAS"},
        "inst_crypto": {"jenis": "hp", "teks": "Harga bitcoin bergerak"}, "inst_rdpu": {"jenis": "hp", "teks": "Saldo reksa dana"},
        "inst_komoditas": {"jenis": "kalender", "teks": "HARGA"}}


# ------------------------------------------------------------------ gaya sinematik "gimana kalau" (uji pemilik 12 Des 2026)
# Gambar realistis per adegan (pipeline/gambar.py), gerak kamera pelan, label pada benda, penanda angka premis tetap di kiri atas.
# Premis sendiri (bukan tiruan akun lain), angka murni dari rumus. Belum masuk rotasi: hanya lewat produksi --topik (uji).
SINEMA_GAYA = ("Cinematic photograph, vertical 9:16, Indonesian setting, warm golden film color grade, soft natural light, shallow depth of field, "
               "35mm film grain, realistic, no text, no letters, no logos, no watermark. ")


def andai_nabung(rng):
    harian = rng.choice([10e3, 10e3, 20e3]); r = 0.05
    th = lambda n: harian * 365 * n
    bln = harian * 365 / 12; rb = r / 12; n = 360
    fv = bln * ((1 + rb) ** n - 1) / rb
    u7, u17, u30 = th(7), th(17), th(30)
    lbl = rp_singkat(harian)
    adegan = [
        {"tpl": "sinema", "data": {"label": [{"t": "hari ke-1", "x": 0.30, "y": 0.42}, {"t": f"+{lbl}", "x": 0.68, "y": 0.55}]}, "n": 3, "warna": "emas",
         "arah": (f"Kalimat 1 (maks 6 kata): gimana jadinya kalau sejak lahir kamu disisihkan {lbl} sehari? Kalimat 2: bukan diinvestasikan, cuma ditabung, "
                  "tiap hari tanpa bolos. Kalimat 3: janji jawaban di akhir, angkanya bikin kaget.")},
        {"tpl": "sinema", "data": {"label": [{"t": "celengan umur 7", "x": 0.5, "y": 0.5}, {"t": rp_singkat(u7), "x": 0.5, "y": 0.6}]}, "n": 2, "warna": "emas",
         "arah": f"Kalimat 1: umur 7 tahun, celengannya sudah {rp_singkat(u7)}. Kalimat 2: cukup untuk uang pangkal sekolah."},
        {"tpl": "sinema", "data": {"label": [{"t": "umur 17", "x": 0.32, "y": 0.4}, {"t": rp_singkat(u17), "x": 0.62, "y": 0.52}]}, "n": 2, "warna": "emas",
         "arah": f"Kalimat 1: umur 17, saat teman-temannya baru dapat motor, tabungannya {rp_singkat(u17)}. Kalimat 2: dan dia belum pernah kerja sehari pun."},
        {"tpl": "angka", "data": {"label": "umur 30, cuma ditabung", "nilai": u30, "teks": rp(u30), "fmt": "rp", "sub": f"{lbl} x 365 hari x 30 tahun"}, "n": 2, "warna": "emas",
         "arah": f"Kalimat 1: umur 30, totalnya {rp_singkat(u30)}. Kalimat 2: itu tanpa bunga sama sekali."},
        {"tpl": "banding", "data": {"judul": "umur 30", "rows": [
            {"label": "Cuma ditabung", "nilai": u30, "teks": rp_label(u30), "warna": "abu"},
            {"label": "Tumbuh 5% setahun", "nilai": fv, "teks": rp_label(fv), "warna": "hijau", "sorot": True}]}, "n": 3, "warna": "hijau",
         "arah": (f"Kalimat 1: belokan: kalau uang yang sama tumbuh 5% setahun, umur 30 jadi sekitar {rp_singkat(fv)}. Kalimat 2: lebih dari dua kali lipat, "
                  "dari uang yang sama. Kalimat 3: bedanya cuma waktu yang dibiarkan bekerja. Sebut ini simulasi ilustrasi.")},
        {"tpl": "sinema", "data": {"label": [{"t": "umur 30", "x": 0.5, "y": 0.45}]}, "n": 3, "warna": "hijau",
         "arah": (f"Kalimat 1: kebanyakan kita tidak mulai dari lahir, dan itu tidak apa-apa. Kalimat 2: yang menentukan bukan besarnya, tapi lamanya. "
                  "Kalimat 3: mulai hari ini, dengan angka berapa pun yang sanggup kamu jaga.")},
        _cta("Kamu mulai nabung umur berapa?", "17"),
    ]
    sinema = {"ticker": {"label": "disisihkan", "nilai": f"{lbl}/hari", "sub": "sejak lahir"}, "adegan": [
        {"prompt": SINEMA_GAYA + "A sleeping newborn baby in a simple wooden crib in a modest Indonesian home bedroom at dawn, a small clay piggy bank "
                   "on the windowsill, warm sunrise light through thin curtains.", "gerak": "masuk"},
        {"prompt": SINEMA_GAYA + "A heavy traditional clay piggy bank (celengan ayam) full of rupiah coins and banknotes on a wooden study table, an elementary "
                   "school uniform and a backpack in soft focus behind, afternoon light.", "gerak": "kanan"},
        {"prompt": SINEMA_GAYA + "An Indonesian high school student in white and grey uniform sitting on a motorbike parking area at a school, friends with "
                   "motorbikes blurred in background, late afternoon golden light, contemplative mood.", "gerak": "kiri"},
        {"prompt": SINEMA_GAYA + "Close-up of stacks of rupiah banknotes neatly arranged on an old wooden table next to a worn savings passbook, dramatic "
                   "warm side light, dark background.", "gerak": "masuk"},
        {"prompt": SINEMA_GAYA + "A young sapling growing into a tall tree in an Indonesian rice field landscape at golden hour, time passing, hopeful mood.",
         "gerak": "keluar"},
        {"prompt": SINEMA_GAYA + "A 30-year-old Indonesian office worker seen from behind looking at a city skyline at dusk from a modest apartment balcony, "
                   "calm and hopeful mood.", "gerak": "masuk"},
        {"prompt": SINEMA_GAYA + "A clay piggy bank on a wooden table by a window at night, warm lamp light, a city of lights softly blurred outside.",
         "gerak": "keluar"},
    ]}
    return {
        "topik": "andai_nabung", "judul": f"Kalau sejak lahir disisihkan {lbl} sehari",
        "fakta": {"per_hari": rp(harian), "per_hari_singkat": lbl, "umur_7": rp_singkat(u7), "umur_17": rp_singkat(u17), "umur_30": rp(u30),
                  "umur_30_singkat": rp_singkat(u30), "tumbuh": "5%", "umur_30_tumbuh": rp_singkat(fv), "hari_setahun": "365", "tahun": "30", "umur": "7, 17, 30 tahun"},
        "adegan": adegan, "sinema": sinema, "tanpa_tokoh": True,
        "disclaimer": "Simulasi ilustrasi: 5% setahun hanya asumsi, bukan janji imbal hasil. Bukan nasihat keuangan.",
        "hashtag": ["#gimanakalau", "#nabung", "#bungamajemuk"] + HASHTAG_DASAR,
    }


SINEMA = {"andai_nabung": andai_nabung}


def jadikan_cerita(b, rng):
    """Adegan pertama (hook) diceritakan lewat tokoh di latar hangat (gaya referensi pemilik 9 Des 2026)."""
    a = b["adegan"][0]
    if a["tpl"] != "hook":
        return b
    dasar = b["topik"].split("_")[0] if b["topik"].startswith("checklist") else b["topik"]
    paksa = [t for t in TOKOH if t["nama"].lower() == os.environ.get("TOKOH", "").strip().lower()]
    tk = dict(paksa[0] if paksa else rng.choice(TOKOH)); tk["umur"] = rng.choice([23, 25, 27, 29, 31, 34]); tk["kerja"] = rng.choice(KERJA.get(dasar, ["karyawan"]))
    d = a["data"]
    kartu = {"label": d.get("kicker"), "nilai": d.get("big")}
    if d.get("big2"):
        kartu.update(coret=bool(d.get("strike")), nilai2=d["big2"], label2=d.get("kicker2"), at2=1)
    a["tpl"] = "cerita"
    a["data"] = {"tokoh": tk, "kartu": kartu, "eks": ["datar", "kaget" if d.get("big2") else "bingung", "senang"], "prop": PROP.get(dasar)}
    a["arah"] = (f"Ceritakan lewat tokoh fiktif {tk['nama']}, {tk['umur']} tahun, {tk['kerja']} (sebut namanya di kalimat 1). " + a["arah"])
    b["fakta"]["tokoh"] = f"{tk['nama']}, {tk['umur']} tahun, {tk['kerja']} (fiktif)"
    b["latar"] = LATAR.get(dasar, rng.choice(["kamar", "kedai", "kantor"]))
    # porsi animasi lebih banyak (masukan pemilik 10 Des 2026 malam): tokoh muncul lagi untuk bereaksi dan menutup cerita
    ad = b["adegan"]
    def kartu_dari(x):
        d = x["data"]
        if x["tpl"] == "angka":
            return {"label": d.get("label"), "nilai": d.get("teks"), "v": d.get("nilai"), "fmt": d.get("fmt"), "sub": d.get("sub")}
        if x["tpl"] == "banding":
            r = next((r for r in d.get("rows", []) if r.get("sorot")), (d.get("rows") or [{}])[-1])
            return {"label": r.get("label"), "nilai": r.get("teks")}
        if x["tpl"] == "hook" and d.get("big"):
            return {"label": d.get("kicker"), "nilai": d.get("big")}
        return None
    data_idx = [i for i, x in enumerate(ad) if i > 0 and x["tpl"] != "cta" and kartu_dari(x)]
    if len(ad) >= 4 and data_idx:
        j = data_idx[0]
        ad.insert(j + 1, {"tpl": "cerita", "warna": ad[j].get("warna", "emas"), "n": 2,
                          "data": {"tokoh": tk, "kartu": {k: v for k, v in kartu_dari(ad[j]).items() if k != "v"}, "eks": ["kaget", "bingung"]},
                          "arah": (f"{tk['nama']} bereaksi pada angka barusan: kaget atau tidak menyangka. 2 kalimat pendek dan hidup, "
                                   "boleh dari sudut pandang penonton ('pasti kamu juga...'). Tanpa angka baru.")})
    if ad[-1]["tpl"] == "cta":
        k = next((kartu_dari(x) for x in reversed(ad[:-1]) if x["tpl"] in ("angka", "banding") and kartu_dari(x)), None)
        ad.insert(len(ad) - 1, {"tpl": "cerita", "warna": "hijau", "n": 2,
                                "data": {"tokoh": tk, "kartu": k, "eks": ["datar", "senang"]},
                                "arah": (f"Penutup cerita {tk['nama']}: apa yang akhirnya dia ubah dan pelajarannya untuk penonton. "
                                         "2 kalimat, hangat dan konkret. Tanpa angka baru.")})
    return b


PENJELAS = (" Lalu tambah 1 kalimat sebab-akibat: KENAPA angkanya begitu, tanpa angka baru.")


def perpanjang(b):
    """Reel lebih panjang dan lebih berisi (arahan pemilik 10 Des 2026: rata-rata ~45-60 detik, insight lebih banyak).
    Tiap adegan isi (kecuali penutup) dapat 1 kalimat penjelas, lalu satu adegan 'intinya' sebelum ajakan komentar."""
    for a in b["adegan"]:
        if a["tpl"] != "cta" and not a.get("pas"):
            a["n"] += 1; a["arah"] += PENJELAS
    ins = {"tpl": "hook", "data": {"kicker": "intinya", "big": "Jadi begini."}, "n": 2, "warna": "biru",
           "arah": ("Dua kalimat tanpa angka baru: 1) jawaban atas pertanyaan di awal beserta sebab utamanya, "
                    "2) satu hal yang kalau berubah akan mengubah jawaban itu. Bukan nasihat umum.")}
    i = next((j for j, a in enumerate(b["adegan"]) if a["tpl"] == "cta"), len(b["adegan"]))
    b["adegan"].insert(i, ins)
    return b


# Durasi per kategori (pemilik 17 Des 2026: "ikuti data, riset kategori yang relevan"):
# - data akun sendiri (PostHog, 9-16 Des 2026): reel non-harga-wajar 29-45 dtk dapat 1.200-1.470 views, ditonton 37-42%; setelah
#   perpanjang (11 Des) 50-78 dtk turun ke 93-435 views, ditonton 10-28%. Harga wajar ~60 dtk tetap kuat (1.400-2.400, BUVA 14 rb).
# - Head of Content (423 reel terlaris 2026, 4 Des 2026): median niche keuangan pribadi 39 dtk; Socialinsider (6 juta reel merek,
#   Jan-Jun 2026): median views tertinggi 45-60 dtk; CreatorHouse (2026): titik jenuh penonton di detik ~18 untuk reel 30 dtk.
# Maka: bedah saham tetap ~60 dtk (perpanjang); kategori lain maksimal 12 kalimat (~3,7 dtk/kalimat = ~45 dtk).
PANJANG = {"harga_wajar", "bedah_kilat"}
MAKS_KALIMAT = 12


def pangkas(b, maks):
    """Kurangi jumlah kalimat adegan terpanjang dulu (minimal 1 per adegan) sampai total <= maks."""
    ad = b["adegan"]
    while sum(a["n"] for a in ad) > maks:
        a = max(ad, key=lambda x: x["n"])
        if a["n"] <= 1:
            break
        a["n"] -= 1
    return b


def buat(nama, seed, visual="cerita", **kw):
    """visual: 'cerita' (tokoh di latar hangat) atau 'angka' (pembuka angka besar, latar gelap). Dipilih bobot belajar."""
    rng = random.Random(seed)
    b = (TOPIK.get(nama) or SINEMA.get(nama) or BERITA[nama])(rng, **kw)
    if visual == "cerita" and not b.get("naskah_tetap") and not b.get("tanpa_tokoh") and os.environ.get("VOXEL", "0") != "0":  # VOXEL=0: grafik saja, tanpa tokoh  # tanpa_tokoh: berita tentang orang nyata, tidak ada tokoh fiktif
        b = jadikan_cerita(b, rng)
    if not b.get("sinema") and not b.get("tier") and not b.get("tangga") and nama in PANJANG and not b.get("penjelasan"):  # berkerangka: panjang mengikuti penjelasan  # adegan sinema/kasta sudah disusun lengkap (jumlah adegan = jumlah gambar)
        b = perpanjang(b)
    import aturan  # aturan per segmen (kategori -> subjenis), belajar sendiri dari data (pipeline/aturan.py)
    if nama not in PANJANG and not b.get("penjelasan"):  # topik berkerangka: jumlah kalimat mengikuti penjelasan (23 Des 2026)
        b = pangkas(b, aturan.kalimat_maks(nama) or MAKS_KALIMAT)
    b["aturan_segmen"] = "" if b.get("penjelasan") else aturan.blok(nama)
    at = aturan.jelajah(aturan.aturan(nama), seed)
    b["kata_maks"] = at["kata"]; b["kata1"] = min(8, at["kata"])
    import random as _r
    import variasi
    try:
        import belajar as _bl
        _riw = _bl.riwayat()
    except Exception:  # noqa: BLE001
        _riw = []
    # gaya per reel: tidak mengulang gaya reel terakhir subjenis yang sama (pemilik 20 Des 2026 01:40: variatif, bukan template)
    import dunia  # dunia gerak per topik (20 Des 2026): hanya topik yang punya pembuatnya
    _vis = [x for x in at["visual"] if x != "dunia" or nama in dunia.PEMBUAT] or at["visual"]
    try:  # kombinasi topik + visual dari reel yang diarsip pemilik (21 hari) tidak diulang
        import sinyal_pemilik
        _tl = sinyal_pemilik.terlarang()
        _vis = [x for x in _vis if (nama, x) not in _tl] or _vis
        _vk = sinyal_pemilik.visual_kurang()  # gaya yang berulang diarsip pemilik (23 Des 2026) dijeda 14 hari
        _vis = [x for x in _vis if x not in _vk] or _vis
    except Exception:  # noqa: BLE001
        pass
    vis = variasi.visual(_vis, seed, _riw, at["subjenis"])
    _tetap = {"penutup": "loop", "struktur": "tanya_jawab"} if at["subjenis"] == "kasta" else None  # kasta: urutan kasta tetap, ujung loop
    # daging_pajak (riset harian 22 Des 2026): dua reel teratas pekan ini (pajak_dividen 16.360, volatility_drag 1.907 views) sama-sama
    # mitos_fakta; separuh reel pajak memakai struktur itu, separuh tetap menjelajah (belajar variasi belum punya n >= 3).
    if at["subjenis"] == "daging_pajak" and _r.Random(seed * 31 + 7).random() < 0.5:
        _tetap = {"struktur": "mitos_fakta"}
    b["variasi"] = variasi.pilih(seed, _riw, _tetap, garam=nama)
    if b.get("penjelasan"):  # struktur sudah ditentukan kerangka; resep gaya hanya memutus penjelasan (23 Des 2026)
        b["variasi"].update({"struktur": "kerangka"})
        for _k in ("pemicu", "belokan", "pembuka", "penutup"):
            b["variasi"].pop(_k, None)
    if not (b.get("tier") or b.get("tangga") or b.get("dunia") or (_tetap and not b.get("penjelasan"))):  # yang alurnya terikat gerak layar atau dikunci segmen dilewati
        import zlib
        import segar  # alur cerita berganti tiap reel, tanpa bobot dari views atau pujian (24 Des 2026)
        b["variasi"]["struktur"] = "kerangka"
        b["variasi"]["alur"] = segar.pilih_alur(_riw, _r.Random(seed * 11 + zlib.crc32(nama.encode())), "bedah" if nama in PANJANG else "berita" if nama.startswith("berita") else "",
                                                (b.get("naskah_tetap") or {}).get("alur"))
    b["aturan_segmen"] += " " + variasi.arah(b["variasi"], bedah=nama in PANJANG or bool(b.get("tangga") or b.get("dunia")))  # tangga: alur babak tetap (ikut gerak layar)
    if os.environ.get("VISUAL") and "kasta" not in at["visual"]:  # uji: paksa gaya (workflow uji-reel input visual)
        vis = os.environ["VISUAL"]
    if vis in aturan.VISUAL_3D_HIASAN and not os.environ.get("IZIN_3D"):  # pemilik 24 Des 2026: tanpa dunia 3D hiasan
        vis = "sinema3d"
    if vis == "dunia":
        b = dunia.terapkan(nama, b)
        if not b.get("dunia"):
            vis = next((x for x in at["visual"] if x != "dunia"), "sinema3d")
    at = dict(at, visual=vis, tokoh=at["tokoh"] and vis not in aturan.VISUAL_2D and vis not in ("dunia", "tangga") and vis not in aturan.TANPA_TOKOH_3D)
    b["pembawaan"] = {k: at[k] for k in ("subjenis", "format", "visual", "tokoh", "suara")}
    if b.get("dunia"):  # jenis dunia gerak ikut dicatat supaya belajar() bisa membandingkan antar dunia
        b["pembawaan"]["dunia"] = b["dunia"].get("jenis")
    elif b.get("tangga"):
        b["pembawaan"]["dunia"] = "tangga"
    if at.get("jelajah"):
        b["pembawaan"]["jelajah"] = True
        b["aturan_segmen"] = b["aturan_segmen"].replace(aturan.SUARA_ARAH[aturan.aturan(nama)["suara"]], aturan.SUARA_ARAH[at["suara"]])
    if visual == "cerita" and b["adegan"][0]["tpl"] == "cerita":  # adegan "intinya" juga dibawakan tokoh (porsi animasi lebih banyak)
        tk = b["adegan"][0]["data"]["tokoh"]
        for a in b["adegan"]:
            if a["tpl"] == "hook" and a["data"].get("kicker") == "intinya":
                a["tpl"] = "cerita"
                a["data"] = {"tokoh": tk, "kartu": {"label": "intinya", "nilai": "Simpan ini."}, "eks": ["datar", "bingung", "senang"]}
                a["arah"] = f"{tk['nama']} menyampaikan pelajarannya ke penonton. " + a["arah"]
    import seri  # seri bersambung (20 Des 2026): teaser bagian berikutnya / rujukan bagian sebelumnya
    b = seri.tandai(nama, b)
    for a in b["adegan"]:  # hapus kunci kosong
        a["data"] = {k: v for k, v in a["data"].items() if v is not None}
    return b


if __name__ == "__main__":
    import json, sys
    for n in (sys.argv[1:] or TOPIK):
        print(json.dumps(buat(n, 1), ensure_ascii=False)[:600], "\n")
