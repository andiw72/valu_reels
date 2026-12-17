"""Selingan "kasta" (pemilik 17 Des 2026 17:01): format simulasi gabung-naik-tingkat ala reel merge yang viral, 1-2 kali per minggu.

Visual: `remotion/src/tier.tsx` (koin clay jatuh ke labu, dua koin sekasta melebur jadi kasta di atasnya; kasta ke-i lahir tepat saat
adegan ke-i mulai). Isinya tingkatan jenis emiten IHSG atau jenis instrumen. Tiap kasta membawa satu fakta yang jarang diketahui
(aturan DAGING, AGENTS.md), bukan definisi buku pelajaran.

Sumber fakta (dicek 17 Des 2026, ditulis di caption):
- Peraturan BEI I-X (Kep-00139/BEI/09-2026) dan siaran pers BEI PR 087/BEI.SPR/09-2026 (28 Sep 2026): kriteria harga dan likuiditas
  Papan Pemantauan Khusus dihapus, 92 efek keluar, 42 tetap karena kriteria fundamental;
- idx.co.id/id/produk/indeks: IHSG mengukur saham di Papan Utama dan Papan Pengembangan;
- Panduan metodologi IDX80, LQ45, IDX30 + PR 036/BEI.SPR/04-2026 (efektif 4 Mei 2026): semesta 150 saham, free float minimal 10%,
  maksimal 1 hari tanpa transaksi dalam 6 bulan, bukan saham konsentrasi tinggi (HSC); evaluasi mayor Januari, April, Juli, Oktober;
  batas bobot LQ45 dan IDX30 15%;
- LPS (FAQ, Peraturan LPS 1/2023): penjaminan maksimal Rp2 miliar per nasabah per bank sejak 13 Oktober 2008; bunga di atas tingkat
  bunga penjaminan membuat seluruh simpanan (pokok dan bunga) tidak dijamin; cashback dihitung sebagai bunga; simpanan di lembaga selain
  bank tidak termasuk penjaminan;
- PP 91/2021: PPh final bunga obligasi 10%; UU 24/2002 (SUN) dan UU 19/2008 (SBSN): pembayaran pokok dan imbalan dijamin negara;
- Siaran pers bersama OJK-BI-Bappebti 10 Jan 2025 + POJK 27/2024: pengawasan aset kripto dan derivatif keuangan pasar modal pindah ke OJK,
  derivatif pasar uang dan valas ke BI.
"""

HASHTAG = ["#saham", "#ihsg", "#investasi", "#valuid"]

# palet kasta: dari abu (bawah) ke emas (atas)
WARNA = ["#8E8A84", "#B9573E", "#C98B5A", "#5C8FB8", "#7BA05B", "#E8A93A", "#D9553F", "#F2B544"]


def _ad(i, arah, n=1):
    return {"tpl": "tier", "data": {"kasta": i}, "n": n, "warna": "emas" if i >= 5 else "hijau", "arah": arah}


