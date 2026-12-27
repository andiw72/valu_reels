# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 54. Skor rata-rata 20 terakhir (1-5): hook 3.55, pembawaan 3.8, materi 3.8, tampilan 3.35, kalimat 3.9, alur 3.85
Prioritas perbaikan: tampilan, hook, pembawaan

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Gunakan perbandingan yang lebih membumi untuk angka valuasi ekstrem agar langsung masuk akal di 3 detik pertama.; Gunakan perbandingan analogi sehari-hari yang sangat dekat dengan penonton pada 3 detik pertama untuk mempercepat pemahaman.; Gunakan tanggal atau skenario nyata masa lalu untuk membangun urgensi yang instan pada 3 detik pertama.
- Dijeda dari pilihan: {"struktur": ["kerangka"], "pembuka": ["angka"], "penutup": ["tanya"], "visual": ["clay"]}

## Backlog visual/audio (dikerjakan riset harian)
- Hindari menempatkan teks penting atau footnote terlalu dekat dengan tepi bawah layar agar aman dari UI Reels.
- Pastikan pemenggalan teks per frame berdiri sebagai satu kesatuan frasa yang utuh agar mudah dibaca sekilas tanpa terpotong aneh.
- Hindari pengulangan frame atau teks yang sama persis di akhir video agar tetap memberikan nilai tambah.
- Hindari menampilkan kartu grafis angka yang sama di beberapa frame berurutan agar alur visual terasa terus bergerak maju.
- Pastikan posisi teks subtitle selalu berada di area aman (safe zone) dan kontras dengan latar belakang agar tidak terpotong.
- Tampilkan grafik data pasar atau visualisasi perbandingan alih-alih mempertahankan latar karakter statis sepanjang video.
- Pastikan frame pertama memuat teks hook/headline utama di area atas yang langsung terbaca saat video mulai berputar.
- Isi ruang visual utama di detik pertama dengan grafis data atau perbandingan kontras agar frame awal tidak tampak kosong.
- Pastikan tidak ada teks latar transparan yang bertumpuk dengan teks utama agar tetap bersih dibaca.
- Gunakan visualisasi data progresif yang konsisten untuk memperjelas konsep matematika keuangan yang kompleks.

## Variasi
- struktur: 'kerangka' dipakai 7/14 reel terakhir
- pembuka: 'angka' dipakai 4/8 reel terakhir
- penutup: 'tanya' dipakai 4/8 reel terakhir

## QC dan skor vs views (Spearman, n=45)
- lufs: 0.04
- durasi: -0.06
- avg_watch: 0.55
- hook: 0.25
- pembawaan: 0.39
- materi: 0.31
- tampilan: 0.46
- kalimat: 0.39
- alur: 0.4

