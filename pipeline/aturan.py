"""Aturan per segmen reel (kategori -> subjenis) yang belajar sendiri dari data (pemilik 17 Des 2026 18:50).

Arahan pemilik: autopilot harus ramai hari ke hari; aturan lebih bersegmen per kategori dan per jenis yang lebih bercabang; Claude boleh
langsung mengubah aturan dari hasil riset/data tanpa persetujuan. File ini memegang:
1. SEGMEN: tiap topik -> (kategori, subjenis).
2. ATURAN: bawaan per subjenis (panjang naskah, letak jawaban, pola pembuka, ajakan komentar, penutup), disusun dari riset 17 Des 2026:
   - data akun (PostHog, 9-16 Des): non-harga-wajar 29-45 dtk 1.200-1.470 views / ditonton 37-42%, 50-78 dtk 93-435 views / 10-28%;
     harga wajar ~60 dtk stabil 1.400-2.400 (BUVA 14 rb);
   - Head of Content (423 reel terlaris 2026): median keuangan pribadi 39 dtk, sains 56 dtk; reel lebih panjang dapat like/share per view lebih tinggi;
   - CreatorHouse 2026: penonton reel 30 dtk jatuh di detik ~18, jadi jawaban/kejutan harus sebelum detik 15; ambang 50% ditonton antara 25-30 dtk;
   - Viterno 2026 (116 video viral): bentuk menang = satu ketukan < 30 dtk atau cerita/penjelasan ahli > 60 dtk; "pertanyaan dengan jawaban
     bertahap" (tiap jawaban alasan menunggu berikutnya) paling tinggi;
   - referensi pemilik: ajakan komentar SATU kata kunci (frayabaru 9,5 rb komentar), papan angka besar per babak + "part 2" (ceritaunikmu 57 rb like),
     simulasi merge dengan pertanyaan "berapa yang kamu lihat?" (578 rb like).
3. BELAJAR: `python3 pipeline/aturan.py belajar` (dijalankan workflow diagnosa) membaca data/snapshot.jsonl + riwayat, menghitung per subjenis
   views median dan rasio tonton, lalu menggeser panjang naskah (+/- 1 kalimat, dalam batas) ke arah durasi reel yang lebih ramai.
   Hasil di data/aturan_belajar.json (menimpa bawaan) dan data/aturan.md (laporan). Tidak pernah mengubah fakta/angka.
"""
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(ROOT, "data")
BELAJAR = os.path.join(DATA, "aturan_belajar.json")

DAGING_MAT = {"volatility_drag", "rata_rata_semu", "investor_rugi", "urutan_return", "biaya_kecil",
              "sering_menang", "per_puncak", "laba_buyback", "obligasi_turun", "rights_issue",
              "asing_jual", "jatuh_80"}
DAGING_REG = {"pinjol_setahun", "deposito_riil", "jebakan_dividen", "bunga_lps", "pnbp_tambang"}
# riset harian 22 Des 2026: pajak_dividen 16.360 views (13x median) -> pajak investasi jadi subjenis sendiri
DAGING_PAJAK = {"pajak_dividen", "pajak_jual_rugi", "pajak_reksadana", "pajak_kripto", "pajak_marketplace", "pajak_undian"}
# riset harian 25 Des 2026: aturan bursa berkerangka (penjelasan + naskah tetap + sinema 3D), bukan dunia tangga. Pertama: ara_arb_2027.
ATURAN_SEBAB = {"ara_arb_2027"}
# 27 Des 2026 (pemilik: kategori lebih banyak). Tiga kategori baru, topiknya ditulis riset harian di daging.py.
ANGKA_VIRAL = {"juara_judol", "garis_miskin"}   # infografik atau klaim yang sedang ramai, dihitung ulang dengan pembanding yang adil
DI_BALIK_HARGA = {"truk_odol"}  # dari Rp yang kamu bayar, siapa dapat berapa (kopi, tiket, ongkir, beras, paket data)
DULU_SEKARANG = {"tarif_transjakarta"}          # uang yang sama di tahun berbeda, dengan data resmi (gaji, harga, kurs, suku bunga)
# riset harian 29 Des 2026: subjenis daging_gaji (mekanisme potongan di slip gaji: PPh 21 TER, iuran), topik tulisan tangan di daging.py
GAJI = {"naik_gaji_ter"}
# riset harian 1 Jan 2027: subjenis daging_indeks (isi dan cara hitung indeks: bobot, konsentrasi, pembanding antarindeks). Pertama: dua_saham_ihsg.
INDEKS = {"dua_saham_ihsg"}
UTANG = {"cicilan_flat", "kpr_tenor", "kartu_kredit"}


