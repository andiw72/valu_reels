# Daftar inovasi valu_reels

Tiap baris satu inovasi yang dipasang (tanggal, jenis, nama, tempat, status). Riset harian WAJIB menambah minimal satu baris tiap run
(lihat docs/riset-harian.md "Inovasi tanpa henti"). Status: dipasang -> diuji (QA lolos) -> tayang -> dinilai (views vs median subjenis).

| Tanggal | Jenis | Nama | Tempat | Status |
|---|---|---|---|---|
| 2026-12-17 | dunia gerak | kasta (koin melebur naik kasta) | remotion/src/tier.tsx | tayang |
| 2026-12-20 | gaya visual | 3D nyata (kamera setinggi mata) | remotion/src/clay.tsx | diuji |
| 2026-12-20 | gaya visual | ponsel, terminal (2D) | remotion/src/gaya2d.tsx | diuji |
| 2026-12-20 | kategori | aturan_main / subjenis aturan_bursa | pipeline/aturan_main.py | diuji |
| 2026-12-20 | format | seri bersambung | pipeline/seri.py | dipasang |
| 2026-12-20 | dunia gerak | tangga (lantai pecah, rem darurat, tangga melebar) | remotion/src/tangga.tsx | diuji |
| 2026-12-20 | dunia gerak | wadah (bocor pajak, uap inflasi) | remotion/src/dunia.tsx | dipasang |
| 2026-12-20 | dunia gerak | tumpuk (balok harian menabrak plafon) | remotion/src/dunia.tsx | dipasang |
| 2026-12-20 | variasi | papan angka, belokan, caption | pipeline/variasi.py | dipasang |
| 2026-12-20 | jadwal | 3 reel Selasa/Kamis/Sabtu | pipeline/detak.py | dipasang |
| 2026-12-21 | dunia gerak | lomba (dua jalur saldo berpacu per tahun, celah di garis finis): urutan_return, biaya_kecil | remotion/src/dunia.tsx, pipeline/dunia.py | diuji (QA lolos) |
| 2026-12-27 | dimensi variasi (inovasi Minggu) | `tebak` [0,1]: ~1,3 dtk sebelum titik tekan terdekat 55% durasi (momen hening suara.mix) isi layar disamarkan (blur 14 px, redup 35%) dan pil "Tebak dulu" dengan tiga titik terisi bergantian; layar jelas lagi tepat saat angka diucapkan. Tanpa angka pengecoh. Dasar: efek generasi (Slamecka & Graf 1978; Potts & Shanks 2014), ide antrean "kuis tebak angka" | pipeline/variasi.py, remotion/src/kit.tsx (TebakDulu, tebakJendela, tebakSamar), Reel.tsx, produksi.py | diuji (uji-reel 51999999318 QA lolos; jendela kini hanya di angka yang baru pertama disebut) |
| 2026-12-27 | lapisan 3D | `undakan`: debu kecil saat bola mendarat (10 butir menyebar rendah, pudar 0,6 dtk); label anak tangga dinaikkan supaya tidak menutupi bola yang mendarat | remotion/src/data3d.tsx | dipasang (still lokal 4 frame) |
| 2026-12-27 | topik daging_pajak | `pajak_marketplace`: omzet sama Rp20 juta/bulan, potongan Rp100.000 vs Rp0; surat pernyataan omzet wajib dikirim lagi tiap awal tahun pajak (PMK 37/2025 Pasal 6 ayat 5a). Alur `dua_orang` (pertama kali) | pipeline/daging.py, aturan.py, detak.ANTREAN x3 | diuji (uji-naskah lulus 8/10, uji-reel QA lolos 60 dtk) |
| 2026-12-27 | calon gaya dasar (tantangan Minggu) | "cetak terang": duotone krem-navy dengan satu aksen oranye, latar terang seperti risograf koran; kebalikan arah gelap sinematik. Mock dari still undakan (olah gambar, belum di kode) | data/calon/2026-12-27-cetak-terang.jpg | calon, keputusan pemilik |

## Ide antrean (ambil dari sini, coret bila dipasang; tambah ide baru dari riset)
- Dunia: timbangan (harga vs nilai, PER), jam pasir (waktu dan bunga majemuk), bola salju (majemuk/DCA), domino (rantai makro:
  BI rate -> bunga kredit -> cicilan), balon (gelembung valuasi meletus), ember berlubang
  (biaya kecil reksa dana), peta panas sektor (IHSG per sektor), antrean bid/offer (order book), magnet (dana asing masuk/keluar).
