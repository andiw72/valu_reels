# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 51. Skor rata-rata 20 terakhir (1-5): hook 3.6, pembawaan 3.9, materi 3.8, tampilan 3.4, kalimat 3.9, alur 3.85
Prioritas perbaikan: tampilan, hook, alur

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Hindari menutup breakdown valuasi dengan wejangan normatif; tutup dengan rangkuman angka atau katalis spesifik emiten.; Gunakan perumpamaan yang lebih dekat dengan keseharian penonton keuangan agar konsep valuasi langsung masuk dalam satu detik.
- Dijeda dari pilihan: {"pembuka": ["klaim"], "penutup": ["rekap"], "tempo": [1.04], "visual": ["clay"]}

## Backlog visual/audio (dikerjakan riset harian)
- Gunakan frame penutup untuk merangkum perbandingan angka akhir (harga kini vs harga wajar), bukan kartu kosong bertuliskan 'Simpan ini'.
- Pastikan seluruh teks metadata kartu diperiksa agar tidak meloloskan tanggal template/placeholder di masa depan.
- Pastikan ukuran font pada angka-angka penting di grafik lebih besar agar nyaman dibaca tanpa harus menjeda video.
- Hindari menempatkan teks penting atau footnote terlalu dekat dengan tepi bawah layar agar aman dari UI Reels.
- Pastikan pemenggalan teks per frame berdiri sebagai satu kesatuan frasa yang utuh agar mudah dibaca sekilas tanpa terpotong aneh.
- Hindari pengulangan frame atau teks yang sama persis di akhir video agar tetap memberikan nilai tambah.
- Hindari menampilkan kartu grafis angka yang sama di beberapa frame berurutan agar alur visual terasa terus bergerak maju.
- Pastikan posisi teks subtitle selalu berada di area aman (safe zone) dan kontras dengan latar belakang agar tidak terpotong.
- Tampilkan grafik data pasar atau visualisasi perbandingan alih-alih mempertahankan latar karakter statis sepanjang video.
- Pastikan frame pertama memuat teks hook/headline utama di area atas yang langsung terbaca saat video mulai berputar.

## Variasi
- pembuka: 'klaim' dipakai 5/11 reel terakhir
- penutup: 'rekap' dipakai 5/11 reel terakhir
- tempo: '1.04' dipakai 7/14 reel terakhir
- kategori: 'simulasi' dipakai 7/14 reel terakhir

## QC dan skor vs views (Spearman, n=42)
- lufs: 0.05
- durasi: -0.08
- avg_watch: 0.54
- hook: 0.26
- pembawaan: 0.38
- materi: 0.3
- tampilan: 0.44
- kalimat: 0.39
- alur: 0.41

## Temuan per reel (terbaru dulu)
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
### 2026-12-11-d anggaran_503020 [None] hook:3 pembawaan:4 materi:3 tampilan:4 kalimat:4 alur:4
- hook: Kalimat pertama 'Gaji Rp4 juta, Dinda selalu habis?' terlalu klise dan kurang memberi taruhan yang kuat bagi penonton yang sudah paham dasar investasi.
- materi: Materi menggunakan aturan 50/30/20 yang sudah sangat umum (basic), sehingga kurang memberikan wawasan baru yang berlawanan intuisi bagi audiens valu.id.
- kalimat: Gaji Rp4 juta, Dinda selalu habis?
- heuristik: terlalu padat angka (3): Coba aturan **50 30 20**.
### 2026-12-11-c harga_waktu [None] hook:3 pembawaan:3 materi:3 tampilan:3 kalimat:3 alur:3
- hook: Kata pembuka pada layar frame pertama hanya 'Putri jajan', belum memunculkan perbandingan waktu atau taruhan yang menghentikan scroll.
- hook: Visual awal statis hanya menampilkan karakter berdiri tanpa aset visual pendukung (uang/jam) yang memancing rasa penasaran.
- pembawaan: Latar visual jendela hujan dan posisi karakter statis selama 78 detik terasa monoton dan memperlambat tempo tonton.
- pembawaan: Durasi 78 detik terlalu panjang untuk ide tunggal konversi harga ke jam kerja, membuat penonton rentan bosan sebelum akhir.
- materi: Konsep menukar jam kerja dengan barang belanjaan merupakan materi personal finance mendasar yang sudah lumrah bagi audiens melek investasi.
- materi: Klaim manfaat investasi disajikan sebagai nasihat normatif tanpa memberikan mekanisme atau data komparasi yang berlawanan dengan intuisi.
- tampilan: Kartu UI angka (frame 3, 4, 5, dan 7) menimpa kepala dan badan karakter voxel di tengah layar secara canggung.
- tampilan: Teks disclaimer di bawah kartu UI berwarna abu-abu redup dan menabrak tubuh karakter sehingga tidak terbaca jelas.
- kalimat: Frasa 'Tiap menit berlalu harganya cuma Rp663' membingungkan dan memberi kesan waktu itu murah, bertentangan dengan pesan utama.
- kalimat: Kalimat 'Jam kerja terbatas, makanya orang rajin berinvestasi' terasa sebagai lompatan logika yang mendadak dari analogi jajan.
- alur: Transisi dari hitungan jajan/ongkir mendadak beralih ke ajakan investasi di adegan 5, memecah fokus bahasan frugal living.
- alur: Pesan di adegan 6 dan 7 berulang-ulang menyampaikan nasihat moral yang sama tentang berhenti impulsif dan masa depan.
- kalimat: Tiap menit berlalu harganya cuma Rp663.
- kalimat: Jam kerja terbatas, makanya orang rajin berinvestasi.
- kalimat: Putri jajan Rp40 ribu seharga 60 menit!
### 2026-12-11-a harga_wajar [None] hook:4 pembawaan:4 materi:5 tampilan:4 kalimat:4 alur:5
- hook: Kalimat 'Kamu tahu BUVA sekarang Rp300?' sudah bagus, namun frame pertama kurang memberikan visual kejutan yang memicu rasa penasaran mendalam.
- tampilan: Ada sedikit potensi penumpukan elemen teks kecil di bagian bawah card grafik pada frame penutup yang agak padat dibaca dalam waktu singkat.
- kalimat: Kalimat 'Harga sekarang 97% di atas harga wajar model' agak kaku untuk ditangkap secara lisan dalam sekali tonton.
- kalimat: Harga sekarang 97% di atas harga wajar model.