def segmen(nama):
    """(kategori, subjenis) untuk nama topik."""
    if nama in ("harga_wajar",):
        return "harga_wajar", "bedah_tunggal"
    if nama == "bedah_kilat":
        return "harga_wajar", "bedah_kilat"
    if nama.startswith("kasta_"):
        return "selingan", "kasta"
    if nama in ("gocap_hilang", "trading_halt", "fraksi_harga"):
        return "aturan_main", "aturan_bursa"
    if nama in ATURAN_SEBAB:
        return "aturan_main", "aturan_sebab"
    if nama.startswith("inst_"):
        x = nama[5:]
        return "instrumen", {"crypto": "instrumen_volatil", "komoditas": "instrumen_volatil", "emas": "instrumen_lindung",
                             "rdpu": "instrumen_pendapatan", "obligasi": "instrumen_pendapatan"}.get(x, "instrumen_lain")
    if nama in ("berita_makro", "rupiah_2027", "simpanan_timpang", "rapikan_2027", "berita_prabowo"):
        return "makro", "makro_dampak"
    if nama in ("berita_aksi", "berita_insider"):
        return "aksi", "aksi_korporasi"
    if nama in ("berita_tokoh", "wapres_lhkpn"):
        return "tokoh", "tokoh_publik"
    if nama == "tren":
        return "tren", "tren_harian"
    if nama in DAGING_MAT:
        return "simulasi", "daging_matematika"
    for himp, sub in ((ANGKA_VIRAL, "angka_viral"), (DI_BALIK_HARGA, "di_balik_harga"), (DULU_SEKARANG, "dulu_sekarang")):
        if nama in himp:
            return "data_publik", sub
    if nama in GAJI:
        return "simulasi", "daging_gaji"
    if nama in INDEKS:
        return "simulasi", "daging_indeks"
    if nama in DAGING_PAJAK:
        return "simulasi", "daging_pajak"
    if nama in DAGING_REG:
        return "simulasi", "daging_aturan"
    if nama == "desember_ihsg":
        return "simulasi", "daging_data_pasar"
    if nama == "trading_ai":
        return "simulasi", "kenyataan_pahit"
    if nama in UTANG:
        return "simulasi", "simulasi_utang"
    return "simulasi", "pemula"


