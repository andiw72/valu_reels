"""Kategori baru "aturan main bursa" (riset 20 Des 2026, pemilik: kategori lebih banyak): mekanisme perdagangan BEI yang berubah
2025-2026 dan jarang dipahami. Fakta dicek 20 Des 2026:
- idx.co.id (Trading Hours and Mechanism): fraksi harga per rentang, 1 lot = 100 saham, penyelesaian pasar reguler T+2, batas
  auto rejection Rp1 untuk acuan Rp1-Rp10.
- Kep-00136/BEI/09-2026 (Maybank Sekuritas, calcuid, Kompas 22 Sep 2026): harga minimum saham reguler turun dari Rp50 ke Rp1 sejak
  28 September 2026; modal minimal 1 lot dari Rp5.000 jadi Rp100.
- Kep-00002/BEI/04-2025 + siaran pers BEI PR 093/BEI.SPR/10-2026: trading halt 30 menit bila IHSG turun lebih dari 8%, halt lagi
  bila lebih dari 15%, suspensi bila lebih dari 20%; terjadi 16 Oktober 2026 pukul 08:58 JATS, dilanjutkan 09:28.
Persentase ARB sengaja TIDAK dipakai: sumber 20 Des 2026 berbeda (7% di idx.co.id, 15% di broker) dan BEI baru mengumumkan aturan
2027 sebelum 31 Des 2026 (Kompas 16 Des 2026).
"""
from daging import HASHTAG, _cta

TAG = ["#bursaefekindonesia", "#saham"] + HASHTAG


def gocap_hilang(rng):
    return {
        "topik": "gocap_hilang", "judul": "Saham gocap sudah tidak ada",
        "fakta": {"harga_minimum_lama": "Rp50", "harga_minimum_baru": "Rp1", "berlaku": "28 September 2026",
                  "batas_gerak_rentang_rp1_sampai_rp10": "Rp1 naik atau turun per hari", "contoh_rp2": "Rp1 dari Rp2 = 50% dalam sehari",
                  "contoh_rp10": "Rp1 dari Rp10 = 10%", "lot": "1 lot = 100 saham", "modal_minimal_1_lot": "Rp100 (dulu Rp5.000)",
                  "aturan": "Kep-00136/BEI/09-2026"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "harga terendah saham", "big": "Rp1", "sub": "bukan Rp50 lagi"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: sejak 28 September 2026 harga saham terendah di bursa Rp1, bukan Rp50. Kalimat 2: kenapa ini bikin saham murah makin berbahaya?"},
            {"tpl": "angka", "data": {"label": "gerak Rp1 di saham Rp2", "nilai": 50, "teks": "50%", "fmt": "num"}, "n": 2, "warna": "merah",
             "arah": "Mekanisme: di rentang Rp1-Rp10 batas gerak harian Rp1, bukan persen. Di saham Rp2, Rp1 berarti 50% sehari."},
            {"tpl": "banding", "data": {"judul": "batas gerak Rp1 per hari", "rows": [
                {"label": "Saham Rp10", "nilai": 10, "teks": "10%", "warna": "emas"},
                {"label": "Saham Rp2", "nilai": 50, "teks": "50%", "warna": "merah", "sorot": True}]}, "n": 2, "warna": "emas",
             "arah": "Bandingkan: Rp1 di saham Rp10 cuma 10%, di saham Rp2 jadi 50%. Makin murah, makin liar dalam persen."},
            {"tpl": "angka", "data": {"label": "modal minimal 1 lot", "nilai": 100, "teks": "Rp100", "fmt": "num"}, "n": 2, "warna": "hijau",
             "arah": "1 lot tetap 100 saham, jadi modal minimal turun dari Rp5.000 ke Rp100. Implikasi: murah masuk, bukan berarti murah risikonya."},
            _cta("Kamu masih pegang saham di bawah Rp50?", "ADA"),
        ],
        "sumber": "BEI Kep-00136/BEI/09-2026, idx.co.id (fraksi harga dan auto rejection)", "hashtag": ["#sahamgocap"] + TAG,
    }


