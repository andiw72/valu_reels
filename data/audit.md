# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 24. Skor rata-rata 20 terakhir (1-5): hook 3.45, pembawaan 3.5, materi 3.65, tampilan 2.8, kalimat 3.45, alur 3.75
Prioritas perbaikan: tampilan, pembawaan, hook

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Gunakan hook yang memicu konflik atau anomali data yang ekstrem di 3 detik pertama untuk menghentikan jempol penonton.; Gunakan kalimat pembuka yang langsung menantang asumsi atau memberikan celah rasa penasaran yang tajam pada 3 detik pertama.; Hindari menutup breakdown valuasi dengan wejangan normatif; tutup dengan rangkuman angka atau katalis spesifik emiten.
- Dijeda dari pilihan: {"pembuka": ["klaim"], "penutup": ["loop"], "nada": ["hangat"], "belokan": ["pelaku_tak_terduga"], "caption": ["satu_cerita"]}

## Backlog visual/audio (dikerjakan riset harian)
- Pastikan posisi teks subtitle berada di area aman (safe zone) dan tidak terpotong di bagian bawah frame.
- Selaraskan jenis musik latar dengan tingkat serius topik investasi agar tidak terkesan terlalu santai.
- Gunakan frame penutup untuk merangkum perbandingan angka akhir (harga kini vs harga wajar), bukan kartu kosong bertuliskan 'Simpan ini'.
- Pastikan seluruh teks metadata kartu diperiksa agar tidak meloloskan tanggal template/placeholder di masa depan.
- Pastikan ukuran font pada angka-angka penting di grafik lebih besar agar nyaman dibaca tanpa harus menjeda video.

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

## QC dan skor vs views (Spearman, n=19)
- lufs: -0.29
- durasi: 0.18
- avg_watch: 0.58
- hook: 0.01
- pembawaan: 0.14
- materi: -0.03
- tampilan: 0.1
- kalimat: -0.14
- alur: 0.1