# kalimat: maksimal kalimat naskah (~3,7 dtk per kalimat). None = bentuk tetap (bedah saham memakai topik.perpanjang).
ATURAN = {
    "bedah_tunggal": {"kalimat": None, "jawab": 12,
                      "arah": "Pertanyaan 'pantasnya berapa?' di kalimat pertama, garis harga wajar terlihat sebelum detik 12."},
    "bedah_kilat": {"kalimat": None, "jawab": 8, "arah": "Tiga emiten, satu angka per emiten, ritme cepat; emiten pertama terjawab sebelum detik 8."},
    "kasta": {"kalimat": 12, "jawab": 5,
              "arah": ("Format pertanyaan dengan jawaban bertahap: tiap kasta jadi alasan menunggu kasta berikutnya. Kalimat pertama menyebut "
                       "jumlah kasta dan menantang penonton menebak puncaknya. Ajakan komentar satu kata/angka (nomor kasta).")},
    "instrumen_volatil": {"kalimat": 11, "jawab": 8,
                          "arah": ("Buka dengan pergerakan harga paling ekstrem dari FAKTA sebagai kejutan, jelaskan SATU penggerak di baliknya. "
                                   "Ajakan komentar: tebak arah (naik/turun) satu kata.")},
    "instrumen_lindung": {"kalimat": 11, "jawab": 10,
                          "arah": "Buka dengan anggapan umum yang ternyata keliru soal instrumen ini, lalu penggerak harganya. Ajakan komentar satu kata."},
    "instrumen_pendapatan": {"kalimat": 11, "jawab": 10,
                             "arah": "Buka dengan dari mana hasilnya sebenarnya datang (yang jarang disadari), lalu satu angka hasil. Ajakan komentar satu kata."},
    "instrumen_lain": {"kalimat": 11, "jawab": 10, "arah": "Satu kejutan, satu mekanisme, satu angka."},
    "makro_dampak": {"kalimat": 10, "jawab": 10,
                     "arah": ("Berita diterjemahkan ke dompet penonton di kalimat 1-2 (harga, cicilan, gaji). Jangan membacakan berita; "
                              "dampak dulu, sebab kemudian. Ajakan komentar: setuju/tidak satu kata.")},
    "aksi_korporasi": {"kalimat": 10, "jawab": 10,
                       "arah": "Aksi korporasi diterjemahkan ke 'apa artinya untuk pemegang saham kecil' sebelum detik 10. Netral, tanpa ajakan beli/jual."},
    "tokoh_publik": {"kalimat": 10, "jawab": 8, "arah": "Satu angka paling mengejutkan dari FAKTA di kalimat pertama, lalu konteksnya. Netral."},
    "tren_harian": {"kalimat": 9, "jawab": 6, "arah": "Satu ketukan: tren hari ini, satu fakta uang di baliknya, selesai. Pendek."},
    "daging_matematika": {"kalimat": 12, "jawab": 12,
                          "arah": ("Teka-teki angka di kalimat pertama (hasil yang terasa salah), jawaban mekanismenya sebelum detik 15, "
                                   "lalu satu implikasi yang layak disimpan. Ajakan komentar: tebak angkanya.")},
    "daging_aturan": {"kalimat": 12, "jawab": 12,
                      "arah": ("Buka dengan aturan yang jarang diketahui dan dampaknya ke uang penonton, sebut nama aturannya sekali. "
                               "Ajakan komentar: 'baru tahu' atau pengalaman satu kata.")},
    "daging_pajak": {"kalimat": 11, "jawab": 10,
                     "arah": ("Anggapan pajak yang dipercaya banyak orang di kalimat pertama, dibantah dengan aturan (sebut nomornya sekali) "
                              "dan satu contoh nominal dari FAKTA sebelum detik 10. Belokan: sisi lain aturan yang sama. Penutup implikasi, bukan nasihat. "
                              "Ajakan komentar: tebakan satu kata.")},
    "daging_gaji": {"kalimat": 12, "jawab": 10,
                    "arah": ("Mulai dari baris slip gaji yang dikenali semua karyawan, ikuti satu gaji contoh dari FAKTA bulan demi bulan sampai angka yang mengagetkan, "
                             "lalu sebab mekanismenya. Penutup implikasi untuk slip berikutnya, bukan nasihat. Ajakan komentar: naik/turun/nol satu kata.")},
    "daging_indeks": {"kalimat": 12, "jawab": 10,
                      "arah": ("Mulai dari angka indeks yang semua orang dengar, bongkar isinya: siapa yang menyumbang berapa dari FAKTA, lalu cara hitung indeks yang menjelaskannya. "
                               "Penutup implikasi bagi portofolio penonton, tanpa menyarankan saham atau indeks tertentu. Ajakan komentar: pilihan dua kata.")},
    "daging_data_pasar": {"kalimat": 12, "jawab": 10, "arah": "Pola data historis sebagai pertanyaan, jawaban per tahun bertahap seperti hitung mundur."},
    "kenyataan_pahit": {"kalimat": 13, "jawab": 10,
                        "arah": ("Bongkar janji yang beredar dengan data, nada lugas tanpa menghakimi penonton. Tiap kalimat satu fakta keras. "
                                 "Ajakan komentar: pernah ditawari, satu kata.")},
    "simulasi_utang": {"kalimat": 11, "jawab": 10, "arah": "Angka total bayar yang mengejutkan di kalimat pertama, lalu dari mana selisihnya."},
    "aturan_bursa": {"kalimat": 11, "jawab": 8,
                     "arah": ("Aturan bursa yang baru berubah atau jarang dipahami: angka aturan di kalimat pertama, mekanisme dengan contoh "
                              "sehari-hari, lalu implikasi. Nomor aturan cukup di caption, jangan diucapkan. Kalimat pendek. Ajakan komentar satu kata.")},
    "angka_viral": {"kalimat": 13, "jawab": 12,
                    "arah": ("Klaim yang sedang ramai di kalimat pertama, lalu hitung ulang dengan pembanding yang adil dari FAKTA. Bahas cara membaca angkanya, "
                             "jangan menghakimi warga daerah atau kelompok mana pun. Ajakan komentar: tebak urutan.")},
    "di_balik_harga": {"kalimat": 12, "jawab": 10,
                       "arah": ("Satu harga sehari-hari, lalu ikuti uangnya ke tiap pihak dari yang terkecil ke yang terbesar. Belokan: pihak yang bagiannya "
                                "tidak disangka. Ajakan komentar: tebak siapa yang paling besar.")},
    "dulu_sekarang": {"kalimat": 12, "jawab": 10,
                      "arah": ("Satu jumlah uang yang sama di dua tahun berbeda, lalu apa yang bisa dibelinya menurut FAKTA. Belokan: yang justru jadi lebih murah. "
                               "Ajakan komentar: harga yang paling diingat.")},
    "aturan_sebab": {"kalimat": 11, "jawab": 8,
                     "arah": ("Aturan bursa yang baru diputuskan, diceritakan lewat akibatnya: satu contoh harga diikuti sampai selesai, sebab mekanisme, "
                              "lalu arti. Nomor aturan di caption saja. Ajakan komentar satu kata.")},
    "pemula": {"kalimat": 10, "jawab": 8, "arah": "Pendek, satu kejutan, tanpa nasihat normatif."},
}
BATAS = (8, 16)