def trading_halt(rng):
    return {
        "topik": "trading_halt", "judul": "Kapan bursa dihentikan paksa?",
        "fakta": {"ambang_1": "IHSG turun lebih dari 8%: dihentikan 30 menit", "ambang_2": "turun lebih dari 15%: dihentikan 30 menit lagi",
                  "ambang_3": "turun lebih dari 20%: suspensi sampai akhir sesi atau lebih, dengan persetujuan OJK",
                  "kejadian": "16 Oktober 2026, pukul 08:58 waktu JATS, dibuka lagi 09:28", "aturan": "Kep-00002/BEI/04-2025",
                  "catatan": "bila terjadi kurang dari 30 menit sebelum sesi berakhir, halt berlangsung sampai sesi selesai"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "bursa bisa dikunci", "big": "8%", "sub": "IHSG turun segini, semua berhenti"}, "n": 2, "warna": "merah",
             "arah": "Kalimat 1: kalau IHSG turun lebih dari 8% dalam sehari, seluruh perdagangan dihentikan 30 menit. Kalimat 2: dan ini sudah terjadi tahun ini."},
            {"tpl": "daftar", "data": {"judul": "tiga anak tangga rem darurat", "items": [{"t": "Turun > 8%: berhenti 30 menit"},
                                                                                      {"t": "Turun > 15%: berhenti lagi 30 menit"},
                                                                                      {"t": "Turun > 20%: suspensi"}]},
             "n": 3, "warna": "emas", "arah": "Tiga tingkat rem darurat bursa, satu kalimat per tingkat."},
            {"tpl": "angka", "data": {"label": "16 Oktober 2026, berhenti pukul", "nilai": 858, "teks": "08:58", "fmt": "num"}, "n": 2, "warna": "merah",
             "arah": "Kejadian nyata: 16 Oktober 2026 perdagangan dihentikan pukul 08:58 dan dibuka lagi 09:28."},
            {"tpl": "cerita", "data": {}, "n": 2, "warna": "emas",
             "arah": ("Mekanisme dan implikasi: rem ini memberi jeda supaya orang tidak menjual karena panik; order yang sudah ada tidak bisa "
                      "dieksekusi selama jeda. Implikasi, bukan nasihat.")},
            _cta("Kamu pernah kena saat bursa dihentikan?", "PERNAH"),
        ],
        "sumber": "BEI Kep-00002/BEI/04-2025, siaran pers BEI PR 093/BEI.SPR/10-2026", "hashtag": ["#tradinghalt", "#ihsg"] + TAG,
    }


def fraksi_harga(rng):
    return {
        "topik": "fraksi_harga", "judul": "Rp1.995 dan Rp2.000 beda aturan",
        "fakta": {"di_bawah_rp200": "fraksi Rp1", "rp200_sampai_di_bawah_rp500": "fraksi Rp2", "rp500_sampai_di_bawah_rp2000": "fraksi Rp5",
                  "rp2000_sampai_di_bawah_rp5000": "fraksi Rp10", "rp5000_ke_atas": "fraksi Rp25",
                  "contoh": "saham Rp1.995 naik per langkah Rp5, saham Rp2.000 per langkah Rp10",
                  "penyelesaian": "pasar reguler T+2", "lot": "1 lot = 100 saham"},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "langkah harga", "big": "Rp5 vs Rp10", "sub": "beda Rp5 harga, beda aturan"}, "n": 2, "warna": "biru",
             "arah": "Kalimat 1: saham Rp1.995 naik per langkah Rp5, tapi di Rp2.000 per langkah Rp10. Kalimat 2: kenapa ini penting saat antre beli?"},
            {"tpl": "daftar", "data": {"judul": "langkah harga (fraksi)", "items": [{"t": "di bawah Rp200: Rp1"}, {"t": "Rp200 sampai Rp500: Rp2"},
                                                                                {"t": "Rp500 sampai Rp2.000: Rp5"}, {"t": "Rp2.000 sampai Rp5.000: Rp10"},
                                                                                {"t": "Rp5.000 ke atas: Rp25"}]},
             "n": 2, "warna": "emas", "arah": "Sebut bahwa ada lima rentang dan langkahnya membesar; jangan bacakan semua baris."},
            {"tpl": "cerita", "data": {}, "n": 2, "warna": "emas",
             "arah": ("Mekanisme: di dekat batas rentang, satu langkah bisa jadi lebih mahal dalam persen, jadi antrean di harga bulat seperti Rp2.000 "
                      "sering menumpuk. Implikasi, bukan nasihat.")},
            _cta("Kamu sering antre di harga bulat?", "SERING"),
        ],
        "sumber": "idx.co.id (Trading Hours and Mechanism, Peraturan II-A)", "hashtag": ["#fraksiharga"] + TAG,
    }


def _bungkus(f):
    def g(rng):
        b = f(rng); b.setdefault("disclaimer", "Edukasi mekanisme bursa, bukan nasihat keuangan."); b.setdefault("tanpa_tokoh", False)
        return b
    g.__name__ = f.__name__
    return g


PEMBUAT = {k: _bungkus(v) for k, v in {"gocap_hilang": gocap_hilang, "trading_halt": trading_halt, "fraksi_harga": fraksi_harga}.items()}
KAT = {k: "aturan_main" for k in PEMBUAT}
