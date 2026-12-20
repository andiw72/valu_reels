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


# Struktur naskah (perbaikan 20 Des 2026 siang, pemilik: "gitu-gitu aja, nggak bakal viral"): satu dunia gerak `tangga`
# (remotion/src/tangga.tsx) yang menyambung dari awal sampai akhir; tiap babak = satu kejadian fisik yang terlihat (lantai pecah,
# bola jatuh satu anak tangga, rem darurat, tangga melebar). Naskah POV "kamu", taruhan di kalimat pertama, belokan di tengah,
# penutup menjawab hook. Kalimat pendek, satu gagasan per kalimat; narasi mengikuti apa yang sedang terjadi di layar.


def _t(arah, n=2, warna="emas"):
    return {"tpl": "tangga", "data": {}, "n": n, "warna": warna, "arah": arah}


def gocap_hilang(rng):
    return {
        "topik": "gocap_hilang", "judul": "Lantai Rp50 sudah dibongkar",
        "fakta": {"harga_minimum_lama": "Rp50", "harga_minimum_baru": "Rp1", "berlaku": "28 September 2026",
                  "batas_gerak_rentang_rp1_sampai_rp10": "Rp1 naik atau turun per hari", "contoh_rp2": "Rp2 turun Rp1 = 50% dalam sehari",
                  "contoh_rp10": "Rp10 turun Rp1 = 10%", "lot": "1 lot = 100 saham", "modal_minimal_1_lot": "Rp100, dulu Rp5.000"},
        "adegan": [
            _t("Hook, taruhan di kalimat 1 (maks 7 kata): saham Rp50 dulu tidak bisa turun lagi. Kalimat 2: Rp50 itu lantainya, "
               "titik paling bawah. Layar: bola diam di atas lantai Rp50."),
            _t("Belokan pertama: sejak 28 September 2026 lantai itu dibongkar. Kalimat 2: dasarnya sekarang Rp1. Layar: lantai pecah, "
               "bola jatuh ke Rp1.", warna="merah"),
            _t("Mekanisme: di bawah Rp10 harga bergerak satu rupiah per hari. Kalimat 2 (titik tekan): kalau sahammu Rp2, satu langkah "
               "turun itu 50% dalam sehari. Layar: bola turun satu anak tangga, angka -50% muncul.", warna="merah"),
            _t("Bandingkan: satu rupiah yang sama di saham Rp10 cuma 10%. Kalimat 2: makin murah sahamnya, makin brutal geraknya. "
               "Layar: dua bola turun berdampingan."),
            _t("Penutup menjawab hook: lantainya hilang, modal masuk satu lot cuma Rp100. Kalimat 2: murah masuknya, belum tentu murah "
               "risikonya. Lalu tanya penonton satu kata: sahammu pernah nyangkut di gocap? Tulis di komen.", warna="hijau"),
        ],
        "tangga": {"judul": "Harga terendah saham", "fmt": "rp", "dari": 50, "babak": [
            {"lihat": [0, 62], "lantai": [{"nilai": 50, "label": "Rp50 LANTAI"}], "kata": "DULU ADA LANTAI"},
            {"lihat": [0, 62], "ke": 1, "gerak": "jatuh", "mulai": 0.9, "lama": 1.6,
             "lantai": [{"nilai": 50, "label": "Rp50 LANTAI", "pecah": True}, {"nilai": 1, "label": "Rp1", "warna": "#FF4D5E"}],
             "kata": "LANTAI DIBONGKAR"},
            {"lihat": [0, 11], "ke": 1, "gerak": "tangga", "mulai": 1.0, "lama": 0.6, "anak": [{"dari": 1, "ke": 10, "anak": 1}],
             "lencana": {"teks": "-50%"}, "kata": "SATU LANGKAH", "dari": 2},
            {"lihat": [0, 11], "anak": [{"dari": 1, "ke": 10, "anak": 1}], "kata": "RUPIAH YANG SAMA",
             "kembar": {"dari": 10, "ke": 9, "label": "Rp10", "lencana": "-10%"}, "lencana": {"teks": "-50%", "mulai": 0.2}},
            {"lihat": [0, 11], "anak": [{"dari": 1, "ke": 10, "anak": 1}], "kata": "1 LOT = Rp100", "lencana": {"teks": "Rp100", "warna": "#21D19F", "mulai": 0.4}},
        ]},
        "sumber": "BEI Kep-00136/BEI/09-2026, idx.co.id (fraksi harga dan auto rejection)", "hashtag": ["#sahamgocap"] + TAG,
    }