# ------------------------------------------------------------------ pembawaan per subjenis (17 Des 2026 23:10, pemilik: per kategori
# mendalam: pakai 3D clay atau tidak, suara atau tidak, karakter atau tidak, slide foto atau reel; berdasarkan data).
# Bukti yang dipakai (dicek 17 Des 2026):
#  D1 akun sendiri (26 reel): bedah saham (panel data + suara, tanpa tokoh) median ~1.600 views, terbaik 19.628 views dan 271 simpan;
#     makro bersuara padat 55-77 dtk: skip 74-75%, ditonton 9-13%; aksi korporasi 73 dtk ditonton 22%.
#  D2 Virlo (Reels IG Okt-Nov 2026): avatar/animasi 1,17x video serupa, tanpa wajah tanpa suara 1,06x, tanpa wajah bersuara 0,98x.
#  D3 Scrptly (998 reel 15-60 dtk, Sep 2026): makin padat ucapan per detik makin kecil jangkauan (0,65 hampir diam vs 0,42 bicara terus).
#  D4 Emplifi (10.110 reel, Mar 2026): ucapan di 3 detik pertama +24,7% bertahan 10 dtk; musik saja +11,9% diputar ulang (loop).
#  D5 Format: Reels unggul jangkauan, carousel unggul simpan (Socialinsider 21 juta post, Buffer, Fanpage Karma 2026);
#     akun keuangan Q3 2026: Reels 32 vs carousel 29 interaksi median (Emplifi). Maka semua segmen tetap Reels; carousel belum dipakai.
#  D6 SSRN (300 reel edukasi, Okt 2026): di dalam satu akun, tipe hook/durasi tidak konsisten menentukan; lonjakan jarang (9,7%),
#     jadi tiap segmen diuji terus dan belajar() menggeser aturan dari data akun sendiri.
# suara: penuh = narasi biasa; ringan = kalimat pendek, satu baris per ketukan (D3); musik = tanpa suara, teks di layar + musik + SFX (D2, D4 loop).
# visual: sinema3d = ruang 3D sinematik, bendanya data naskah itu sendiri; kasta = simulasi gabung-naik-tingkat. tokoh = tokoh clay fiktif berperan (D2).
PEMBAWAAN = {
    "bedah_tunggal":        dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh",  kata=12, pembuka="pertanyaan harga pantas", penutup="tanya pendapat + outro", dasar="D1"),
    "bedah_kilat":          dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh",  kata=10, pembuka="tiga kode sekaligus", penutup="tebak emiten berikutnya", dasar="D1"),
    "kasta":                dict(format="reel", visual=['kasta'], tokoh=False, suara="musik", kata=10, pembuka="tantangan tebak puncak", penutup="loop: kalimat akhir menyambung ke awal", dasar="D2 D3 D4, referensi merge viral tanpa narasi"),
    "instrumen_volatil":    dict(format="reel", visual=['sinema3d'], tokoh=True,  suara="ringan", kata=9, pembuka="pergerakan paling ekstrem", penutup="tebak arah satu kata", dasar="D2 D3"),
    "instrumen_lindung":    dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="ringan", kata=9, pembuka="anggapan umum yang keliru", penutup="satu kata", dasar="D2 D3"),
    "instrumen_pendapatan": dict(format="reel", visual=['sinema3d'], tokoh=True,  suara="ringan", kata=9, pembuka="dari mana hasilnya", penutup="satu kata", dasar="D2 D3"),
    "instrumen_lain":       dict(format="reel", visual=['sinema3d'], tokoh=True,  suara="ringan", kata=9, pembuka="kejutan", penutup="satu kata", dasar="D2 D3"),
    "makro_dampak":         dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="ringan", kata=9, pembuka="dampak ke dompet di detik 1", penutup="setuju/tidak", dasar="D1 (skip 74%) D2 D3 D4"),
    "aksi_korporasi":       dict(format="reel", visual=['sinema3d'], tokoh=False, suara="ringan", kata=9, pembuka="arti untuk pemegang saham kecil", penutup="pendapat satu kata", dasar="D1 D3; panel emiten, tanpa tokoh"),
    "tokoh_publik":         dict(format="reel", visual=['sinema3d'], tokoh=False, suara="ringan", kata=9, pembuka="angka paling mengejutkan", penutup="pendapat satu kata", dasar="D3; tanpa tokoh fiktif agar tidak dikira orang aslinya"),
    "tren_harian":          dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="ringan", kata=8, pembuka="tren hari ini", penutup="satu kata", dasar="D2 D3"),
    "daging_matematika":    dict(format="reel", visual=['sinema3d', 'dunia'], tokoh=True,  suara="penuh",  kata=11, pembuka="hasil yang terasa salah", penutup="tebak angka", dasar="D2 D4: penjelasan butuh kata"),
    "daging_aturan":        dict(format="reel", visual=['sinema3d', 'dunia', 'rekaman'], tokoh=True,  suara="penuh",  kata=11, pembuka="aturan yang jarang diketahui", penutup="baru tahu?", dasar="D2 D4"),
    "daging_gaji":          dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="penuh",  kata=11, pembuka="baris slip gaji yang mengagetkan", penutup="naik, turun, atau nol", dasar="riset harian 29 Des 2026: pembuka situasi yang dikenali (Trender 231.626 reel)"),
    "daging_pajak":         dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="penuh",  kata=11, pembuka="anggapan pajak yang keliru", penutup="tebak satu kata", dasar="pajak_dividen 22 Des 2026: nyata + mitos_fakta 13x median"),
    "daging_indeks":        dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh", kata=11, pembuka="angka indeks yang ramai, lalu dibongkar", penutup="lebih dalam atau lebih dangkal", dasar="riset harian 1 Jan 2027: rapor IHSG 2026 (Bareksa, CNBC Indonesia) dan data harga_wajar sebagai reel teramai 7 hari"),
    "daging_data_pasar":    dict(format="reel", visual=['sinema3d'], tokoh=False, suara="ringan", kata=9, pembuka="pola sebagai pertanyaan", penutup="tebak tahun ini", dasar="D3: grafik yang bicara"),
    "kenyataan_pahit":      dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="penuh",  kata=11, pembuka="janji yang beredar", penutup="pernah ditawari?", dasar="D2 D4"),
    "simulasi_utang":       dict(format="reel", visual=['sinema3d', 'rekaman'], tokoh=True,  suara="penuh",  kata=11, pembuka="total bayar mengejutkan", penutup="tebak angka", dasar="D2 D4"),
    "angka_viral":          dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh", kata=12, pembuka="klaim yang sedang ramai", penutup="tebak urutan", dasar="permintaan pemilik 27 Des 2026"),
    "di_balik_harga":       dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh", kata=12, pembuka="satu harga sehari-hari", penutup="tebak bagian terbesar", dasar="permintaan pemilik 27 Des 2026"),
    "dulu_sekarang":        dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh", kata=12, pembuka="uang sama beda tahun", penutup="harga yang diingat", dasar="permintaan pemilik 27 Des 2026"),
    "aturan_sebab":         dict(format="reel", visual=['sinema3d'], tokoh=False, suara="penuh", kata=12, pembuka="tebakan akibat aturan", penutup="satu kata", dasar="riset 25 Des 2026: aturan baru BEI 2027"),
    "aturan_bursa":         dict(format="reel", visual=['tangga'], tokoh=False, suara="penuh", kata=10, pembuka="angka aturan", penutup="satu kata", dasar="riset 20 Des 2026"),
    "pemula":               dict(format="reel", visual=['sinema3d'], tokoh=True,  suara="ringan", kata=9, pembuka="satu kejutan", penutup="satu kata", dasar="D1 D3"),
}
# nyata (20 Des 2026): bahan kasar realistis + kamera setinggi mata (referensi Blender). 
# visual: daftar pilihan (dipilih per reel dari seed, belajar() bisa mengunci yang paling ramai). 3D: clay, kertas, blueprint, lowpoly
# (remotion/src/clay.tsx); 2D tanpa animasi 3D: ponsel (layar aplikasi), terminal (layar pantau pasar) (remotion/src/gaya2d.tsx); kasta.
# Dasar 20 Des 2026: referensi pemilik (10 gaya animasi Claude; reel jadwal dividen bergaya aplikasi 16 rb like; terminal trading 27 rb like);
# variasi gaya per kategori menghindari kesan seragam; tokoh hanya dipakai di gaya 3D.
# Riset harian 23 Des 2026: blueprint keluar dari semua daftar. Dua reel blueprint (wapres_lhkpn 211 views, biaya_kecil 369) diarsip
# pemilik 22 Des 2026 dan audit mencatat cacat tampilan berat (kartu teks mepet/terpotong di tepi atas). Penggantinya 2D `kapur`
# (papan tulis kapur, gaya2d.tsx); daging_matematika juga mendapat `nyata` (gaya reel terbaik pekan ini, pajak_dividen 21 rb views).
# Kode blueprint di clay.tsx tetap ada (bisa dipaksa lewat uji VISUAL=blueprint).
# rekaman (pemilik 23 Des 2026: "ada yg pakai animasi, 3d, real, slide grafik aja, atau cuplik"): cuplikan nyata per adegan cerita,
# satu klip AI bila subjenis dan anggaran mengizinkan (pipeline/video_ai.py). Tanpa tokoh clay.
# panggung (pemilik 24 Des 2026 01:21: latar TIDAK boleh polos, ikon bergerak 2D, penyajian data berganti; pipeline/panggung.py). Menggantikan
# `bersih` yang salah tangkap. Asal keputusan (00:19: "animasinya itu itu aja ... kadang tidak masuk konteksnya dengan naskah"; versi tanpa animasi lebih bagus):
# Semua gaya 3D HIASAN (clay, kertas, blueprint, lowpoly, nyata)
# keluar dari daftar dan tidak boleh dipilih lagi. Animasi hanya boleh bila memperagakan mekanisme topiknya (dunia, tangga, kasta).
VISUAL_3D_HIASAN = {"clay", "kertas", "blueprint", "lowpoly", "nyata", "panggung", "bersih", "ponsel", "terminal", "kapur"}  # tidak dipilih
# sinema3d (pemilik 24 Des 2026 10:55): gaya bawaan. "Tanpa 3D" di nama lama berarti tanpa 3D HIASAN; panggung ikon 2D tidak dipilih lagi.
VISUAL_TANPA_3D = {"sinema3d", "rekaman"}
TANPA_TOKOH_3D = {"rekaman", "sinema3d"}
VISUAL_2D = {"ponsel", "terminal", "kapur"}
JUDUL_2D = {"daging_matematika": "Hitung ulang", "tokoh_publik": "Catatan", "aturan_bursa": "Aturan bursa", "bedah_kilat": "Pindai emiten", "instrumen_volatil": "Pantau harga", "instrumen_pendapatan": "Portofolio", "makro_dampak": "Notifikasi",
            "aksi_korporasi": "Aksi korporasi", "daging_aturan": "Mutasi rekening", "daging_pajak": "Bukti potong", "daging_gaji": "Slip gaji", "daging_data_pasar": "Riwayat IHSG", "daging_indeks": "Isi indeks", "kenyataan_pahit": "Bot trading",
            "simulasi_utang": "Tagihan"}
