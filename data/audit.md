# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 71. Skor rata-rata 20 terakhir (1-5): hook 3.95, pembawaan 4.2, materi 4.1, tampilan 3.55, kalimat 4.1, alur 4.15
Prioritas perbaikan: tampilan, hook, kalimat

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Gunakan perbandingan analogi sehari-hari yang sangat dekat dengan penonton pada 3 detik pertama untuk mempercepat pemahaman.; Gunakan tanggal atau skenario nyata masa lalu untuk membangun urgensi yang instan pada 3 detik pertama.; Pertahankan format penjelasan berbasis data matematis yang kontraintuitif seperti ini untuk menjaga retensi penonton.; Gunakan hook berupa fakta kontraintuitif atau pertanyaan provokatif yang langsung menantang asumsi umum di 3 detik pertama.
- Dijeda dari pilihan: {"struktur": ["kerangka"], "visual": ["sinema3d", "clay"]}

## Backlog visual/audio (dikerjakan riset harian)
- Pastikan seluruh teks penjelas memiliki kontras yang tinggi terhadap latar belakang dan tidak diletakkan di area bawah yang berisiko tertutup antarmuka aplikasi.
- Pastikan semua elemen kartu dan teks utama berada di dalam area aman (safe zone) agar tidak terpotong.
- Hindari transisi yang membuat dua kartu data bertumpuk, jaga kontras subteks, dan pastikan semua poin di layar ikut dibahas di narasi.
- Pastikan teks di dalam layar sinkron dengan kalimat narasi saat itu serta cek batas atas frame agar komponen antarmuka tidak terpotong.
- Pastikan teks sorotan utama pada kartu data memiliki kontras maksimal agar langsung terbaca dalam sekali tonton.
- Selalu lakukan pengecekan akhir pada layout teks untuk memastikan tidak ada elemen teks yang bertumpuk atau keluar dari area aman.
- Pastikan jarak teks subtitle memiliki ruang yang cukup dari tepi bawah layar untuk kenyamanan membaca.
- Jaga kontras teks terang di atas latar 3D gelap dan hindari transisi pudar yang membuat judul adegan baru bertumpuk dengan kartu adegan sebelumnya.
- Pastikan arah ikon, istilah pada kartu grafis, dan kemunculan poin layar sinkron tepat waktu dengan kata kunci narasi.
- Sesuaikan musik dan nada suara dengan tensi cerita; hindari musik ceria untuk topik kerugian, kepanikan pasar, atau jebakan likuiditas.

## Variasi
- struktur: 'kerangka' dipakai 11/14 reel terakhir
- visual: 'sinema3d' dipakai 11/14 reel terakhir
- kategori: 'simulasi' dipakai 10/14 reel terakhir

## QC dan skor vs views (Spearman, n=59)
- lufs: 0.09
- durasi: 0.07
- avg_watch: 0.58
- hook: 0.31
- pembawaan: 0.43
- materi: 0.37
- tampilan: 0.42
- kalimat: 0.4
- alur: 0.41