## Temuan per reel (terbaru dulu)
### 2026-12-25-a1 ara_arb_2027 [sinema3d] hook:3 pembawaan:2 materi:3 tampilan:3 kalimat:4 alur:3
- hook: Frame 1 dan kalimat "Menurutmu, hari ini harganya bisa jatuh sampai mana?" terasa terlalu datar bagi penonton yang sudah paham investasi karena belum memunculkan paradoks aturan 2027 atau risiko terjebak.
- hook: Taruhan di 3 detik pertama lemah karena belum menyinggung sisi menyakitkan dari kepanikan pasar seperti tidak bisa keluar dari posisi.
- pembawaan: Musik "ceria" dan nada "hangat" bertabrakan dengan topik kepanikan jual, rugi lebih dari 30%, dan visual panah merah turun.
- pembawaan: Metafora visual timbangan emas di frame 3-4 memberi kesan keseimbangan, bukan batas lantai harga atau penolakan sistem.
- materi: Fakta berlawanan intuisi tentang asimetri aturan 2027 (turun maksimal 7% tapi naik boleh 25%) yang ada di caption justru tidak dibahas di naskah.
- materi: Bagi penonton paham dasar investasi, informasi bahwa ARB berturut-turut membuat rugi majemuk dan harus antre jual terasa masih terlalu mendasar.
- tampilan: Area sepertiga bawah di hampir seluruh 9 frame tampak gelap dan kosong di sekitar takarir yang hanya muncul satu-dua kata.
- tampilan: Frame 3 dan 4 memakai adegan timbangan statis yang kurang menggambarkan mekanisme "ditolak sistem" pada kalimatnya.
- kalimat: Kalimat pada adegan 3 mengulang kata "turun" dan "turunnya" secara berdekatan sehingga terasa kurang ringkas.
- kalimat: Label grafik pada frame 6-7 langsung membulatkan angka ke "-20%" dan "-30%" tanpa tanda perkiraan meski narasi menyebut "hampir 20%" dan "lebih dari 30%".
- alur: Urutan adegan 3 dan 4 agak terbalik secara sebab-akibat: mekanisme antrean penjual (adegan 4) seharusnya menjelaskan mengapa penurunan berlanjut ke hari ke-3 dan ke-5 (adegan 3).
- alur: Durasi 51,88 detik terlalu panjang untuk satu konsep sederhana, dan penutup langsung melempar tanya ke komentar tanpa merangkum jawaban atas pertanyaan hook di awal.
- kalimat: Menurutmu, hari ini harganya bisa jatuh sampai mana?
- kalimat: Besok batasnya dihitung dari harga kemarin yang sudah turun, jadi turunnya bertumpuk.
- kalimat: Batas ini melindungi atau malah bikin terjebak? Tulis di komen.
- heuristik: terlalu padat angka (4): Mulai **1 Januari 2027**, sehari paling jauh turun **7%**, jadi **Rp930**.
### 2026-12-26-a berita_makro [rekaman] hook:2 pembawaan:3 materi:2 tampilan:3 kalimat:3 alur:2
- hook: Kalimat pertama 'Kamu tahu harga Solar masih Rp6.800 per liter?' menanyakan fakta umum yang sudah diketahui penonton sehingga tidak memicu rasa penasaran.
- hook: Frame pembuka hanya menampilkan kartu harga dan panah merah tanpa ada taruhan atau konflik finansial yang menghentikan guliran.
- pembawaan: Suara berkarakter ringan berbenturan dengan pilihan musik tegang serta visual gudang gelap dan panah merah besar.
- pembawaan: Ikon panah merah mengarah ke bawah dipakai baik saat membahas subsidi penahan harga maupun saat membahas mahalnya Pertamax Rp16.000.
- materi: Tiga adegan awal hanya mendaftar harga dasar Solar, Pertalite, dan Pertamax tanpa wawasan baru atau fakta berlawanan intuisi untuk audiens paham investasi.
- materi: Hubungan antara BI-Rate 6% dan tekanan biaya energi tidak dijelaskan mekanismenya, begitu pula dampak fiskal atau beban biaya akibat selisih harga.
- tampilan: Kata 'per' pada takarir 'Rp18.400 per' di frame ke-6 berwarna abu-abu gelap dengan kontras rendah terhadap latar gelap.
- tampilan: Layar frame ke-6 baru menampilkan poin '1 BI-Rate 6%' saat narasi sudah menyebut 'Rp18.400', dan frame ke-8 menulis 'Operator' sementara narasi menyebut 'Pemerintah'.
- kalimat: Frasa 'makin menekan biaya energi' pada konteks BI-Rate membingungkan karena 'menekan biaya' lazimnya berarti menurunkan biaya, bukan membebani.
- kalimat: Rujukan 'selisih harga ini' di adegan kelima kabur karena sebelumnya membahas pembengkakan biaya operasional sekaligus harga energi dunia.
- alur: Transisi dari daftar harga BBM (adegan 1-3) ke kurs dan BI-Rate (adegan 4) terasa melompat tanpa jembatan sebab-akibat yang mulus.
- alur: Penutup 'Bagaimana kamu mengatur anggaran BBM bulan ini, tulis di komen?' hanya memancing interaksi generik tanpa menjawab taruhan makro atau menutup alur secara utuh.
- kalimat: Kenaikan **BI-Rate** ke 6% juga makin menekan biaya energi.
- kalimat: Harga energi dunia yang tinggi memicu **selisih** harga ini.
- kalimat: Bagaimana kamu mengatur anggaran BBM bulan ini, tulis di **komen**?
### 2026-12-24-d6c jebakan_dividen [sinema3d] hook:4 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- hook: Kalimat pertama cukup menarik perhatian, namun visual 3D panah hijau kurang langsung menaikkan rasa penasaran penonton tingkat lanjut.
- tampilan: Beberapa teks di bagian bawah agak terlalu dekat dengan batas aman layar sehingga rentan tertutup antarmuka platform.
### 2026-12-25-a harga_wajar [sinema3d] hook:3 pembawaan:4 materi:3 tampilan:3 kalimat:3 alur:3
- hook: Kalimat pembuka 'Tapi hitungan harga wajarnya berapa?' di adegan 1 terlalu datar dan kurang memunculkan taruhan atau kontradiksi untuk menghentikan guliran.
- hook: Visual frame 1 dengan panah merah turun sudah cukup jelas, tetapi tidak dipasangkan dengan ketegangan yang membuat penonton penasaran apakah harga Rp3.950 ini diskon atau jebakan.
- pembawaan: Musik 'tenang' dan efek suara yang hanya berupa whoosh lembut serta click di durasi 73,58 detik membuat ritme terasa datar tanpa penekanan saat masuk ke angka puncak atau belokan.
- materi: Adegan 5 bertanya 'Kenapa bisa di bawah hitungan?' namun justru menjawab dengan 'laba stabil dan dividen Rp495', yang merupakan alasan harga seharusnya tinggi, bukan penjelasan penyebab harga pasar terdiskon.
- materi: Adegan 6 hanya menempelkan kabar 'pembagi dividen akhir tahun' tanpa menjelaskan dampaknya terhadap hitungan valuasi yang sudah dibangun.
- tampilan: Pada frame 8, teks biru tua 'Mandiri bagikan dividen akhir tahun' di atas latar brankas gelap memiliki kontras rendah sehingga agak sulit terbaca sekilas.
- tampilan: Pada frame 5 (transisi) judul 'harga dan hitungannya' bertumpuk dengan kartu 'CARA 2: UANG YANG BISA DIBAGIKAN', dan pada frame 7 teks isi poin 1-2 ('laba stabil', 'Rp495 per saham setahun') berukuran terlalu kecil.
- kalimat: Frasa 'Karena pemilik minta 15%' di adegan 2 membingungkan karena mengesankan pemilik perusahaan meminta setoran, padahal maksudnya tingkat imbal hasil wajar yang diminta investor.
- kalimat: Istilah 'dikurangi modal kredit' pada adegan 3 terasa kabur dan teknis tanpa penjelasan singkat bagaimana pos itu mengurangi uang yang bisa dibagikan.
- alur: Alur penyelidikan terputus di tengah: adegan 5 menanyakan penyebab diskon tetapi tidak terjawab, lalu adegan 6 melompat ke kabar dividen akhir tahun yang kurang terhubung ke kesimpulan 'kelanjutan laba' di adegan 7.
- alur: Penutup terasa panjang karena ada dua CTA terpisah di akhir (adegan 8 ajakan komentar dan adegan 9 ajakan ke valu.id) dalam video berdurasi 73,58 detik.
- kalimat: Karena pemilik minta 15%, harganya pantas di Rp4.457.
- kalimat: Hasilnya sekitar Rp5.131 per saham setelah dikurangi modal kredit.
- kalimat: Kabar terbarunya, Bank Mandiri masuk daftar pembagi dividen akhir tahun.
### 2026-12-24-x1 investor_rugi [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Pada frame pertama, terdapat teks latar belakang tabel angka yang agak bertumpuk dengan teks utama "Reksa dana ini", sedikit mengganggu kenyamanan baca sekilas.
- heuristik: terlalu padat angka (3): Bayangkan kamu punya **Rp10.000.000**, naik 80%, untungnya **Rp8.000.000**.
- heuristik: terlalu padat angka (3): Karena percaya diri, kamu tambah **Rp100.000.000**. Lalu turun 48%, hilang sekitar **Rp57.000.000**.
### 2026-12-24-a trading_halt [tangga] hook:4 pembawaan:4 materi:5 tampilan:4 kalimat:5 alur:5
- hook: Tanggal 16 Oktober 2026 di masa depan sedikit membingungkan sebagai hook, sebaiknya gunakan kejadian masa lalu atau pertanyaan yang lebih tajam.
- pembawaan: Transisi visual antar frame terasa agak monoton karena hanya mengandalkan pergerakan objek tangga yang serupa.
- tampilan: Teks subtitle di bagian bawah terkadang terlalu rapat dengan batas aman bawah layar.
- heuristik: terlalu padat angka (3): Lebih dari **15 persen** berhenti **30 menit lagi**, lalu lebih dari **20 persen** terkena **suspensi**.
### 2026-12-24-d8b pajak_jual_rugi [panggung] hook:5 pembawaan:4 materi:5 tampilan:2 kalimat:4 alur:5
- pembawaan: Musik latar tegang mendukung suasana, namun variasi visual statis pada beberapa frame membuat dinamika kurang maksimal.
- tampilan: Terjadi tumpang tindih teks yang cukup parah pada frame akhir di bagian bawah (kata 'untung' menimpa kotak dan teks 'dasarnya tetap').
- tampilan: Terdapat teks terpotong atau penempatan elemen teks yang terlalu dekat dengan batas bawah frame sehingga mengganggu kenyamanan membaca.
- kalimat: Penggunaan kata sambung 'lalu' yang berdiri sendiri di frame ketiga terasa menggantung dan kurang efektif secara visual.
- kalimat: Kamu kira pajak saham dihitung dari apa, tulis di komen.
- heuristik: terlalu padat angka (4): Kamu beli **Rp10.000.000**, lalu **jual** **Rp8.000.000** dan **rugi** **Rp2.000.000**, tapi tetap **dipotong** **Rp8.000**.
- heuristik: terlalu padat angka (3): Kalau kamu **jual** **Rp12.000.000** dan **untung** **Rp2.000.000**, potongannya cuma **Rp12.000**.
- CACAT TAMPILAN BERAT
### 2026-12-23-a harga_wajar [clay] hook:4 pembawaan:4 materi:5 tampilan:5 kalimat:5 alur:5
- hook: Pertanyaan 'pantasnya berapa' pada adegan pertama sudah bagus, namun bisa lebih tajam dengan langsung menyebutkan diskon harga untuk memancing rasa penasaran instan.
- pembawaan: Transisi visual dan efek suara sudah mendukung, tetapi variasi tempo suara pembawa bisa dibuat sedikit lebih dinamis pada bagian penyebutan angka agar tidak monoton.
- kalimat: Saham telko WIFI Rp745, pantasnya berapa?
### 2026-12-21-r10 berita_makro [ponsel] hook:3 pembawaan:3 materi:2 tampilan:3 kalimat:2 alur:2
- hook: Kalimat pembuka 'Kamu cemas Rp334 triliun habis buat bensin?' kurang kuat menghentikan guliran karena belum langsung memunculkan kontras angka Rp800 triliun atau taruhan konkretnya.
- hook: Frame 1-2 hanya menampilkan mockup ponsel statis berisi teks angka tanpa elemen visual pemancing rasa penasaran.
- pembawaan: Penggunaan suara bergaya 'ringan' bertabrakan dengan setelan nada 'serius' dan musik latar 'tegang' pada isu pembengkakan anggaran subsidi.
- materi: Menyebut banyak angka terpisah (Rp800 triliun, Rp500 triliun, BI-Rate 6%, batu bara USD136/ton, kurs Rp18.400) tanpa menjelaskan mekanisme sebab-akibat bagaimana angka tersebut membengkakkan subsidi BBM.
- materi: Tidak ada penjelasan dampak nyata pembengkakan beban fiskal tersebut terhadap pasar atau ekonomi bagi penonton yang sudah paham dasar investasi.
- tampilan: Di Frame 3 bagian atas bingkai ponsel ('07:00' dan 'Notifikasi') terpotong tepi atas, sedangkan Frame 5 menyisakan ruang kosong di bawah ikon kutip saat subtitle 'Rp334 triliun.' sudah muncul.
- tampilan: Label subteks pada Frame 3 dan 4 sama-sama tertulis 'Realisasi anggaran subsidi BBM' tepat di bawah angka estimasi Rp800 triliun dan simulasi Rp500 triliun sehingga maknanya membingungkan.
- kalimat: Kalimat 'Di APBN itu mengalokasikan Rp334 triliun.' rancu secara struktur karena mencampurkan keterangan 'Di APBN itu' dengan verba aktif 'mengalokasikan'.
- kalimat: Kalimat 'Harga batu bara di USD136/ton mempengaruhi energi.' terlalu kabur tanpa menjelaskan dampak spesifiknya ke beban subsidi atau biaya listrik.
- alur: Setelah menyebut estimasi Rp800 triliun dan Rp500 triliun, narasi kembali mundur mengulang Rp334 triliun di adegan 4 lalu melompat ke BI-Rate, batu bara, dan kurs JISDOR tanpa transisi kausal.
- alur: Layar 'RANTAI DAMPAKNYA' pada Frame 7-9 menampilkan daftar generik yang tidak sinkron dengan narasi BI-Rate dan kurs, serta penutupnya tidak menjawab hook awal.
- kalimat: Di APBN itu mengalokasikan Rp334 triliun.
- kalimat: Harga batu bara di USD136/ton mempengaruhi energi.
- kalimat: Setuju tidak dengan anggaran ini, tulis di komen.
### 2026-12-22-a harga_wajar [clay] hook:2 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:3
- hook: Kalimat pembuka 'Rp3.300. Itu harga saham RATU.' hanya menyebut angka datar di atas visual rumah clay generik tanpa konflik atau pertanyaan yang menahan jempol di 3 detik pertama.
- hook: Taruhan bagi penonton baru disinggung di akhir adegan 6 ('Guncangan di anak usaha bisa menggoyang induknya'), terlalu lambat untuk membangun rasa penasaran awal.
- pembawaan: Nada suara 'hangat' dan visual rumah clay yang imut bertabrakan dengan musik latar 'tegang' serta topik valuasi bisnis migas.
- pembawaan: Durasi 90,11 detik terasa bertele-tele karena pengulangan pembacaan daftar angka yang sama untuk dua emiten.
- materi: Adegan 6 dan 7 jatuh ke nasihat normatif ('Pantau arus kas operasional', 'Coba bandingkan kas masuk') alih-alih membedah mekanisme konkret kenapa kas RATU hanya 0,3 kali laba.
- materi: Konten lebih banyak membacakan daftar metrik valuasi secara berurutan tanpa menjelaskan secara tajam fakta berlawanan intuisi antara harga pasar dan arus kasnya.
- tampilan: Pada frame 5, kartu 'KONDISI RATU' dan 'RAJA, DATA 21 DES 2026' saling tumpang tindih sehingga teks bertumpuk dan sulit dibaca.
- tampilan: Subteks di dalam kartu (seperti 'sekitar biasanya, 1,42 kali laba normal' pada frame 4 dan 7) terlalu kecil dengan kontras rendah, sementara frame 1, 2, 8, dan 9 hanya menampilkan desa clay tanpa penunjang informasi.
- kalimat: Adegan 2-5 terlalu padat angka dan istilah tanpa konteks singkat (seperti 'laba normalnya' dan 'pasar menilai 5 tahun ke belakang'), ditambah rujukan kabur seperti 'bagian ini' dan 'Cara ini'.
- kalimat: Analogi melompat dari 'warung induk' (adegan 1) ke 'kontrakan premium' (adegan 2), serta terdapat frasa mubazir 'ilusi keuntungan semu' di adegan 7.
- alur: Alur terasa seperti membacakan dua kartu data terpisah (RATU lalu RAJA) dengan pola metrik berulang, bukan bergerak dari taruhan menuju puncak jawaban.
- alur: Narasi tidak sepenuhnya sinkron dengan layar: kartu 'KONDISI RAJA' di frame 7 menampilkan poin 'Kemampuan bayar utang', tetapi poin tersebut tidak pernah disebut dalam suara.
- kalimat: Rata-rata pasar menilai 5 tahun ke belakang Rp11.143.
- kalimat: Nah, bagian ini penting karena keduanya saling terkait.
- kalimat: Cara ini melindungimu dari ilusi keuntungan semu.
- CACAT TAMPILAN BERAT
### 2026-12-21-d4 biaya_kecil [blueprint] hook:4 pembawaan:4 materi:5 tampilan:2 kalimat:4 alur:4
- hook: Kalimat pertama cukup kuat dengan mempertanyakan biaya 3%, namun frame pertama terlalu lambat menampilkan teks secara utuh.
- pembawaan: Gaya visual blueprint sudah pas dengan tema keuangan, tetapi pergantian kartu data terasa agak monoton sepanjang durasi.
- tampilan: Banyak kartu teks di bagian atas yang terlalu mepet dengan batas aman dan terpotong secara visual.
- tampilan: Beberapa teks di bagian bawah tertumpuk dengan latar belakang blueprint sehingga kontrasnya kurang optimal.
- kalimat: Transisi kalimat dari penjelasan angka ke daftar biaya di bagian akhir terasa sedikit terburu-buru.
- alur: Alur dari simulasi angka ke poin-poin biaya di akhir agak melompat dari narasi kuantitatif ke kualitatif.
- kalimat: Bunga majemuk justru berbalik merugikan uangmu.
- CACAT TAMPILAN BERAT
### 2026-12-21-r9 berita_aksi [terminal] hook:3 pembawaan:4 materi:2 tampilan:3 kalimat:2 alur:2
- hook: Kalimat 'Nilai Rp1,1 T ini bikin kaget' terlalu generik dan tidak memberikan konteks mengapa penonton harus peduli.
- hook: Tidak ada taruhan atau urgensi yang jelas di 3 detik pertama untuk menahan penonton.
- materi: Terlalu banyak pengulangan angka (Rp1,1 T dan Rp1,2 T) tanpa penjelasan mendalam mengenai implikasi strategis bagi investor.
- materi: Tidak ada 'insight' atau analisis berlawanan intuisi; hanya penyampaian data mentah yang bisa dibaca di berita.
- kalimat: Penggunaan kata 'SMA' dan 'Metaside' tanpa penjelasan konteks membuat penonton awam bingung.
- kalimat: Kalimat 'Aku mau bongkar dampaknya untuk dompet' tidak terbukti di akhir video karena tidak ada penjelasan dampak ke dompet penonton.
- alur: Narasi terasa melompat-lompat antara angka akuisisi dan kepemilikan saham tanpa transisi logika yang mulus.
- alur: Penutup tidak menjawab hook; tidak ada kesimpulan yang memberikan nilai tambah bagi penonton.
- kalimat: Aku mau bongkar dampaknya untuk dompet.
- kalimat: Saham Metaside pada SMA 100 persen dikuasai.
- kalimat: Artinya uang tunai ini sangat besar.
### 2026-12-10-c untung_jualan [None] hook:4 pembawaan:4 materi:4 tampilan:3 kalimat:4 alur:4
- hook: Kalimat pembuka 'Jangan salah, Bima jual es teh Rp5 ribu!' sudah cukup menarik, namun taruhan atau rasa penasaran bisa lebih dipertajam dengan langsung menyebutkan angka omzet fantastis di detik pertama.
- tampilan: Terdapat teks kecil di bagian bawah (seperti catatan kaki ilustrasi) yang kontrasnya terlalu rendah dan hampir tidak terbaca.
- tampilan: Beberapa frame terasa kosong di bagian bawah karena teks utama terpotong ke baris baru dengan jarak yang cukup jauh dari elemen visual.
- kalimat: Kalimat transisi seperti 'mencapai' dan 'hitung modal.' berdiri sendiri tanpa konteks yang utuh jika penonton hanya melihat teks kilat tersebut.
- kalimat: Daripada pusing cicilan Harbolnas 12.12, mending cari cuan!
- kalimat: Banyak yang langsung belanja tanpa hitung modal.
### 2026-12-10-a anggaran_503020 [None] hook:2 pembawaan:3 materi:2 tampilan:3 kalimat:4 alur:3
- hook: Premis 'Kamu kayak Dinda, gaji Rp4 juta selalu habis?' terlalu generik dan klise, tidak menciptakan rasa penasaran atau taruhan tinggi bagi penonton.
- hook: Visual frame awal hanya karakter flat statis dengan teks nominal gaji biasa yang kurang menghentikan jempol.
- pembawaan: Gaya visual ilustrasi datar dan transisi angka terasa monoton tanpa dinamika visual yang menarik hingga akhir durasi.
- materi: Materi aturan 50/30/20 murni edukasi normatif pemula, tidak ada fakta kontraintuitif maupun mekanisme mendalam bagi audiens teredukasi.
- materi: Perhitungan setahun Rp9,6 juta hanya perkalian dasar (800 ribu x 12), tanpa memperhitungkan instrumen atau friksi riil seperti inflasi/biaya hidup.
- tampilan: Porsi tengah frame memiliki ruang kosong gelap yang terlalu dominan, membuat tampilan tampak sepi dan membosankan.
- tampilan: Pada frame 6, penempatan teks nominal 'Rp800 rb' menumpuk di tepi batas batang grafik tabungan.
- kalimat: Kalimat 'Coba cara Dinda pakai aturan 50 30 20' terdengar seperti skrip template iklan edukasi yang kaku.
- alur: Alur berjalan linear dan datar (masalah -> bagi pos -> total tahunan) tanpa ada belokan (twist) atau puncak pembahasan yang mengejutkan.
- kalimat: Kamu kayak Dinda, gaji Rp4 juta selalu habis?
- kalimat: Coba cara Dinda pakai aturan 50 30 20.
- heuristik: terlalu padat angka (3): Coba cara Dinda pakai aturan **50 30 20**.
### 2026-12-09-a harga_wajar [None] hook:3 pembawaan:4 materi:4 tampilan:3 kalimat:4 alur:4
- hook: Pertanyaan 'Kamu pantau JPFA di Rp1.385?' kurang memberikan taruhan atau rasa penasaran yang kuat bagi penonton umum.
- tampilan: Ukuran teks pada bagian bawah (seperti keterangan rumus dan disclaimer) terlalu kecil dan kontrasnya rendah sehingga sulit dibaca dengan cepat.
- tampilan: Beberapa frame awal terasa kosong dan monoton secara visual karena hanya menampilkan teks harga tanpa elemen grafis pendukung.
- kalimat: Kamu pantau JPFA di Rp1.385?
- heuristik: terlalu padat angka (3): Laba **Rp288** kali PER **5**, hasilnya **Rp1.435**.