SUARA_ARAH = {
    "penuh": "Narasi penuh; kalimat pertama terucap di detik pertama.",
    "ringan": "Narasi ringan: satu baris pendek per ketukan, tiap kalimat membawa info baru, jangan menarasikan yang sudah terlihat di layar.",
    "musik": ("TANPA SUARA: kalimat dibaca penonton sebagai teks di layar dengan musik. Tiap kalimat maksimal 10 kata dan 60 huruf, satu fakta "
              "(fakta panjang: ambil intinya saja), bisa dipahami tanpa didengar; kalimat terakhir menyambung ke kalimat pertama (loop)."),
}


def _belajar():
    try:
        return json.load(open(BELAJAR))
    except (OSError, ValueError):
        return {}


def aturan(nama):
    k, s = segmen(nama)
    a = dict(ATURAN.get(s, ATURAN["pemula"])); b = _belajar().get(s, {})
    if a.get("kalimat") and b.get("kalimat"):
        a["kalimat"] = b["kalimat"]
    if b.get("catatan"):
        a["catatan"] = b["catatan"]
    a.update(PEMBAWAAN.get(s, PEMBAWAAN["pemula"]))
    for f in ("suara", "tokoh"):  # hasil belajar boleh menimpa pembawaan bila datanya cukup
        if f in b:
            a[f] = b[f]
    if b.get("visual") and b["visual"] in a["visual"]:
        # pemenang dapat bobot 2x, tapi gaya lain dan gaya baru tetap ikut bergilir (pemilik 20 Des 2026: inovasi tanpa henti, bukan dikunci)
        a["visual"] = [b["visual"]] + list(a["visual"])
    a["kategori"], a["subjenis"] = k, s
    return a


