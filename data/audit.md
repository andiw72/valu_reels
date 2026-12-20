# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 18. Skor rata-rata 20 terakhir (1-5): hook 3.39, pembawaan 3.28, materi 3.5, tampilan 2.67, kalimat 3.22, alur 3.56
Prioritas perbaikan: tampilan, pembawaan, kalimat

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Gunakan hook yang memicu konflik atau anomali data yang ekstrem di 3 detik pertama untuk menghentikan jempol penonton.; Gunakan kalimat pembuka yang langsung menantang asumsi atau memberikan celah rasa penasaran yang tajam pada 3 detik pertama.; Pastikan teks berada di area aman tengah atas untuk menghindari gangguan elemen aplikasi.; Pastikan kotak elemen UI tidak menutupi objek visual utama dan tetap berada di dalam area aman.; Pastikan seluruh teks utama berada di dalam safe zone vertikal agar tidak terpotong elemen antarmuka platform.
- Dijeda dari pilihan: {"pembuka": ["klaim"], "penutup": ["loop"], "nada": ["hangat"], "belokan": ["pelaku_tak_terduga"], "caption": ["satu_cerita"]}

## Variasi
- pembuka: 'klaim' dipakai 4/8 reel terakhir
- pembuka: 'klaim' 3 reel berturut-turut
- penutup: 'loop' dipakai 4/8 reel terakhir
- nada: 'hangat' dipakai 4/8 reel terakhir
- belokan: 'pelaku_tak_terduga' dipakai 4/8 reel terakhir
- caption: 'satu_cerita' dipakai 4/8 reel terakhir
- visual: 'dunia' 3 reel berturut-turut
- kategori: 'simulasi' dipakai 10/14 reel terakhir
- kategori: 'simulasi' 3 reel berturut-turut

## QC dan skor vs views (Spearman, n=16)
- lufs: -0.08
- durasi: 0.18
- avg_watch: 0.81
- hook: 0.26
- pembawaan: 0.45
- materi: 0.21
- tampilan: 0.34
- kalimat: 0.05
- alur: 0.37