def kasta_emiten(rng):
    tiers = [("Pemantauan Khusus", "PPK"), ("Papan Akselerasi", "AKS"), ("Papan Pengembangan", "PGB"), ("Papan Utama", "UTM"),
             ("Semesta 150", "150"), ("IDX80", "80"), ("LQ45", "45"), ("IDX30", "30")]
    return {
        "topik": "kasta_emiten", "judul": "Kasta saham di BEI, dari paling bawah sampai IDX30",
        "fakta": {"jumlah_kasta": "8", "ppk_aturan_baru": "28 September 2026: kriteria harga dan likuiditas Papan Pemantauan Khusus dihapus",
                  "ppk_keluar": "92 efek keluar", "ppk_tetap": "42 efek tetap karena masalah fundamental",
                  "ppk_kriteria_sisa": "ekuitas negatif, opini disclaimer, tanpa pendapatan, PKPU atau pailit",
                  "akselerasi": "untuk emiten aset skala kecil atau menengah yang belum memenuhi syarat Papan Pengembangan",
                  "ihsg": "IHSG hanya menghitung saham Papan Utama dan Papan Pengembangan",
                  "semesta": "150 saham dengan nilai transaksi tertinggi 12 bulan, tercatat minimal 6 bulan",
                  "syarat_baru_mei_2026": "free float minimal 10%, maksimal 1 hari tanpa transaksi dalam 6 bulan, bukan saham konsentrasi tinggi",
                  "idx80": "80 dari 150", "lq45": "45 dari 80", "idx30": "30 dari 45",
                  "evaluasi": "Januari, April, Juli, Oktober; berlaku Februari, Mei, Agustus, November", "batas_bobot": "15%"},
        "adegan": [
            _ad(0, ("Hook: saham di bursa punya kasta, dan ada 8 tingkat dari paling bawah sampai paling atas. Kalimat 2: kasta paling bawah "
                    "Papan Pemantauan Khusus. Kalimat 2 wajib: sejak 28 September 2026 harga murah atau sepi transaksi tidak lagi jadi alasan masuk "
                    "sini, 92 efek keluar dan 42 tetap karena masalah fundamental (ekuitas negatif, opini disclaimer, PKPU atau pailit). "
                    "Jangan bilang semua isinya pailit."), 2),
            _ad(1, "Papan Akselerasi: tempat emiten aset kecil atau menengah yang belum memenuhi syarat papan di atasnya. Satu kalimat."),
            _ad(2, ("Papan Pengembangan. Fakta jarang diketahui: IHSG hanya menghitung saham Papan Utama dan Papan Pengembangan, jadi saham "
                    "di kasta bawah tidak ikut menggerakkan IHSG.")),
            _ad(3, "Papan Utama, kasta tertinggi menurut papan. Re-hook: tapi masuk Papan Utama belum berarti masuk radar dana besar.", 2),
            _ad(4, ("Semesta 150: bursa menyaring 150 saham dengan nilai transaksi tertinggi 12 bulan. Sejak Mei 2026 syaratnya ketat: "
                    "free float minimal 10%, maksimal 1 hari tanpa transaksi dalam 6 bulan, dan bukan saham yang dikuasai segelintir pemilik."), 2),
            _ad(5, "IDX80: 80 dari 150 itu. Satu kalimat."),
            _ad(6, ("LQ45: 45 dari 80. Mekanisme: daftarnya dievaluasi Januari, April, Juli, Oktober; reksa dana indeks dan ETF yang mengikuti "
                    "indeks ini menyesuaikan isinya saat daftar berubah. Jangan pakai kata otomatis atau diborong.")),
            _ad(7, ("IDX30, kasta puncak: 30 dari 45, bobot satu saham dibatasi 15%. Penutup implikasi, bukan nasihat: kasta ditentukan "
                    "likuiditas dan saham beredar, bukan murah atau mahalnya. Lalu tanya penonton: sahammu ada di kasta berapa, tulis di komen."), 2),
        ],
        "tier": {"judul": "Kasta saham di BEI", "satuan": "koin", "tiers": [{"nama": a, "kode": b, "warna": WARNA[i]} for i, (a, b) in enumerate(tiers)]},
        "sumber": "Peraturan BEI I-X 2026, siaran pers BEI 087/09-2026 dan 036/04-2026, panduan indeks IDX80/LQ45/IDX30 (idx.co.id)",
        "hashtag": ["#lq45", "#idx30"] + HASHTAG,
        "disclaimer": "Bukan ajakan membeli atau menjual saham.", "tanpa_tokoh": True,
    }