def jelajah(a, seed):
    """Eksplorasi 20%: tukar suara penuh<->ringan atau nyalakan/matikan tokoh, supaya belajar() punya pembanding.
    Bedah saham dan kasta tidak dijelajah (bentuk tetap)."""
    import random
    if a["subjenis"] in ("bedah_tunggal", "bedah_kilat", "kasta", "tokoh_publik"):
        return a
    r = random.Random(seed * 31 + 7)
    if r.random() < 0.2:
        a = dict(a)
        if r.random() < 0.5 and a["suara"] in ("penuh", "ringan"):
            a["suara"] = "ringan" if a["suara"] == "penuh" else "penuh"
        else:
            a["tokoh"] = not a["tokoh"]
        a["jelajah"] = True
    return a


def kalimat_maks(nama):
    return aturan(nama).get("kalimat")


def blok(nama):
    """Teks untuk prompt naskah."""
    a = aturan(nama)
    t = (f"ATURAN SEGMEN ({a['kategori']} / {a['subjenis']}): {a['arah']} Pembuka: {a['pembuka']}. Penutup: {a['penutup']}. "
         f"{SUARA_ARAH[a['suara']]} Jawaban atau kejutan utama harus terucap sebelum detik "
         f"{a['jawab']} (sekitar {max(1, round(a['jawab'] / 3.7))} kalimat pertama).")
    if a.get("catatan"):
        t += " Dari data segmen ini: " + a["catatan"]
    return t


# ------------------------------------------------------------------ belajar dari data
def _baris():
    """Satu baris per reel terbit: snapshot terakhir umur >= 24 jam (atau terakhir yang ada) + topik dari riwayat."""
    snap = {}
    try:
        for x in open(os.path.join(DATA, "snapshot.jsonl")):
            if not x.strip():
                continue
            r = json.loads(x)
            if r.get("views") is None:
                continue
            p = snap.get(r["id"])
            if p is None or (p.get("umur", 0) < 24 and r.get("umur", 0) >= p.get("umur", 0)) or (r.get("umur", 0) >= 24 and r.get("umur", 0) <= 72):
                snap[r["id"]] = r
    except OSError:
        pass
    topik, pemb, sfx, vari = {}, {}, {}, {}
    for x in open(os.path.join(DATA, "riwayat.jsonl")):
        if x.strip():
            r = json.loads(x)
            if r.get("media_id"):
                topik[r["id"]] = r.get("topik_dasar") or r.get("topik"); pemb[r["id"]] = r.get("pembawaan"); vari[r["id"]] = r.get("variasi"); sfx[r["id"]] = r.get("sfx")
    try:  # reel diarsip/dihapus pemilik = contoh terburuk (pemilik 21 Des 2026: "artinya menurutku kurang")
        import sinyal_pemilik
        _arsip = sinyal_pemilik.arsip()
    except Exception:  # noqa: BLE001
        _arsip = set()
    out = []
    for rid, r in snap.items():
        if rid in _arsip:
            r = dict(r, views=0, arsip=True)
        t = topik.get(rid) or r.get("topik")
        if not t or not r.get("durasi"):
            continue
        pb = pemb.get(rid) or {}
        out.append({"id": rid, "topik": t, "subjenis": segmen(t)[1], "durasi": r["durasi"], "views": r.get("views") or 0,
                    "suara": pb.get("suara"), "tokoh": pb.get("tokoh"), "visual": pb.get("visual"), "variasi": vari.get(rid), "sfx": sfx.get(rid) or [],
                    "tonton": (r.get("avg_watch_ms") or 0) / 1000 / r["durasi"], "skip": r.get("skip_rate"), "umur": r.get("umur", 0)})
    return out