def trading_halt(rng):
    return {
        "topik": "trading_halt", "judul": "Tombol darurat bursa",
        "fakta": {"ambang_1": "IHSG turun lebih dari 8%: berhenti 30 menit", "ambang_2": "turun lebih dari 15%: berhenti 30 menit lagi",
                  "ambang_3": "turun lebih dari 20%: suspensi", "kejadian": "16 Oktober 2026, berhenti 08:58, dibuka lagi 09:28"},
        "adegan": [
            _t("Hook, taruhan di kalimat 1 (maks 7 kata): bursa kita punya tombol darurat. Kalimat 2: 16 Oktober 2026, tombol itu ditekan."),
            _t("Mekanisme: IHSG turun lebih dari 8%, semua transaksi berhenti 30 menit. Layar: bola IHSG jatuh menghantam rem pertama, "
               "layar membeku.", warna="merah"),
            _t("Kejadian nyata: berhenti pukul 08:58, dibuka lagi 09:28. Satu kalimat per jam.", warna="merah"),
            _t("Belokan: masih ada dua rem lagi. Lebih dari 15%, berhenti 30 menit lagi; lebih dari 20%, bursa disuspensi. Layar: tiga rem menyala."),
            _t("Penutup implikasi: selama rem ditekan, tidak ada yang bisa jual, termasuk kamu. Lalu tanya penonton satu kata: "
               "kamu ikut panik waktu itu? Tulis di komen.", warna="hijau"),
        ],
        "tangga": {"judul": "IHSG hari itu", "fmt": "pct", "dari": 0, "label": "IHSG", "aksen": "#5B8FD6", "babak": [
            {"lihat": [-24, 7], "kata": "TOMBOL DARURAT", "rem": [{"nilai": -8, "label": "-8%"}]},
            {"lihat": [-24, 7], "ke": -8, "gerak": "jatuh", "mulai": 0.6, "lama": 1.4, "rem": [{"nilai": -8, "label": "-8%"}],
             "kata": "REM PERTAMA", "tahan": {"teks": "30 MENIT", "mulai": 1.4}},
            {"lihat": [-24, 7], "rem": [{"nilai": -8, "label": "-8%"}], "kata": "08:58 → 09:28", "tahan": {"teks": "16 OKT 2026", "mulai": 0.1}},
            {"lihat": [-24, 7], "rem": [{"nilai": -8, "label": "-8%"}, {"nilai": -15, "label": "-15%"}, {"nilai": -20, "label": "-20% SUSPENSI"}],
             "kata": "MASIH ADA 2 REM"},
            {"lihat": [-24, 7], "rem": [{"nilai": -8, "label": "-8%"}, {"nilai": -15, "label": "-15%"}, {"nilai": -20, "label": "-20% SUSPENSI"}],
             "kata": "TIDAK ADA YANG BISA JUAL"},
        ]},
        "sumber": "BEI Kep-00002/BEI/04-2025, siaran pers BEI PR 093/BEI.SPR/10-2026", "hashtag": ["#tradinghalt", "#ihsg"] + TAG,
    }