- Kategori/subjenis: istilah bursa 30 detik, kalender emiten (RUPS, cum date dividen), mitos vs data, "kalau dulu" (simulasi historis
  bersumber), ~~pajak investasi~~ (dipasang 22 Des: daging_pajak), perbandingan negara (bunga, IHSG vs indeks lain), kasus nyata yang sudah inkrah.
- Visual: kertas guntingan (stop motion), ~~papan tulis kapur~~ (dipasang 23 Des: kapur), peta Indonesia, infografis tipografi penuh, layar split dua kemungkinan.
- Format: carousel IG (bila data mendukung), seri harian 5 hari, jawab komentar jadi reel, kuis tebak angka sebelum jawaban.
- Dunia lomba lanjutan: rata_rata_semu (jalur rata-rata vs saldo nyata), mulai_umur (start telat), dua instrumen setahun dari data Yahoo.
- Kategori: pajak kreator afiliasi PPh 22 0,5% mulai 1 Jan 2027, dikecualikan bila komisi setahun <= Rp500 juta dengan surat pernyataan (PMK 37/2025; Warta Ekonomi 18 Des 2026, cek dokumen PMK sebelum dipakai).
| 2026-12-22 | subjenis | daging_pajak (pajak investasi berlawanan intuisi): pajak_jual_rugi, pajak_reksadana, pajak_dividen dipindah ke sini; separuh reel struktur mitos_fakta | pipeline/daging.py, pipeline/aturan.py, pipeline/topik.py, detak.ANTREAN d8 | dipasang |
- Lanjutan daging_pajak: ~~kripto PPh 22 0,21% vs 1%~~ (dipasang 24 Des: pajak_kripto); kupon SBN 10% vs deposito 20% sebagai dunia `wadah` (dua wadah bocor beda lubang); emas batangan PPh 22 (cek PMK 48/2023/51/2025).
| 2026-12-23 | gaya visual | 2D `kapur` (papan tulis kapur berbingkai kayu, tiap kalimat ditulis kiri-ke-kanan, baris terakhir digaris bawahi; pengganti blueprint): daging_matematika, daging_aturan, tokoh_publik, instrumen_volatil | remotion/src/gaya2d.tsx, pipeline/aturan.py | diuji (QA lolos, run 51151817830) |
- Lanjutan kapur: angka ditulis dulu lalu dicoret dan diganti angka hasil (cocok volatility_drag, rata_rata_semu); debu kapur saat garis bawah.
| 2026-12-24 | gerak panggung | `pungut` (ikon lewat palang berkali-kali, tiap lewat satu koin terpotong jatuh ke tumpukan, bunyi tuk per potongan): biaya/pajak per transaksi | remotion/src/panggung.tsx, pipeline/panggung.py | dipasang (still lokal dicek) |
| 2026-12-24 | topik daging_pajak | pajak_kripto (PPh 22 final 0,21% dari nilai tiap jual, 1% lewat platform luar negeri; PMK 50/2025) | pipeline/daging.py, pipeline/aturan.py | dipasang, uji-naskah dipicu |
| 2026-12-25 | subjenis | `aturan_sebab` (kategori aturan_main): aturan bursa yang baru diputuskan, berkerangka (penjelasan + naskah tetap) dengan sinema 3D, bukan dunia tangga. Pertama: `ara_arb_2027` (ARA 25% lawan ARB 7%, Kep-00186/BEI/12-2026), alur `tebakan` (belum pernah dipakai) | pipeline/aturan_main.py, pipeline/aturan.py | dipasang, still lokal dicek, uji dipicu |
| 2026-12-25 | bentuk 3D | `undakan`: anak tangga setinggi sisa nilai per baris (hari/tahap), bola mundur sedikit lalu melompat turun satu anak tangga per baris, garis batas merah di tepi tiap anak tangga, bunyi tuk saat mendarat. Dipilih otomatis untuk 3-5 baris berlabel hari/tahap | remotion/src/data3d.tsx, pipeline/sinema3d.py | dipasang (still lokal 6 frame) |
- Lanjutan aturan_sebab: ARA 35% untuk Rp15-Rp200 lawan 20% di atas Rp5.000 (saham murah boleh naik lebih jauh); evaluasi BEI 30 Juni 2027 (topik ulang bila aturan berubah).
- Lanjutan undakan: label anak tangga awal (harga acuan) bila angkanya diucapkan; debu kecil saat bola mendarat.
| 2026-12-26 | ruang 3D (inovasi Sabtu, gaya visual) | `pelabuhan`: dermaga malam, tumpukan kontainer kusam, derek gantri yang kaitnya masih berayun lalu mereda, air gelap dengan pantulan lampu natrium bergoyang, lampu merah berkedip; dipilih untuk kurs, ekspor-impor, dana asing (menjawab jenuh visual sinema3d 40% dengan ruang baru) | remotion/src/data3d.tsx, pipeline/sinema3d.py | dipasang (still lokal 4 frame, uji-reel asing_jual) |
| 2026-12-26 | topik daging_mat | `asing_jual`: net sell asing Rp106 T dari sisi pembeli (alur `sisi_lain`, pertama kali), bentuk potong 1.601 = 1.496 + 106 | pipeline/daging.py, detak.ANTREAN x2 | dipasang, uji-naskah + uji-reel |
- Lanjutan pelabuhan: kapal kontainer lewat di latar saat adegan arus uang; kabut laut tipis bergerak; kontainer diangkat derek saat angka berpindah.
- Lanjutan tebak: hitung mundur bunyi tik pelan di jendela tebak (suara.mix); jendela kedua untuk reel > 50 dtk bila data mendukung.
| 2026-12-28 | topik daging_aturan (aturan boom: satu naskah kuat) | `bunga_lps`: bunga di atas TBP LPS melepas jaminan seluruh simpanan; alur `tabrakan`; tanda bahan baru `angka_pasti` (batas resmi tidak dibulatkan) | pipeline/daging.py, pipeline/angka.py, pipeline/aturan.py, detak.ANTREAN x4 | lulus uji-naskah (meja 8,88) |
- Lanjutan bunga_lps: TBP periode Februari 2027 (cek lps.go.id akhir Januari); valas 2% untuk deposito dolar; BPR syariah (bagi hasil) memakai batas yang sama.
- Inovasi Senin (dunia gerak) tidak dikerjakan run ini: aturan boom mendahulukan satu naskah yang lulus.
| 2026-12-29 | subjenis (Selasa) | `daging_gaji` (kategori simulasi): mekanisme baris slip gaji karyawan (PPh 21 TER, iuran), aturan naskah dan pembawaan sendiri, judul 2D "Slip gaji". Pertama: `naik_gaji_ter` (naik gaji Rp100.000, bersih bulanan turun Rp30.000, setahun tetap +Rp1.020.000), alur `jejak_uang`; `pph21_desember` ditolak meja dua kali (temuan sudah ramai) | pipeline/aturan.py, pipeline/daging.py | dipasang, uji-naskah |
- Lanjutan daging_gaji: iuran JHT/JP di slip (berapa yang dibayar kantor vs kamu, sumber PP BPJS); resign sebelum Desember (masa pajak terakhir di bulan berhenti, cek PMK 168/2023); PPh 21 DTP 2027 bila aturannya terbit.
| 2026-12-30 | bentuk 3D (Rabu, gaya visual/animasi) | `iris`: dua balok sama besar (`data.utuh`), pisau datar menyapu lalu memotong lapisan atas setebal nilai/utuh, lapisan meluncur keluar lalu jatuh ke depan; label di atas sisa balok; bunyi retak saat dipotong, tuk saat mendarat. Dipilih otomatis untuk banding 2 baris yang membawa `utuh` (potongan pajak/biaya dari jumlah yang sama) | remotion/src/data3d.tsx, pipeline/sinema3d.py | dipasang (still lokal 6 frame, Chromium Playwright) |
| 2026-12-30 | topik daging_pajak | `pajak_undian`: hadiah Rp20 juta dari undian dipotong 25% (Rp5.000.000, final, sebelum diserahkan) lawan lomba 5% (Rp1.000.000); alur `jejak_uang` (paling lama tidak dipakai) | pipeline/daging.py, pipeline/aturan.py | uji-naskah dipicu |
- Lanjutan iris: tiga balok (undian, lomba, gaji) bila datanya ada; serpih kecil terlempar saat pisau keluar.
- Lanjutan daging_pajak: hadiah undian di atas Rp60 juta tetap 25% sementara lomba naik ke 15% (selisih menyempit), cek contoh resmi PMK 168/2023.
| 2026-12-31 | bentuk 3D (Kamis, dunia gerak di sinema 3D) | `pasir`: dua jam pasir berkapasitas sama (`data.penuh`, bawaan 60 menit), pasir setinggi nilai/penuh mengalir ke bawah saat barisnya diucapkan, sorot hangat ke yang terberat, bunyi tuk saat mulai mengalir. Dipilih otomatis untuk banding 2 baris dengan `satuan: menit` (harga diukur dengan menit kerja); pembuka `jam_pasir` dihindari di reel yang sama | remotion/src/data3d.tsx, pipeline/sinema3d.py | dipasang (still lokal 4 frame) |
| 2026-12-31 | topik dulu_sekarang (subjenis pertama terisi) | `tarif_transjakarta`: Rp3.500 jadi Rp5.000 (naik 43%), tetapi 51 menit kerja UMP 2005 lawan 8,5 menit 2027; alur akhir `tabrakan` (8 versi) | pipeline/daging.py, pipeline/aturan.py | belum lulus meja (terbaik 7,62; syarat temuan gagal), tidak masuk antrean |
| 2027-01-01 | subjenis baru (Jumat): `daging_indeks` | isi dan cara hitung indeks (bobot nilai saham free float, konsentrasi, pembanding antarindeks). Topik pertama `dua_saham_ihsg`: IHSG 2026 -3.495,45 poin, DSSA+BREN 595,73 poin (17%), 10 saham 47,40%; alur `mundur` (tidak dipakai di 10 reel terakhir); bentuk iris, potong, menara, timbangan (tanpa `rebah` yang jenuh) | pipeline/daging.py, pipeline/aturan.py | uji-naskah berjalan |
- Lanjutan pasir: harga lain dalam menit kerja UMP (KRL, bensin per liter, beras per kg) bila dua angka resminya ada; butir pasir jatuh terlihat satu-satu di leher kaca.
- Lanjutan dulu_sekarang: tarif KRL Rp3.000 sejak 2016 lawan UMP; garis kemiskinan per rumah tangga lawan per orang (angka_viral, BPS).
- Lanjutan daging_indeks: saham HSC dikeluarkan dari IHSG (Peng-00201/BEI.POP/10-2026) dan efeknya ke bobot; cap 9% per saham; LQ45 lawan IDX30 (2026: -35,94% lawan -29,53%) padahal isinya mirip.
| 2027-01-02 | bentuk 3D (Sabtu, gaya visual/animasi) | `bagi`: satu lempeng (baris 0, jumlah bersama) dipotong pisau di tiap batas menjadi `data.bagi` bagian sama lebar (pecahan boleh, potongan sisa abu-abu), lempeng mengendap sedikit lalu potongan melompat berpisah dan bergoyang saat mendarat, sorot hangat ke potongan pertama; label jumlah lalu label jatah satu. Bunyi retak per pisau, tuk saat mendarat. Dipilih otomatis untuk banding 2 baris yang membawa `bagi` (menjawab jenuh bentuk `pusaran`) | remotion/src/data3d.tsx, pipeline/sinema3d.py | dipasang (still lokal 6 frame, Chromium Playwright), uji-reel garis_miskin |
| 2027-01-02 | topik angka_viral | `garis_miskin`: Rp22 ribu sehari = garis BPS per kepala (Rp669.235 Maret 2026); dikali 4,62 orang = Rp3,09 juta per rumah tangga miskin, di atas UMP 2027 di tujuh provinsi | pipeline/daging.py, pipeline/aturan.py | uji-naskah (lihat docs/log.md) |
- Lanjutan bagi: bonus/THR dibagi jumlah hari kerja; dividen total dibagi jumlah lembar (laba per saham); angka APBN per penduduk.
- Lanjutan garis_miskin: garis per provinsi lawan UMP provinsi yang sama (lebih adil daripada garis nasional); garis Bank Dunia (PPP) lawan BPS, beda sumber beda persentase.