## Temuan per reel (terbaru dulu)
### 2026-12-17-r6 simpanan_timpang [None] hook:4 pembawaan:3 materi:5 tampilan:2 kalimat:4 alur:4
- hook: Kalimat pertama 'Rata-rata isi rekening kita cuma Rp1,7 juta' berhasil memancing rasa penasaran, namun frame pertama kurang kuat secara visual karena teks tertutup objek game.
- pembawaan: Data pembawaan kosong, tidak ada informasi audio atau musik latar yang terdeteksi untuk mendukung ritme visual.
- tampilan: Terdapat kotak UI gelap semi-transparan besar di tengah layar (frame 3, 4, 5, 8) yang menutupi latar belakang visual game secara masif.
- tampilan: Beberapa teks di bagian bawah terlalu dekat dengan batas tepi bawah dan terpotong oleh elemen antarmuka.
- kalimat: Kalimat 'Terus uang segede itu di bank lari ke mana?' agak terlalu informal dan kurang tajam untuk audiens yang sudah paham dasar investasi.
- alur: Transisi dari penjelasan data makro ke ajakan aksi di akhir terasa agak mendadak tanpa jembatan narasi yang mulus.
- kalimat: Terus uang segede itu di bank lari ke mana?
- CACAT TAMPILAN BERAT
### 2026-12-19-a kasta_instrumen [kasta] hook:4 pembawaan:4 materi:5 tampilan:4 kalimat:4 alur:5
- hook: Kalimat pertama 'Semakin tinggi kastanya, perlindungan uang semakin tipis' cukup menarik, tetapi frame pertama visualnya masih kosong (hanya 1 koin jatuh) sehingga kurang memukul secara visual.
- pembawaan: Tidak ada efek suara (sound effect) saat koin jatuh ke dalam wadah pada setiap pergantian frame, membuat visualisasi kurang hidup.
- tampilan: Indikator kasta di sisi kiri (TAB, DEP, dll) ukurannya terlalu kecil dan kontrasnya rendah dengan latar belakang gelap.
- kalimat: Pemenggalan kalimat antar frame terasa terpotong di tengah klausa, seperti pada frame 'Semua cashback ikut dihitung sebagai' lalu lanjut ke frame berikutnya 'bunga tambahan'.
- kalimat: Semua cashback ikut dihitung sebagai bunga tambahan.
- kalimat: Tapi ini baru kasta empat yang aman.
- kalimat: Uangmu sekarang berada di kasta nomor berapa?
### 2026-12-18-d5 desember_ihsg [clay] hook:4 pembawaan:4 materi:4 tampilan:3 kalimat:4 alur:4
- hook: Frame pertama menggunakan visual aset perumahan clay yang kurang relevan langsung dengan topik IHSG.
- hook: Pertanyaan 'Kebetulan semata, atau ada yang mengatur?' sedikit klise untuk audiens yang sudah paham dasar investasi.
- tampilan: Beberapa teks seperti 'Pengelola' dan 'Ini penjelasan' terpotong secara visual di bagian bawah layar.
- tampilan: Kontras warna teks latar belakang pada beberapa frame menyatu dengan aset 3D clay sehingga agak melelahkan untuk dibaca.
- kalimat: Ini penjelasan pelaku pasar, bukan kepastian.
- kalimat: Desember ini IHSG naik atau turun, tulis di komen!
- CACAT TAMPILAN BERAT
### 2026-12-17-a inst_crypto [None] hook:3 pembawaan:3 materi:2 tampilan:2 kalimat:2 alur:3
- hook: Kalimat pembuka 'Satu bitcoin sekarang sekitar Rp832 juta' terlalu datar dan umum bagi penonton yang sudah paham dasar investasi.
- hook: Tidak ada taruhan atau rasa penasaran yang kuat di 3 detik pertama karena langsung menyebutkan harga pasar secara harfiah.
- pembawaan: Data pembawaan tidak tersedia secara audio, namun dari visual aset 3D yang statis terasa kurang dinamis untuk menjaga retensi penonton.
- materi: Masuk ke bagian 'selalu gunakan dana dingin' dan 'jangan taruh semua telurmu' yang merupakan nasihat klise dan normatif bagi audiens yang sudah paham investasi.
- materi: Tidak ada mekanisme mendalam yang dibahas selain penyebutan angka penurunan persentase.
- tampilan: Kotak teks semi-transparan menutupi sebagian besar objek visual 3D di latar belakang sehingga tampak menumpuk dan mengganggu estetika.
- tampilan: Beberapa frame menampilkan kotak dialog 'ATURAN MAIN' yang berulang dan statis tanpa dinamika visual yang menarik.
- kalimat: Penggunaan kalimat klise seperti 'jangan taruh semua telurmu' sudah terlalu sering didengar dan kehilangan daya tarik.
- kalimat: Kalimat 'Nilainya menyusut seharga mobil baru' kurang presisi karena Rp832 juta masih berada di kisaran harga mobil baru, padahal konteksnya adalah penurunan nilai investasi.
- alur: Transisi dari pembahasan angka penurunan harga ke bagian tips umum terasa melompat dan kehilangan ketajaman narasi di paruh akhir video.
- kalimat: Satu bitcoin sekarang sekitar Rp832 juta.
- kalimat: Nilainya menyusut seharga mobil baru.
- kalimat: Kedua, jangan taruh semua telurmu di sana.
- CACAT TAMPILAN BERAT
### 2026-12-16-b inflasi [None] hook:4 pembawaan:3 materi:4 tampilan:2 kalimat:4 alur:4
- pembawaan: Data pembawaan dan efek suara tidak tersedia dalam data reel, namun gaya visual pada frame 3-8 menggunakan kotak gelap menutupi latar belakang yang mengurangi estetika.
- pembawaan: Tidak ada variasi visual yang dinamis selain pergantian teks kotak.
- tampilan: Teks pada frame ke-3 terpotong di bagian bawah ("Inflasi 3% per"), merusak kenyamanan membaca.
- tampilan: Elemen kotak informasi gelap di tengah layar terlalu mendominasi dan menutupi visual utama di bawahnya.
- kalimat: Kalimat "Lagi, menyusut." terpotong secara canggung di antara dua frame sehingga kehilangan konteks utuh saat dibaca sekilas.
- kalimat: Inflasi 3% per
- kalimat: Lagi,
- kalimat: menyusut.
- heuristik: terlalu padat angka (3): Inflasi **3% per tahun**, 10 tahun sisa sekitar **Rp7,4 juta**.
- CACAT TAMPILAN BERAT
### 2026-12-16-a harga_wajar [None] hook:4 pembawaan:4 materi:5 tampilan:4 kalimat:4 alur:5
- hook: Pertanyaan awal cukup memancing rasa penasaran, namun frame pertama kurang memberikan kontras visual yang kuat untuk menghentikan jempol.
- pembawaan: Variasi visual antar frame sudah baik, tetapi penggunaan elemen teks di beberapa titik masih terasa monoton.
- tampilan: Beberapa grafik memiliki ukuran teks pendukung yang agak kecil untuk ukuran layar ponsel.
- kalimat: Ada beberapa deretan angka yang cukup padat dalam satu kalimat penjelas yang bisa disederhanakan.
- kalimat: Pertama, modal Rp2.299 mencetak laba 21%.
- kalimat: Dari situ, pantasnya sekitar Rp3.346.
### 2026-12-15-b mulai_umur [None] hook:3 pembawaan:4 materi:4 tampilan:3 kalimat:4 alur:4
- hook: Kalimat pembuka 'Kamu telat mulai investasi, apa bedanya?' terlalu generik dan belum langsung menyentuh emosi pembaca.
- hook: Frame pertama menampilkan visual yang tenang, kurang memberikan efek kejut atau taruhan yang kuat di 3 detik pertama.
- tampilan: Beberapa teks di bagian bawah terlalu dekat dengan batas aman layar sehingga rentan tertutup oleh UI platform Reels.
- tampilan: Visual pada beberapa frame terasa repetitif dengan penggunaan aset gambar yang mirip.
- kalimat: Kamu telat mulai investasi, apa bedanya?
- kalimat: Minggu ini, coba langsung tabung di awal sebelum jajan.
- heuristik: terlalu padat angka (3): Mulai 25, **Rp1 juta** per bulan jadi sekitar **Rp1 miliar**.
- heuristik: terlalu padat angka (3): Jika mulai **35** sampai 55, cuma jadi sekitar **Rp462 juta**.
### 2026-12-15-a berita_aksi [None] hook:3 pembawaan:3 materi:3 tampilan:3 kalimat:3 alur:3
- hook: Kalimat pertama '15.000 lembar saham BMRI diborong' kurang menggigit karena langsung menyebut angka tanpa konteks nilai uang yang besar.
- hook: Frame pertama menampilkan visual orang memegang ponsel dengan teks terpotong '15.000 lembar' yang kurang dramatis untuk menghentikan jempol.
- pembawaan: Data pembawaan kosong, menandakan tidak ada variasi tempo atau penekanan suara yang dinamis dalam naskah.
- pembawaan: Tidak ada efek suara pendukung untuk memperkuat momen-momen penting seperti penyebutan harga diskon.
- materi: Penyebutan jumlah lembar (15.000 lembar) terasa sangat kecil untuk ukuran saham emiten besar seperti BMRI (hanya sekitar Rp57 juta), sehingga kontras 'uang besar' kurang tepat.
- materi: Terdapat peralihan ke nasihat umum di akhir adegan yang terasa normatif alih-alih fokus menguliti motif aksi orang dalam (insider buying).
- tampilan: Terdapat label teks melayang acak seperti 'Ponsel', 'Gedung perkantoran', dan 'Teras rumah' yang mengganggu estetika visual.
- tampilan: Kontras teks pada beberapa frame menyatu dengan latar belakang yang terlalu terang atau ramai.
- kalimat: Penggunaan kalimat analogi 'mirip segelas kopi' untuk pembelian saham ratusan ribu rupiah kurang akurat secara skala ekonomi.
- kalimat: Ada penggalan kalimat penutup yang terpotong secara visual di layar sehingga canggung dibaca.
- alur: Transisi dari pembahasan aksi beli korporat tiba-tiba melompat menjadi tips keuangan umum di bagian tengah hingga akhir.
- alur: Penutup reel kurang merangkum pertanyaan di awal hook secara tajam.
- kalimat: Nilai per lembar mirip segelas kopi.
- kalimat: Pertama, selalu perhatikan tujuan alokasi dana.
- kalimat: Masalahnya, banyak orang cuma meniru tanpa rencana.
- CACAT TAMPILAN BERAT
### 2026-12-14-q8 berita_makro [None] hook:3 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:3
- hook: Kalimat 'Hingga Oktober, subsidi BBM terserap 98%' kurang mencuri perhatian karena langsung menyajikan data tanpa urgensi bagi penonton.
- hook: Frame pertama menampilkan visual yang terlalu lambat dan belum langsung mengaitkan subsidi dengan dampak finansial pribadi.
- pembawaan: Tidak ada data pembawaan/audio yang disertakan (null), sehingga tempo dan dinamika suara tidak dapat dievaluasi secara optimal.
- pembawaan: Transisi visual antar adegan kurang dinamis untuk mempertahankan retensi penonton yang sudah paham dasar investasi.
- materi: Penyampaian fakta masih terasa normatif dan mirip berita konvensional alih-alih memberikan sudut pandang investasi yang mendalam.
- materi: Mekanisme realokasi anggaran Rp170 triliun dijelaskan terlalu datar tanpa memperlihatkan konsekuensi makro yang mengejutkan.
- tampilan: Terdapat teks di sisi kiri atas (seperti pada frame pertama) yang terpotong dan keluar dari area aman (safe zone).
- tampilan: Beberapa frame menggunakan kotak UI gelap yang menutupi latar belakang secara kaku dan membuat visual terasa berat.
- kalimat: Kalimat 'Uang jajan dialihkan menutupi ongkos bensin' terlalu menyederhanakan analogi makroekonomi dan terkesan kekanak-kanakan.
- kalimat: Penggunaan rujukan seperti 'Nah, bagian ini penting...' terlalu abstrak dan menggantung.
- alur: Transisi dari pembahasan subsidi makro ke kurs rupiah terasa melompat tanpa jembatan narasi yang mulus.
- alur: Puncak narasi di tengah video kurang dipertajam dengan taruhan finansial yang membuat orang menonton sampai habis.
- kalimat: Uang jajan dialihkan menutupi ongkos bensin.
- kalimat: Banyak orang panik tanpa menghitung ulang pengeluaran.
- kalimat: Bagaimana dampak harga minyak bagi kamu, tulis di komen!
- CACAT TAMPILAN BERAT
### 2026-12-14-q7 rupiah_2027 [None] hook:4 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:4
- pembawaan: Data pembawaan kosong, menandakan tidak ada arahan suara atau musik yang jelas pada metadata.
- materi: Saran keuangan pada bagian akhir ('hentikan langganan', 'sisihkan uang') terlalu generik dan bersifat normatif untuk penonton yang sudah paham dasar investasi.
- tampilan: Terdapat kotak box UI biru tua transparan yang menutupi sebagian besar layar dan menghalangi visual latar belakang secara berlebihan.
- tampilan: Beberapa teks di bagian bawah terpotong atau terlalu dekat dengan batas aman layar.
- kalimat: Kalimat 'Proyeksi sekuritas ini mengancam gajimu, terus gimana?' terlalu menggantung dan kurang spesifik menjelaskan mekanisme dampaknya.
- kalimat: Proyeksi sekuritas ini mengancam gajimu, terus gimana?
- kalimat: Akhir 2027 Rp19.500, grafiknya naik bukan saldomu.
- kalimat: Panik nggak bikin turun, cuma bikin capek.
- CACAT TAMPILAN BERAT
### 2026-12-14-q6 simpanan_timpang [None] hook:3 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:2
- hook: Pertanyaan 'Isi rekening Rp1,7 juta?' cukup menarik bagi penonton Indonesia, tetapi frasa 'Data Mei 2026 beri jawab' terasa kaku dan terlalu futuristik/salah tahun.
- hook: Frame pertama langsung menampilkan teks yang terpecah dan kurang memberikan konteks visual yang kuat tentang ketimpangan kekayaan.
- pembawaan: Karena menggunakan suara AI (ElevenLabs) tanpa arahan variasi tempo, pembawaan terkesan monoton dan kurang emosional untuk topik yang seharusnya menggugah.
- pembawaan: Tidak ada efek suara (SFX) yang membantu transisi antar adegan data makro ke tips personal.
- materi: Memasukkan data distribusi LPS yang menarik, namun di paruh kedua tiba-tiba bergeser menjadi nasihat finansial generik ('Pisahkan uang belanja', 'Kurangi jajan online') yang tidak cocok untuk penonton yang sudah paham dasar investasi.
- materi: Transisi dari fakta makroekonomi perbankan ke tips menabung harian terlalu lompat (disconnect).
- tampilan: Terdapat kotak semi-transparan blur hitam yang menutupi bagian tengah/atas frame (terutama pada adegan grafik '99% rekening'), merusak estetika visual.
- tampilan: Tata letak teks di beberapa frame terlalu bertumpuk dengan elemen gambar latar yang ramai, menurunkan tingkat keterbacaan (readability).
- kalimat: Penggunaan frasa 'Data Mei 2026' membingungkan karena tahun tersebut belum terjadi atau merupakan salah ketik.
- kalimat: Kalimat 'Sisa pertumbuhan di bawah 5%' kurang jelas subjeknya mengacu ke kelompok rekening yang mana.
- alur: Alur terpecah di tengah: paruh awal membahas makroekonomi dan ketimpangan simpanan nasional, tetapi paruh akhir tiba-tiba menjadi tips keuangan personal dasar ala Reels motivasi umum.
- alur: Penutup reel kembali ke pertanyaan pancingan interaksi komentar yang klise tanpa merangkum inti data.
- kalimat: Data Mei 2026 beri jawab.
- kalimat: Pisahkan uang belanja sejak awal.
- kalimat: Banyak orang salah atur gaji bulanan.
- CACAT TAMPILAN BERAT
### 2026-12-14-q5 rapikan_2027 [None] hook:2 pembawaan:2 materi:2 tampilan:1 kalimat:2 alur:2
- hook: Kalimat pembuka 'Tinggal 18 hari lagi... simpan video ini!' terlalu klise dan memaksa CTA simpan sebelum audiens mendapat nilai.
- hook: Tidak ada taruhan (stakes) nyata atau paradoks yang membuat penonton yang sudah paham finansial penasaran.
- pembawaan: Tanpa efek suara (SFX kosong) sehingga pergantian data angka terasa datar dan monoton.
- pembawaan: Mood visual kontras tanpa alasan: narasi cek mutasi rekening malam hari dipasangkan dengan visual ibu di pasar tradisional siang hari.
- materi: Materi hanya daftar normatif budgeting dasar (cek langganan, dana darurat 3-6 bulan) yang terlalu dangkal untuk audiens paham investasi.
- materi: Hanya membeberkan target angka tanpa memberikan sudut pandang kontra-intuitif atau mekanisme aksi yang baru.
- tampilan: Bocor label prompt/artefak internal di layar: teks 'Kalender meja' pada frame 1-2 dan 'Pasar pagi' pada frame 9.
- tampilan: Mismatch total pada frame 7-8: teks kartu menulis 'Catat total aset', 'Bayar utang bunga tertinggi', sedangkan voiceover mendikte 'pisahkan rekening jajan' dan 'catatan belanja'.
- kalimat: Poin di adegan 4 ('Tiga...', 'Empat...', 'Lima...') dicegat bertubi-tubi dalam tempo singkat tanpa konteks mekanisme.
- kalimat: CTA di awal ('simpan video ini!') merusak ritme kalimat hook alami.
- alur: Sinkronisasi narasi dan tampilan grafis rusak di adegan 4 karena voiceover dan teks kartu membawa daftar langkah yang berbeda.
- alur: Penutup tidak memiliki resolusi puncak, langsung melompat dari daftar cepat ke ajakan cek mutasi.
- kalimat: Segera **rapikan keuanganmu** dan **simpan** video ini!
- kalimat: **Empat**, segera **pisahkan rekening** jajan.
- kalimat: Mulai cek **mutasi rekening** malam ini.
- heuristik: terlalu padat angka (3): **4 langganan** **Rp59.000 per bulan** jadi **Rp2.800.000**.
- CACAT TAMPILAN BERAT
### 2026-12-14-q4 wapres_lhkpn [None] hook:3 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:3
- hook: Pertanyaan 'Kamu tahu Andi?' di awal kurang spesifik untuk menarik perhatian penonton yang sudah paham dasar investasi.
- pembawaan: Tidak ada efek suara dan variasi tempo yang dinamis untuk menjaga retensi penonton sepanjang video.
- materi: Fakta tentang LHKPN pejabat sudah umum dibahas dan tidak memberikan sudut pandang yang sangat berlawanan intuisi.
- tampilan: Teks subtitle utama di bagian bawah sering kali bertumpuk atau terlalu dekat dengan elemen visual latar belakang sehingga kontrasnya kurang optimal.
- tampilan: Terdapat pengulangan teks kotak 'Rp1,7 triliun' di bagian atas yang terkesan memenuhi layar tanpa fungsi informasi baru yang esensial.
- kalimat: Penggunaan frasa 'Dia resmi jadi Wakil Presiden' keliru secara fakta hukum/politik terkini bagi penonton yang kritis.
- alur: Transisi dari pembahasan aset pejabat di awal langsung beralih ke rumus keuangan pribadi terasa agak melompat di tengah durasi.
- kalimat: Dia resmi jadi Wakil Presiden.
- kalimat: Hitung aset yang kamu punya.
- CACAT TAMPILAN BERAT
### 2026-12-14-q3 harga_wajar [None] hook:3 pembawaan:3 materi:2 tampilan:2 kalimat:3 alur:3
- hook: Kalimat pembuka 'Kamu perhatikan saham PTRO Rp2.120?' terlalu pasif dan datar, tidak langsung melempar taruhan atau kontras ekstrem antara harga pasar dan valuasi aslinya.
- hook: Frame pertama hanya menampilkan kartu harga standar tanpa visual pemantik rasa penasaran yang kuat untuk menghentikan jempol.
- pembawaan: Durasi mencapai 95 detik tanpa efek suara sama sekali membuat ritme video terasa lambat dan menjemukan untuk format Reels.
- pembawaan: Visual pekerja bengkel/mesin di latar belakang terasa generik dan kurang merepresentasikan konteks tambang/kontraktor EPC PTRO secara spesifik.
- materi: Logika matematika keliru fatal: jika harga wajar Rp182 dan harga pasar Rp2.120, pasar berada >1.000% di atas harga wajar, bukan '91% di atas harga wajar' (terbalik menghitung diskon harga wajar dari harga pasar).
- materi: Pada frame 4 dan 5 tercantum 'DATA 2026-12-11' yang tidak masuk akal karena mencantumkan tahun masa depan.
- tampilan: Frame 5 mengalami teks tumpang tindih berat: teks 'cara 1' dan 'cara 2' serta angka 'Rp181' dan 'Rp183' bertumpuk menjadi satu sehingga tidak terbaca.
- tampilan: Frame 4 menampilkan kartu grafik biru yang kosong melompong tanpa isi data di atas gambar timbangan.
- kalimat: 'Posisi pasarnya 91% di atas harga wajar.' membingungkan dan salah secara perhitungan matematis.
- kalimat: 'Pahami nilainya agar mudah dijual kembali.' keliru mengaitkan valuasi fundamental dengan likuiditas jual-beli saham.
- kalimat: Penggunaan konjungsi 'Tapi ternyata' di adegan 3 dan 7 muncul tiba-tiba tanpa ada premis kontradiksi yang mendahuluinya.
- alur: Setelah menyimpulkan harga wajar di adegan 4, alur melebar ke kas, dilusi saham, lalu kembali mengulang kesimpulan 'harga PTRO di atas harga wajar' di adegan 7.
- alur: Penutup adegan 8 bergeser menjadi petuah normatif ('Minggu ini, biasakan memeriksa...') yang melemahkan fokus analisis inti saham PTRO.
- kalimat: Posisi pasarnya 91% di atas harga wajar.
- kalimat: Pahami nilainya agar mudah dijual kembali.
- kalimat: Tapi ternyata, laba tahunan menentukan harganya.
- CACAT TAMPILAN BERAT
### 2026-12-14-q2 andai_nabung [None] hook:4 pembawaan:3 materi:3 tampilan:2 kalimat:3 alur:4
- pembawaan: Suara AI ElevenLabs terdengar kurang natural pada beberapa penekanan angka.
- pembawaan: Tidak ada efek suara transisi untuk mempertegas perubahan usia pada adegan.
- materi: Pernyataan 'Rp110 juta... tanpa bunga bank' secara matematis (Rp10 ribu x 365 x 30) adalah Rp109,5 juta, pembulatan kurang tepat untuk audiens teliti.
- materi: Simulasi menabung sejak lahir kurang relevan secara praktis bagi audiens dewasa penonton Reels.
- tampilan: Terdapat kotak UI biru tua di tengah beberapa frame yang menutupi latar belakang visual secara kaku.
- tampilan: Teks putih di bawah sering kali kurang kontras dengan latar belakang gambar yang terang.
- kalimat: Simulasi ini bukti hebatnya waktu bekerja.
- kalimat: Angka itu didapat tanpa bunga bank.
- kalimat: Padahal dia belum pernah kerja sama sekali.
- kalimat: Simulasi ini bukti hebatnya waktu bekerja.
- kalimat: Angka itu didapat tanpa bunga bank.