def kasta_instrumen(rng):
    tiers = [("Tabungan", "TAB"), ("Deposito", "DEP"), ("SBN ritel", "SBN"), ("Reksa dana pasar uang", "RDPU"), ("Obligasi korporasi", "OBL"),
             ("Saham", "SHM"), ("Kripto", "KRP"), ("Derivatif", "DRV")]
    return {
        "topik": "kasta_instrumen", "judul": "Makin tinggi kastanya, makin sedikit yang melindungi uangmu",
        "fakta": {"lps_batas": "Rp2 miliar per nasabah per bank sejak 13 Oktober 2008", "lps_gabung": "saldo semua rekening di satu bank dijumlahkan",
                  "lps_bunga": "bunga di atas tingkat bunga penjaminan LPS: seluruh simpanan, pokok dan bunga, tidak dijamin",
                  "lps_cashback": "cashback dihitung sebagai bunga", "lps_nonbank": "simpanan di lembaga selain bank tidak dijamin LPS",
                  "sbn": "pokok dan imbalan SBN dijamin negara lewat undang-undang (UU 24/2002, UU 19/2008)",
                  "pajak_bunga_obligasi": "PPh final 10% (PP 91/2021)",
                  "kripto": "diawasi OJK sejak 10 Januari 2025, sebelumnya Bappebti",
                  "derivatif": "derivatif pasar modal diawasi OJK, derivatif pasar uang dan valas diawasi BI, sejak 10 Januari 2025"},
        "adegan": [
            _ad(0, ("Hook: instrumen keuangan punya 8 kasta, dan makin tinggi kastanya makin sedikit yang melindungi uangmu. Kalimat 2: kasta "
                    "dasar tabungan, dijamin LPS sampai Rp2 miliar per nasabah per bank, saldo semua rekening di satu bank dijumlahkan."), 2),
            _ad(1, ("Deposito. Fakta jarang diketahui: kalau bunga yang diterima di atas tingkat bunga penjaminan LPS, seluruh simpanan, pokok "
                    "dan bunga, tidak dijamin. Cashback dihitung sebagai bunga."), 2),
            _ad(2, "SBN ritel: pokok dan imbalannya dijamin negara lewat undang-undang, bukan lewat LPS. Kuponnya kena PPh final 10%."),
            _ad(3, "Reksa dana pasar uang: di sini perlindungan LPS hilang, karena LPS hanya menjamin simpanan di bank. Re-hook: dan ini baru kasta 4.", 2),
            _ad(4, "Obligasi korporasi: tidak ada penjamin negara maupun LPS, yang menjamin hanya kemampuan bayar perusahaan penerbit. Satu kalimat."),
            _ad(5, "Saham: tidak ada penjamin; kalau perusahaan bubar, pemegang saham dibayar paling akhir setelah semua utang. Satu kalimat."),
            _ad(6, "Kripto: pengawasnya baru pindah ke OJK sejak 10 Januari 2025, sebelumnya Bappebti. Diawasi bukan berarti dijamin. Satu kalimat."),
            _ad(7, ("Derivatif, kasta puncak: kerugian bisa lebih cepat dari modal yang disetor. Penutup implikasi, bukan nasihat: makin tinggi "
                    "kasta, perlindungan berpindah dari lembaga ke dirimu sendiri. Lalu tanya penonton: uangmu paling banyak di kasta berapa, tulis di komen."), 2),
        ],
        "tier": {"judul": "Kasta perlindungan uangmu", "satuan": "koin", "tiers": [{"nama": a, "kode": b, "warna": WARNA[i]} for i, (a, b) in enumerate(tiers)]},
        "sumber": "LPS (FAQ, Peraturan LPS 1/2023), PP 91/2021, UU 24/2002, UU 19/2008, siaran pers OJK-BI-Bappebti 10 Jan 2025",
        "hashtag": ["#lps", "#deposito", "#sbn"] + HASHTAG,
        "disclaimer": "Bukan nasihat keuangan.", "tanpa_tokoh": True,
        "izin_kata": ["dijamin"],  # topiknya memang penjaminan (LPS, negara); larangan umum "dijamin" untuk janji untung
    }


PEMBUAT = {"kasta_emiten": kasta_emiten, "kasta_instrumen": kasta_instrumen}
KAT = {k: "selingan" for k in PEMBUAT}