def belajar():
    rows = [r for r in _baris() if r["umur"] >= 12]
    lama = _belajar(); baru = {}; L = ["# Aturan segmen: belajar dari data", ""]
    if rows:
        med_all = statistics.median(r["views"] for r in rows)
        L.append(f"Reel dinilai: {len(rows)}, median views akun {med_all:.0f}.")
        L.append("")
    for s in sorted({r["subjenis"] for r in rows}):
        g = sorted([r for r in rows if r["subjenis"] == s], key=lambda r: -r["views"])
        a = ATURAN.get(s, ATURAN["pemula"]); L0 = lama.get(s, {})
        # basis = bawaan di ATURAN; bila bawaan diubah (riset baru), hasil belajar lama direset ke bawaan baru
        k0 = L0.get("kalimat") if L0.get("basis") == a.get("kalimat") else a.get("kalimat")
        if L0.get("n") == len(g) and L0.get("basis") == a.get("kalimat"):  # tidak ada reel baru: jangan geser lagi (idempoten)
            baru[s] = L0; L.append(f"- {s}: tidak ada data baru (n {len(g)}), maks kalimat {L0.get('kalimat')}"); continue
        ent = {"basis": a.get("kalimat"), "n": len(g), "views_median": statistics.median(r["views"] for r in g),
               "tonton_median": round(statistics.median(r["tonton"] for r in g), 3), "durasi_median": round(statistics.median(r["durasi"] for r in g), 1)}
        catatan = []
        if k0 and len(g) >= 4:
            atas, bawah = g[:len(g) // 2], g[len(g) // 2:]
            da, db = statistics.mean(r["durasi"] for r in atas), statistics.mean(r["durasi"] for r in bawah)
            k = k0
            if da < db - 5:
                k = max(BATAS[0], k0 - 1); catatan.append(f"reel ramai lebih pendek ({da:.0f} vs {db:.0f} dtk)")
            elif da > db + 5:
                k = min(BATAS[1], k0 + 1); catatan.append(f"reel ramai lebih panjang ({da:.0f} vs {db:.0f} dtk)")
            if ent["tonton_median"] < 0.3 and k == k0:
                k = max(BATAS[0], k0 - 1); catatan.append(f"rata-rata ditonton cuma {ent['tonton_median']:.0%}")
            ent["kalimat"] = k
            best = g[0]
            catatan.append(f"terbaik {best['topik']} {best['views']} views pada {best['durasi']:.0f} dtk")
        elif k0:
            ent["kalimat"] = k0
        # pembawaan: bandingkan suara (penuh/ringan) dan tokoh (ya/tidak) bila tiap varian punya >= 3 reel
        for f in ("suara", "tokoh", "visual"):
            v = {}
            for r in g:
                if r.get(f) is not None:
                    v.setdefault(r[f], []).append(r["views"])
            v = {x: y for x, y in v.items() if len(y) >= 3}
            if len(v) >= 2:
                m = sorted(((statistics.median(y), x) for x, y in v.items()), reverse=True)
                if m[0][0] >= 1.3 * m[1][0]:
                    ent[f] = m[0][1]; catatan.append(f"{f} {m[0][1]} lebih ramai ({m[0][0]:.0f} vs {m[1][0]:.0f} views)")
        if catatan:
            ent["catatan"] = "; ".join(catatan) + "."
        baru[s] = ent
        L.append(f"- {s}: n {ent['n']}, views median {ent['views_median']:.0f}, ditonton {ent['tonton_median']:.0%}, durasi {ent['durasi_median']} dtk"
                 + (f", maks kalimat {k0} -> {ent['kalimat']}" if ent.get("kalimat") else "") + (f" ({ent['catatan']})" if catatan else ""))
    for s, v in lama.items():  # segmen tanpa data baru tetap dipakai
        baru.setdefault(s, v)
    json.dump(baru, open(BELAJAR, "w"), ensure_ascii=False, indent=1)
    import variasi  # variasi per reel (audio, visual, pembawaan): nilai terbaik per dimensi bila data cukup
    vb = variasi.belajar([r for r in rows if r.get("variasi")])
    L += ["", "## Variasi per dimensi"] + ([f"- {k}: terbaik {v.get('terbaik', '-')} (n {v['n']})" for k, v in vb.items()] or ["- belum cukup data (minimal 3 reel per nilai)."])
    L += [""] + belajar_sfx(rows)
    L += [""] + audit_ig()
    open(os.path.join(DATA, "aturan.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def audit_ig():
    """Skill ig-audit (20 Des 2026): kelipatan outlier tiap reel = views / median 30 reel terakhir akun sendiri (bukan views mentah).
    >= 3x = sinyal (pola hook, pemicu, struktur dicatat ke data/audit.json untuk playbook naskah); <= 0,5x = jangan diulang."""
    import igskill
    hook, vari = {}, {}
    for x in open(os.path.join(DATA, "riwayat.jsonl")):
        if x.strip():
            r = json.loads(x); hook[r["id"]] = r.get("hook"); vari[r["id"]] = r.get("variasi") or {}
    rows = sorted(_baris(), key=lambda r: r["id"])
    a = igskill.audit([r for r in rows if r.get("umur", 0) >= 24])
    L = ["# Audit outlier (skill ig-audit)"]
    if not a["reel"]:
        return L + ["- belum cukup reel berumur >= 24 jam."]
    L.append(f"Median views 30 reel terakhir: {a['median']:.0f}.")
    atas = [r for r in a["reel"] if r["kali"] >= 3][:5]; bawah = [r for r in a["reel"] if r["kali"] <= 0.5][-5:]
    for judul, kel in (("Meledak (>= 3x median)", atas), ("Sepi (<= 0,5x median)", bawah)):
        L.append(f"## {judul}")
        L += [f"- {r['id']} {r['topik']} {r['kali']}x | pemicu {vari.get(r['id'], {}).get('pemicu', '-')} | struktur "
              f"{vari.get(r['id'], {}).get('struktur', '-')} | hook: {hook.get(r['id']) or '-'}" for r in kel] or ["- tidak ada"]
    json.dump({"median": a["median"], "meledak": [{"id": r["id"], "kali": r["kali"], "topik": r["topik"], "hook": hook.get(r["id"]),
               "variasi": vari.get(r["id"])} for r in atas],
               "sepi": [{"id": r["id"], "kali": r["kali"], "topik": r["topik"], "hook": hook.get(r["id"])} for r in bawah]},
              open(os.path.join(DATA, "audit.json"), "w"), ensure_ascii=False, indent=1)
    return L


def belajar_sfx(rows):
    """Keputusan SFX dari data (pemilik 20 Des 2026: hasil analitik jadi keputusan tanpa persetujuan).
    Views tiap reel dibagi median subjenisnya (supaya kategori ramai tidak mendominasi). Per peran x kata cari Openverse
    dengan >= 3 reel: bobot = median rasio itu (batas 0,3-3). Sumber openverse vs earshot dibandingkan; bila earshot
    >= 1,3x lebih ramai dengan >= 4 reel per sumber, data/sfx_belajar.json menulis "openverse": false (sfx.py memakai earshot)."""
    med = {}
    for r in rows:
        med.setdefault(r["subjenis"], []).append(r["views"])
    med = {k: max(1.0, statistics.median(v)) for k, v in med.items()}
    per_q, per_s = {}, {}
    for r in rows:
        rel = r["views"] / med[r["subjenis"]]
        for p in r.get("sfx") or []:
            per_s.setdefault(p.get("sumber"), []).append(rel)
            if p.get("sumber") == "openverse":
                per_q.setdefault(p["peran"], {}).setdefault(p["q"], []).append(rel)
    out = {"bobot": {}, "n": sum(1 for r in rows if r.get("sfx"))}
    L = ["# Efek suara: belajar dari data", f"Reel dengan catatan SFX: {out['n']}."]
    for peran, d in per_q.items():
        for q, v in d.items():
            if len(v) >= 3:
                out["bobot"].setdefault(peran, {})[q] = round(min(3.0, max(0.3, statistics.median(v))), 2)
                L.append(f"- {peran} '{q}': n {len(v)}, views relatif {statistics.median(v):.2f}")
    s_ok = {k: v for k, v in per_s.items() if k and len(v) >= 4}
    if "openverse" in s_ok and "earshot" in s_ok:
        mo, me = statistics.median(s_ok["openverse"]), statistics.median(s_ok["earshot"])
        out["openverse"] = not (me >= 1.3 * mo)
        L.append(f"- sumber: openverse {mo:.2f} vs earshot {me:.2f} views relatif -> {'openverse' if out['openverse'] else 'earshot'}")
    if len(L) == 2:
        L.append("- belum cukup data (minimal 3 reel per kata cari).")
    json.dump(out, open(os.path.join(DATA, "sfx_belajar.json"), "w"), ensure_ascii=False, indent=1)
    return L


if __name__ == "__main__":
    if sys.argv[1:] == ["belajar"]:
        belajar()
    else:
        for n in sys.argv[1:]:
            print(n, json.dumps(aturan(n), ensure_ascii=False))