def fraksi_harga(rng):
    return {
        "topik": "fraksi_harga", "judul": "Harga saham naik pakai tangga",
        "fakta": {"di_bawah_rp200": "langkah Rp1", "rp200_sampai_di_bawah_rp500": "langkah Rp2", "rp500_sampai_di_bawah_rp2000": "langkah Rp5",
                  "rp2000_sampai_di_bawah_rp5000": "langkah Rp10", "rp5000_ke_atas": "langkah Rp25",
                  "contoh": "Rp1.995 naik ke Rp2.000 (langkah Rp5), lalu Rp2.010 (langkah Rp10)", "lot": "1 lot = 100 saham"},
        "adegan": [
            _t("Hook, taruhan di kalimat 1 (maks 7 kata): harga saham tidak naik mulus. Kalimat 2: dia naik pakai anak tangga."),
            _t("Mekanisme: dari Rp1.995 ke Rp2.000, satu anak tangga Rp5. Layar: bola naik satu anak tangga."),
            _t("Belokan (titik tekan): begitu lewat Rp2.000, anak tangganya melebar jadi Rp10. Layar: jarak anak tangga berlipat.", warna="merah"),
            _t("Ada lima ukuran anak tangga, dari Rp1 sampai Rp25, makin mahal sahamnya makin lebar. Jangan bacakan semua; sebut ujung-ujungnya saja."),
            _t("Penutup implikasi: di harga bulat seperti Rp2.000, satu langkah persennya berubah, jadi antrean sering menumpuk di situ. "
               "Lalu tanya penonton satu kata: kamu sering antre di harga bulat? Tulis di komen.", warna="hijau"),
        ],
        "tangga": {"judul": "Langkah harga saham", "fmt": "rp", "dari": 1990, "babak": [
            {"lihat": [1970, 2040], "anak": [{"dari": 1975, "ke": 2000, "anak": 5}, {"dari": 2000, "ke": 2030, "anak": 10}], "kata": "BUKAN MULUS"},
            {"lihat": [1970, 2040], "ke": 2000, "gerak": "tangga", "mulai": 0.5, "lama": 1.4,
             "anak": [{"dari": 1975, "ke": 2000, "anak": 5}, {"dari": 2000, "ke": 2030, "anak": 10}], "kata": "Rp5 PER LANGKAH"},
            {"lihat": [1970, 2040], "ke": 2020, "gerak": "tangga", "mulai": 0.6, "lama": 1.2,
             "anak": [{"dari": 2000, "ke": 2030, "anak": 10}, {"dari": 1975, "ke": 2000, "anak": 5}], "kata": "TANGGA MELEBAR",
             "lencana": {"teks": "Rp10", "warna": "#FF4D5E"}},
            {"lihat": [1970, 2040], "kata": "5 UKURAN", "rata": [
                {"dari": 0, "ke": 200, "label": "di bawah Rp200", "langkah": "Rp1", "warna": "#8E8A84"},
                {"dari": 200, "ke": 500, "label": "Rp200 - Rp500", "langkah": "Rp2", "warna": "#5C8FB8"},
                {"dari": 500, "ke": 2000, "label": "Rp500 - Rp2.000", "langkah": "Rp5", "warna": "#7BA05B"},
                {"dari": 2000, "ke": 5000, "label": "Rp2.000 - Rp5.000", "langkah": "Rp10", "warna": "#E8A93A"},
                {"dari": 5000, "ke": 99999, "label": "Rp5.000 ke atas", "langkah": "Rp25", "warna": "#FF4D5E"}]},
            {"lihat": [1970, 2040], "anak": [{"dari": 1975, "ke": 2000, "anak": 5}, {"dari": 2000, "ke": 2030, "anak": 10}],
             "lantai": [{"nilai": 2000, "label": "Rp2.000"}], "kata": "ANTREAN MENUMPUK"},
        ]},
        "sumber": "idx.co.id (Trading Hours and Mechanism, Peraturan II-A)", "hashtag": ["#fraksiharga"] + TAG,
    }


def _bungkus(f):
    def g(rng):
        b = f(rng); b.setdefault("disclaimer", "Edukasi mekanisme bursa, bukan nasihat keuangan."); b.setdefault("tanpa_tokoh", True)  # mekanisme bursa: tanpa persona cerita (pembawaan tokoh=False)
        return b
    g.__name__ = f.__name__
    return g


PEMBUAT = {k: _bungkus(v) for k, v in {"gocap_hilang": gocap_hilang, "trading_halt": trading_halt, "fraksi_harga": fraksi_harga}.items()}
KAT = {k: "aturan_main" for k in PEMBUAT}