## Temuan per reel (terbaru dulu)
### 2026-12-12-k harga_wajar [None] hook:4 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- hook: Pertanyaan awal 'Saham BACH sekarang Rp204, masuk akal?' cukup baik, tapi bisa dibuat lebih menantang untuk memaksa penonton berhenti menggulir.
- tampilan: Beberapa frame di bagian tengah memiliki teks atau elemen visual yang agak kecil dan padat angka, membuatnya agak melelahkan dibaca sekilas.
- kalimat: Kayaknya hargai warung bakso, tapi hasilnya kok beda?
### 2026-12-12-h harga_wajar [None] hook:3 pembawaan:4 materi:3 tampilan:4 kalimat:3 alur:4
- hook: Pola hook terlalu klise dan templatis ('Kamu pantau saham SIMP Rp540?'), tanpa misteri atau anomali yang memaksa jempol berhenti.
- hook: Taruhan 'jangan sampai uangmu terjebak rugi' terasa generik dan tidak spesifik pada dinamika saham SIMP.
- materi: Bagian akhir terjebak nasihat normatif ('Banyak orang asal tebak...') yang membosankan bagi audiens yang sudah paham dasar investasi.
- materi: Terdapat anomali data pada grafik kartu di frame 7 dan 8 yang menampilkan tanggal masa depan ('DATA 2026-12-11').
- tampilan: Teks metadata di bagian atas kartu ('SIMP, DATA 2026-12-11') berukuran terlalu kecil sehingga sulit terbaca di layar HP.
- kalimat: Lompatan logika dari 'Modal bersihnya Rp1.425 cetak laba 7%' menjadi 'Rp527' terlalu mendadak tanpa jembatan kalimat yang menjelaskan bagaimana angka itu terbentuk.
- kalimat: Kalimat 'Banyak orang asal tebak tanpa perhitungan' bernada menggurui dan tidak memberi wawasan baru.
- alur: Setelah menemukan diskon valuasi 27% (klimaks), alur beralih ke wejangan moral investor pemula alih-alih membahas konteks/katalis emiten.
- kalimat: Modal bersihnya Rp1.425 cetak laba 7%.
- kalimat: Dari modal, harga pantasnya sekitar Rp527.
- kalimat: Banyak orang asal tebak tanpa perhitungan.
### 2026-12-12-g harga_wajar [None] hook:3 pembawaan:3 materi:3 tampilan:3 kalimat:3 alur:3
- hook: Hook pertanyaan retoris 'Kamu tahu harga saham BACH Rp204?' terlalu klise dan pasif, tidak menyajikan kontras atau anomali yang memaksa jempol berhenti.
- pembawaan: Visual frame 8 dan 9 statis hanya menahan kartu 'Simpan ini' berdurasi lama, menurunkan energi video di bagian akhir.
- materi: Pengali '5 kali' pada Cara 2 muncul tanpa dasar alasan pembanding (apakah rata-rata historis atau industri), sehingga terasa arbitrer.
- materi: Bagian penutup tergelincir menjadi nasihat normatif umum ('jangan ikut tren, amati fundamental') alih-alih memberikan wawasan bisnis emiten.
- tampilan: Terdapat teks anomali tanggal di frame 7 ('DATA 2026-12-11') yang mengurangi kredibilitas data.
- tampilan: Frame kartu kesimpulan (frame 8-9) hanya bertuliskan 'INTINYA Simpan ini' tanpa menampilkan ringkasan angka valuasi yang baru dihitung.
- kalimat: Frasa 'biar uangmu tidak ambyar' terdengar klise dan tidak mencerminkan audiens yang paham dasar investasi.
- kalimat: Kalimat 'Dihargai 5 kali, hasilnya sekitar Rp211' membingungkan karena tidak memperjelas istilah rasio kelipatan yang digunakan.
- alur: Alur mengalami antiklimaks di adegan ke-5, dari analisis valuasi konkret mendadak lompat ke ceramah psikologi pasar yang terputus dari hitungan.
- kalimat: Penting dipahami biar uangmu tidak ambyar.
- kalimat: Dihargai 5 kali, hasilnya sekitar Rp211.
- kalimat: Banyak orang bertindak cuma ikut tren.
### 2026-12-20-a kasta_emiten [kasta] hook:4 pembawaan:4 materi:5 tampilan:5 kalimat:4 alur:5
- hook: Kalimat pertama 'Ini bagian 8 kasta saham di bursa' kurang memberikan taruhan atau rasa penasaran yang kuat bagi audiens.
- pembawaan: Musik ceria yang digunakan kurang pas untuk topik hierarki atau kasta saham yang bernuansa serius.
- kalimat: Kalimat pembuka menggantung dan terpotong antar frame ('Ini bagian 8 kasta...' lalu bersambung di frame berikutnya).
- kalimat: Ini bagian 8 kasta saham di bursa.
- heuristik: terlalu padat angka (3): **80** dari **150** saham masuk ke indeks IDX80.
- heuristik: terlalu padat angka (3): **45** dari **80** saham terpilih masuk ke dalam indeks LQ45.
- heuristik: terlalu padat angka (3): **30** dari **45** saham masuk kasta puncak IDX30.
### 2026-12-18-d7 trading_ai [clay] hook:4 pembawaan:4 materi:5 tampilan:3 kalimat:4 alur:5
- hook: Frame pertama menggunakan teks 'Coba bayangkan' yang terpotong dan kurang kuat menahan jempol tanpa konteks visual yang langsung menohok.
- pembawaan: Gaya visual clay cukup menarik, namun transisi teks dan grafik statistik terasa terlalu cepat dibaca.
- tampilan: Teks subtitle bawah sering kali terpotong atau terlalu dekat dengan batas bawah layar (safe area), mengganggu keterbacaan.
- tampilan: Box hitam statistik menutupi sebagian besar latar belakang clay 3D secara kaku sehingga visual terasa repetitif.
- kalimat: Penggalan kalimat pada adegan akhir 'Penjual bot dan' menggantung tanpa kejelasan langsung di layar.
- kalimat: Sekali kena batas stop, rugi 3% modal.
- kalimat: Penjual bot dan biaya transaksi yang untung.
### 2026-12-17-r1 dana_darurat [None] hook:4 pembawaan:5 materi:4 tampilan:3 kalimat:4 alur:4
- hook: Kalimat pertama 'Pengeluaranmu Rp6.000.000 sebulan, aman?' cukup relevan, namun kurang memberikan taruhan ekstrem atau rasa penasaran yang mendalam bagi audiens yang sudah paham dasar investasi.
- materi: Angka kelipatan dana darurat (3x, 6x, 12x) sudah umum diketahui audiens yang paham investasi, kurang menyajikan fakta baru yang berlawanan dengan intuisi.
- tampilan: Terdapat teks pada frame bawah seperti 'turun.' dan 'menunggu' yang terpotong di bagian bawah layar atau bertumpuk dengan elemen visual.
- tampilan: UI kotak hijau 'Rp18 juta.' pada frame ketiga menutupi sebagian objek visual karakter di bawahnya.
- kalimat: Penggunaan rujukan kata 'ini' pada kalimat 'ini bikin' kurang jelas merujuk pada kebiasaan yang mana tanpa konteks kalimat sebelumnya.
- alur: Transisi dari pembahasan angka patokan dana darurat ke kriteria tempat penyimpanan terasa agak melompat langsung tanpa jembatan narasi yang mulus.
- kalimat: ini bikin
- kalimat: Terakhir, pastikan nilainya tetap aman, tidak gampang turun.
- CACAT TAMPILAN BERAT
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