## Temuan per reel (terbaru dulu)
### 2027-01-02-a gocap_hilang [tangga] hook:3 pembawaan:3 materi:2 tampilan:3 kalimat:3 alur:3
- hook: Kalimat pembuka berupa narasi sejarah pasif ('Saham Rp50 dulu...'), kurang menyengat atau memicu rasa terancam di detik awal.
- hook: Frame pertama statis hanya menampilkan bola di angka Rp50 tanpa kontras visual yang memancing rasa penasaran.
- pembawaan: Visual tangga neon merah diulang-ulang tanpa variasi tata letak sehingga terasa monoton untuk durasi 44 detik.
- pembawaan: Tempo terasa lamban karena adegan visual berpindah sangat minim dari adegan satu ke adegan berikutnya.
- materi: Penyebutan tahun '28 September 2026' keliru faktual karena batas saham Rp1 (Papan Pemantauan Khusus) sudah diterapkan jauh sebelumnya.
- materi: Mencampuradukkan fraksi harga minimum (tick size) dengan batasan fluktuasi harian ('naik atau turun per hari').
- tampilan: Angka besar transparan di latar belakang ('Rp50', 'Rp1') memiliki kontras sangat rendah terhadap latar gelap dan sulit terbaca.
- tampilan: Frame 8 kehilangan teks subtitle di bagian bawah layar saat transisi pergantian kalimat.
- kalimat: Penyebutan 'Mulai 28 September 2026' membingungkan penonton karena menempatkan aturan yang sudah resmi berjalan sebagai masa depan.
- kalimat: Frasa 'bergeser Rp1 naik atau turun per hari' rancu antara fraksi kelipatan harga dengan batas gerak harian (auto-rejection).
- alur: Pacing narasi terlalu bertele-tele untuk naskah yang poin intinya bisa dijelaskan dalam 25 detik.
- alur: Penutup langsung memotong ke CTA berbagi tanpa rangkuman konklusif atas risiko kepemilikan saham receh.
- kalimat: Mulai 28 September 2026, batas itu dibongkar sampai ke Rp1.
- kalimat: Di bawah Rp10, saham bergeser Rp1 naik atau turun per hari.
- heuristik: terlalu padat angka (3): Mulai **28 September 2026**, batas itu **dibongkar** sampai ke **Rp1**.
- heuristik: terlalu padat angka (3): Kalau kamu pegang saham **Rp2** lalu turun **Rp1**, modalmu langsung **hilang** **50%** dalam sehari.
- heuristik: terlalu padat angka (3): Potongan **Rp1** yang sama di angka **Rp10** cuma makan **10%** saja.
### 2027-01-01-t1 truk_odol [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Pada frame 3, teks judul 'mengangkut barang yang sama' berada terlalu dekat dengan tepi atas sehingga rawan tertutup bilah status atau ikon atas Reels.
- tampilan: Pada frame 4 dan 5, grafik pembanding 'kerusakan jalan' memakai tumpukan uang kertas untuk bar '1 kali' sedangkan bar '16 kali' memakai balok merah polos, sehingga simbol visualnya kurang konsisten.
- heuristik: terlalu panjang (17 kata): Kirim ke temanmu yang tiap hari lewat jalan rusak, dia pilih **harga naik dikit** atau **jalan bolong**?
### 2027-01-01-a harga_wajar [sinema3d] hook:3 pembawaan:4 materi:4 tampilan:2 kalimat:3 alur:3
- hook: Kalimat 'Harga saham BULL sekarang Rp210, tapi pantasnya berapa?' terlalu klise untuk format bedah emiten dan belum memuat ketegangan/kontradiksi yang kuat.
- pembawaan: Musik tegang kurang selaras dengan segmen awal yang dominan paparan teknis rumus matematika modal.
- materi: Angka 'investor meminta 15%' muncul tiba-tiba tanpa landasan logika yang jelas bagi penonton.
- tampilan: Frame 8 mengalami tumpang tindih teks parah (kartu 'BULL akuisisi perusahaan UEA' bertumpuk langsung dengan teks 'jadi, BULL sekarang 6% di bawah harga wajar').
- tampilan: Diagram corong pada frame 5 tidak memiliki label nilai yang seimbang antara harga pasar dan harga wajarnya.
- kalimat: Frasa 'Karena investor meminta 15%' memunculkan asumsi gantung tanpa konteks cost of equity/ekspektasi return.
- kalimat: Kalimat 'Padahal laba sekarang sedang di puncak, yaitu 2,74 kali lipat dari kondisi normal' terlalu padat angka komparasi dalam satu napas.
- alur: Visual kartu '6% di bawah harga wajar' baru muncul di frame 8 dan 9, padahal naskah tersebut sudah selesai dibahas di adegan 4 sebelum bahasan akuisisi.
- kalimat: Karena investor meminta 15%, harganya pantas di Rp248.
- kalimat: Padahal laba sekarang sedang di puncak, yaitu 2,74 kali lipat dari kondisi normal.
- CACAT TAMPILAN BERAT
### 2027-01-01-x7 dua_saham_ihsg [sinema3d] hook:4 pembawaan:5 materi:5 tampilan:4 kalimat:4 alur:5
- hook: Kalimat pertama ('Portofoliomu merah, terus kamu mikir: wajar, IHSG aja minus 40%.') masih berupa setup, sehingga taruhan rasa penasarannya baru muncul di kalimat kedua.
- tampilan: Pada frame 5, teks '1.839 poin' dan '1.657 poin' tampak memudar dengan kontras sangat rendah di atas objek latar baru saat transisi ke adegan 'nilai di bursa, akhir 2025'.
- tampilan: Pada frame 8, teks layar sudah menampilkan kata '17,43%.', tetapi grafik silinder pembanding di sebelah kanan masih kosong dan label '20 saham rajin dividen -17,43%' baru terisi pada frame 9.
- kalimat: Kalimat 'Tambah delapan saham lagi, sepuluh saham itu menyumbang hampir separuh.' menghilangkan objek yang dirujuk ('penurunan IHSG') sehingga penonton harus menyambungkan sendiri dari adegan sebelumnya.
- kalimat: Frasa '20 saham rajin bagi dividen' terasa sedikit terpotong tanpa kata penghubung 'yang'.
- kalimat: Tambah delapan saham lagi, sepuluh saham itu menyumbang **hampir separuh**.
- kalimat: Indeks yang isinya beda, misalnya **20 saham** rajin bagi dividen, cuma turun **17,43%**.
### 2026-12-31-p2 pnbp_tambang [sinema3d] hook:4 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- hook: Kalimat pertama cukup kuat, namun frame awal pintu tertutup kurang langsung memicu rasa penasaran visual yang kuat.
- tampilan: Ada beberapa teks di bagian atas (seperti pada frame 3 dan 6) yang posisinya terlalu dekat dengan batas aman atas.
- kalimat: Padahal daftar yang kena belum keluar, dan Menteri ESDM ngaku belum baca aturannya.
### 2026-12-31-p1 pnbp_tambang [sinema3d] hook:4 pembawaan:3 materi:2 tampilan:3 kalimat:3 alur:3
- hook: Kalimat pembuka sudah memancing rasa ingin tahu dengan saham AADI anjlok 7% dan Menteri ESDM belum baca, namun frame 1 hanya menampilkan tumpukan balok statis dengan subtitel 'Saham AADI' sebelum taruhannya terasa.
- pembawaan: Topik berisiko tinggi dan bernada serius soal aturan yang menghabiskan untung bertabrakan dengan suara 'ringan' dan musik 'tenang', membuat tensi terasa datar sepanjang 68 detik.
- pembawaan: Visual 3D di akhir seperti kotak kaca pecah (frame 8) dan pusaran uang (frame 9) terlalu abstrak dan kurang memperkuat penjelasan mekanisme hitung ulang laba.
- materi: Matematika analogi gorengan tidak konsisten: setor awal Rp15 ribu dari untung Rp30 ribu (50%), tetapi saat modal diakui turun jadi Rp50 ribu (untung diakui Rp50 ribu) malah ditagih 'Rp15 ribu lagi' tanpa dasar persentase yang jelas.
- materi: Aturan yang dibahas tidak pernah dinamai (apakah pajak, royalti, atau PNBP) sehingga mekanisme pemangkasan laba AADI 16% hingga 77% dan potensi nombok PTBA terasa mengambang bagi penonton yang paham investasi.
- tampilan: Frame 6 dan 7 memiliki terlalu banyak ruang gelap kosong di bagian atas sementara batang data 16% dan 77% menumpuk kecil di bagian bawah dekat subtitel.
- tampilan: Pada frame 3 dan 4, visual menggabungkan modal dan setoran menjadi satu balok 'Modal dan setoran Rp85 ribu' yang langsung muncul saat narasi baru menyebut 'dihitung ulang', sehingga membingungkan alih-alih memperjelas angka.
- kalimat: Kalimat analogi gorengan terlalu padat dengan empat angka sekaligus dan memakai rujukan kabur seperti 'dihitung dari situ' tanpa menjelaskan tarif potongannya.
- kalimat: Frasa 'aturan ini' dan 'hitungan satu sekuritas' tidak spesifik karena jenis regulasi maupun konteks hitungannya tidak dijelaskan.
- alur: Bagian akhir melebar ke terlalu banyak isu—dari dampak ke AADI (adegan 4), PTBA 'pindah kantong' (adegan 5), hingga 'daftar belum keluar' dan 'nambah pekerja' (adegan 6)—sehingga fokus cerita pecah dan durasi memanjang ke 68 detik.
- alur: Visual 'jualan gorengan' dan balok 'Rp85 ribu' sudah tampil di frame 3 saat narasi baru memasuki kalimat 'untungnya dihitung ulang dulu' di adegan 2.
- kalimat: Contohnya jualan gorengan, laku Rp100 ribu, modal Rp70 ribu, setor Rp15 ribu, untung Rp15 ribu.
- kalimat: Jatah negara dihitung dari situ, jadi kamu ditagih Rp15 ribu lagi, dan untungmu habis.
- kalimat: Di tambang juga begitu, hitungan satu sekuritas, laba AADI bisa kepotong 16% sampai 77%.
- heuristik: terlalu padat angka (4): Contohnya jualan gorengan, laku **Rp100 ribu**, modal **Rp70 ribu**, setor **Rp15 ribu**, untung **Rp15 ribu**.
### 2026-12-31-a trading_halt [tangga] hook:2 pembawaan:3 materi:2 tampilan:3 kalimat:2 alur:3
- hook: Menggunakan tanggal masa depan (16 Oktober 2026) dengan nada lampau ('mendadak beku') membuat penonton bingung apakah ini berita hoaks atau fiksi alih-alih memicu rasa penasaran.
- hook: Frame awal hanya menampilkan teks 'TOMBOL DARURAT' dan bola 0% yang statis tanpa visual bahaya yang nyata.
- pembawaan: Visual tangga dan bola turun hampir tidak bervariasi di 9 frame, membuat durasi 43 detik terasa monoton dan lambat.
- materi: Angka circuit breaker bursa tidak akurat terhadap aturan BEI (regulasi riil memakai batas 5% untuk halt, bukan 8%).
- materi: Klaim transaksi berhenti pukul 08:58 tidak logis karena sesi reguler BEI belum aktif (pembukaan reguler pukul 09:00).
- tampilan: Frame 3 memperlihatkan teks '30 MENIT', '-6,1%', dan bola grafis saling bertumpuk sehingga visual tampak berantakan.
- tampilan: Pemenggalan subtitle di bagian bawah terlalu pendek dan menggantung (misal hanya kata 'terus' atau 'Bahkan').
- kalimat: Kata 'tombol itu' pada kalimat kedua muncul tiba-tiba tanpa rujukan subjek yang jelas di kalimat pembuka.
- kalimat: Frasa 'Makanya hari itu' memperlakukan simulasi tanggal 2026 seolah-olah rekaman peristiwa sejarah nyata.
- alur: Fondasi premis simulasi yang kabur di awal melemahkan penjelasan tahapan rem bursa yang sebenarnya sudah berurutan runtut.
- kalimat: Transaksi saham mendadak beku pada 16 Oktober 2026.
- kalimat: Pada 16 Oktober 2026, tombol itu aktif otomatis karena pasar anjlok.
- kalimat: Makanya hari itu transaksi mendadak berhenti pukul 08:58.
### 2026-12-30-x6 pajak_undian [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:5 kalimat:5 alur:5
### 2026-12-30-a harga_wajar [sinema3d] hook:3 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:3
- hook: Kalimat pembuka 'Saham ADRO sekarang Rp2.370. Tapi pantasnya berapa?' terlalu datar dan generik, belum memunculkan ketegangan atau anomali yang bikin penonton berhenti menggulir.
- hook: Frame 1 hanya menampilkan harga Rp2.370 dengan kaca pembesar tanpa kontras atau petunjuk selisih nilai yang memancing rasa penasaran.
- pembawaan: Musik latar bertipe 'tegang' kurang menyatu dengan gaya naskah yang lugas seperti tutorial berhitung rumus modal dan laba.
- pembawaan: Transisi antaradegan pada frame 7 berjalan terlalu lambat sehingga elemen kartu lama bertabrakan dengan visual pusaran uang adegan dividen.
- materi: Materi lebih banyak berisi kalkulasi valuasi standar tanpa menjelaskan fakta berlawanan intuisi atau penyebab pasar menghargai ADRO 29% di bawah nilai wajarnya.
- materi: Hubungan antara laba 17%, target investor 15%, dan modal Rp3.222 untuk menghasilkan Rp3.856 melompati mekanisme hitungannya sehingga penonton bisa bingung.
- tampilan: Pada frame 7 terjadi tumpang tindih berat antara kartu '2 Uang masuk nyata kas dari usaha 0,9 kali laba bersih' yang memudar dengan judul baru 'Bagikan dividen Rp 223,3' dan pusaran uang.
- tampilan: Label 'Rp3.327.' di frame 5 memakai warna hijau gelap di atas latar gelap sehingga kontrasnya rendah, serta pemenggalan 'Rp' dan '223,3' terpisah baris di frame 7-8.
- kalimat: Kalimat 'Hitungan itu wajar karena laba tercatat 0,76 kali dari biasanya' rancu karena laba yang lebih rendah dari biasanya justru bukan alasan yang memperkuat angka valuasi tinggi.
- kalimat: Teks layar di frame 6 bertuliskan 'sekitar biasanya, 0,76 kali laba normal' yang terasa janggal secara tata bahasa.
- alur: Adegan kabar dividen interim Rp223,3 muncul mendadak setelah pembahasan kualitas laba tanpa dijelaskan kaitannya terhadap penurunan harga saham atau valuasi.
- alur: Penutup terasa terlalu panjang (durasi 83,67 detik) dan dipecah oleh dua ajakan berturut-turut di akhir ('tulis di komen!' lalu 'Buka valu.id').
- kalimat: Hitungan itu wajar karena laba tercatat 0,76 kali dari biasanya.
- kalimat: Karena investor biasanya meminta minimal 15%, harganya pantas di Rp3.856.
- kalimat: Ditambah uang masuk nyata dari usaha mencapai 0,9 kali laba bersih.
- CACAT TAMPILAN BERAT
### 2026-12-29-x5 naik_gaji_ter [sinema3d] hook:4 pembawaan:4 materi:5 tampilan:3 kalimat:3 alur:4
- hook: Kalimat pembuka tentang gaji naik Rp100.000 tetapi bersihnya turun Rp30.000 sangat memancing rasa penasaran, namun teks judul atas di frame 1-2 hanya terbaca "gaji naik Rp100.000, bersihnya" tanpa lanjutan penurunan Rp30.000.
- pembawaan: Gaya visual 3D, nada serius, tempo 1,12, serta musik dan efek suara minimal sudah serasi, hanya kartu penutup di frame 8-9 terlihat agak polos dan statis dibanding adegan sebelumnya.
- tampilan: Teks judul di frame 1-2 ("gaji naik Rp100.000, bersihnya") terpotong maknanya, sementara ujung batang grafik di frame 2 menyentuh tepi kanan layar.
- tampilan: Label "Lewat Rp12,5 juta 5% dari semuanya" di frame 6 dan "Gaji setahun nambah Rp1.200.000" di frame 7 menempel terlalu dekat ke tepi kiri-kanan area aman.
- kalimat: Tambahan pajak Rp180.000 dari kenaikan gaji Rp1.200.000 (15%) muncul tanpa menjelaskan perubahan acuan dari tarif bulanan 4%-5% ke tarif progresif tahunan.
- kalimat: Frasa "Seratus ribu tadi tetap jadi Rp1.020.000 setahun" kurang lugas karena menyamakan nominal bulanan langsung dengan hasil bersih tahunan.
- alur: Pergantian visual mendahului narasi: frame 7 sudah menampilkan angka Rp1.200.000 dan Rp180.000 saat narasi masih di "dan tarif tinggi", lalu frame 8 sudah memunculkan Rp1.020.000 saat narasi masih menyebut "pajaknya cuma".
- kalimat: Di situ kantor ngitung ulang pajak setahun, dan tarif tinggi cuma kena **bagian yang lewat batas**.
- kalimat: Setahun gajinya nambah **Rp1.200.000**, pajaknya cuma nambah **Rp180.000**.
- kalimat: Seratus ribu tadi tetap jadi **Rp1.020.000** setahun, ruginya cuma di slip bulanan.
- heuristik: terlalu padat angka (3): Lewat dikit dari **Rp12,5 juta**, semua gajinya kena **5%**, bukan **4%** lagi.
### 2026-12-29-a fraksi_harga [tangga] hook:3 pembawaan:4 materi:4 tampilan:3 kalimat:4 alur:4
- hook: Kalimat pembuka 'Kamu tahu saham Rp2.000?' kurang memberikan taruhan atau rasa penasaran yang kuat bagi audiens yang sudah paham dasar investasi.
- tampilan: Ada elemen teks latar belakang yang bertumpuk dengan visual angka (misal pada frame 'Rp1.990' di belakang teks 'Kamu tahu saham'), membuat pembacaan agak terganggu.
- tampilan: Beberapa frame terasa kosong secara visual dan monoton dalam penggunaan warna gelap.
- kalimat: Kamu tahu saham **Rp2.000**?
### 2026-12-28-x4 bunga_lps [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Teks pada frame terakhir tampak sedikit mepet dengan batas bawah sehingga kurang nyaman dibaca.
### 2026-12-27-c1 jatuh_80 [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Badge keterangan di atas bar merah pada frame 7 memiliki kontras sangat rendah (teks abu-abu/putih di atas awan terang) sehingga sulit terbaca dibanding badge hitam di bar hijau.
### 2026-12-27-v1 juara_judol [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Ada beberapa teks di bagian bawah yang agak terlalu dekat dengan batas aman layar.
- tampilan: Visual ilustrasi kerumunan pada adegan perbandingan proporsi agak kecil dan kurang tajam.
### 2026-12-27-a gocap_hilang [tangga] hook:5 pembawaan:5 materi:5 tampilan:5 kalimat:5 alur:5
- heuristik: terlalu padat angka (3): Kalau kamu punya saham **Rp2**, turun **Rp1** langsung amblas **50%** sehari.
- heuristik: terlalu padat angka (3): Modal minimal **1 lot** sekarang cuma **Rp100**, dulu **Rp5.000**.
