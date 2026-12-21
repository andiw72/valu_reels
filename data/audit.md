# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 33. Skor rata-rata 20 terakhir (1-5): hook 3.6, pembawaan 4, materi 3.85, tampilan 3.3, kalimat 3.8, alur 3.95
Prioritas perbaikan: tampilan, hook, kalimat

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Hindari pemenggalan kalimat yang menggantung antar frame agar penonton tidak perlu menebak kata sambungnya.; Hindari menutup breakdown valuasi dengan wejangan normatif; tutup dengan rangkuman angka atau katalis spesifik emiten.
- Dijeda dari pilihan: {"pembuka": ["klaim"], "penutup": ["loop"], "nada": ["hangat"], "belokan": ["pelaku_tak_terduga"], "caption": ["satu_cerita"]}

## Backlog visual/audio (dikerjakan riset harian)
- Pastikan posisi teks subtitle berada di area aman (safe zone) dan tidak terpotong di bagian bawah frame.
- Selaraskan jenis musik latar dengan tingkat serius topik investasi agar tidak terkesan terlalu santai.
- Gunakan frame penutup untuk merangkum perbandingan angka akhir (harga kini vs harga wajar), bukan kartu kosong bertuliskan 'Simpan ini'.
- Pastikan seluruh teks metadata kartu diperiksa agar tidak meloloskan tanggal template/placeholder di masa depan.
- Pastikan ukuran font pada angka-angka penting di grafik lebih besar agar nyaman dibaca tanpa harus menjeda video.
- Hindari menempatkan teks penting atau footnote terlalu dekat dengan tepi bawah layar agar aman dari UI Reels.
- Pastikan pemenggalan teks per frame berdiri sebagai satu kesatuan frasa yang utuh agar mudah dibaca sekilas tanpa terpotong aneh.
- Hindari pengulangan frame atau teks yang sama persis di akhir video agar tetap memberikan nilai tambah.
- Hindari menampilkan kartu grafis angka yang sama di beberapa frame berurutan agar alur visual terasa terus bergerak maju.
- Tampilkan grafik data pasar atau visualisasi perbandingan alih-alih mempertahankan latar karakter statis sepanjang video.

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

## QC dan skor vs views (Spearman, n=24)
- lufs: -0.16
- durasi: -0.08
- avg_watch: 0.56
- hook: 0.19
- pembawaan: 0.31
- materi: 0.13
- tampilan: 0.24
- kalimat: 0.11
- alur: 0.29

## Temuan per reel (terbaru dulu)
### 2026-12-20-r8 wapres_lhkpn [blueprint] hook:3 pembawaan:4 materi:3 tampilan:4 kalimat:4 alur:3
- hook: Hanya menyebut nominal dan ajakan bedah LHKPN standar tanpa ada misteri, anomali, atau taruhan yang menghentikan jempol.
- hook: Visual frame pembuka terasa hampa karena hanya menampilkan kartu kecil bertuliskan 'Babak 1'.
- pembawaan: Tempo dan visual cenderung datar tanpa aksen grafis penekan pada titik balik angka utang/aset.
- materi: Bagi penonton yang paham investasi, kesimpulan 'kekayaan bersih = aset - utang' terlalu mendasar dan normatif.
- materi: Tidak ada bedah mekanisme mendalam mengapa porsi surat berharga begitu dominan dibanding aset lainnya.
- tampilan: Frame 1 dan 2 menyisakan terlalu banyak ruang kosong di tengah layar sebelum kartu rincian muncul.
- kalimat: Pernyataan 'Bentuknya mirip simpanan saham kamu' terlalu menyederhanakan aset kepemilikan bisnis pada LHKPN pejabat.
- alur: Janji hook 'bedah LHKPN' terputus prematur di frame 6, lalu mendadak berganti topik menjadi tutorial menghitung aset pribadi.
- alur: Pelajaran di akhir tidak menjawab tuntas rasa penasaran audiens terhadap profil kekayaan tokoh yang diangkat.
- kalimat: Bentuknya mirip simpanan saham kamu.
### 2026-12-12-a checklist_checkout_promo [None] hook:2 pembawaan:3 materi:2 tampilan:3 kalimat:3 alur:2
- hook: Frame 1 tidak memiliki teks headline di bagian atas sehingga layar terlihat kosong dan gagal memicu rasa penasaran dalam 3 detik pertama.
- hook: Kalimat pembuka 'Dinda, jangan borong belanjaan 12.12' terdengar seperti teguran personal tanpa taruhan atau masalah finansial yang relevan bagi audiens umum.
- pembawaan: Animasi visual di paruh kedua video (frame 6-9) monoton hanya menampilkan karakter berdiri, kurang menjaga retensi tontonan.
- pembawaan: Format checklist statis terasa datar tanpa variasi visual yang memperlihatkan contoh riil diskon palsu.
- materi: Daftar checklist yang disajikan (cek ongkir, tunda sehari) adalah nasihat klise/normatif tanpa bedah mekanisme psikologi marketing atau data yang mengejutkan.
- materi: Kurang mendalam untuk audiens yang sudah paham dasar investasi, tidak ada perspektif 'opportunity cost' yang berbobot.
- tampilan: Teks disclaimer 'Informasi umum. Bukan nasihat keuangan' bertabrakan langsung dengan tubuh karakter di frame 6 hingga 9.
- tampilan: Frame 1 tampak sepi tanpa overlay grafis yang mempertegas topik Harbolnas/diskon.
- kalimat: Transisi kalimat 'Tapi ternyata, Dinda berhasil menahan diri' mendadak mengubah sudut pandang dari instruksi praktis menjadi cerita fiktif.
- kalimat: 'Dia menghapus barang tanpa kebutuhan jelas' terasa kaku dan tidak natural sebagai bahasa percakapan harian.
- alur: Struktur berantakan: checklist teknis nomor 1-5 tiba-tiba diputus oleh dongeng resolusi karakter Dinda di adegan 3.
- alur: Penutupan kembali lagi ke wejangan umum ilusi diskon palsu setelah sebelumnya narasi cerita Dinda sudah dianggap selesai.
- kalimat: Tapi ternyata, Dinda berhasil menahan diri.
- kalimat: Dia menghapus barang tanpa kebutuhan jelas.
### 2026-12-11-b tren [None] hook:2 pembawaan:3 materi:2 tampilan:3 kalimat:3 alur:3
- hook: Kalimat pembuka 'Putri kaget lihat harga emas turun' terlalu kekanak-kanakan dan tidak memberi taruhan finansial yang relevan.
- hook: Visual frame pertama tidak menyajikan kontras tajam atau elemen visual mengejutkan yang mampu menghentikan jempol.
- pembawaan: Gaya visual karakter voxel 3D terasa terlalu kartunis dan kurang selaras dengan topik penurunan harga komoditas serius.
- pembawaan: Monoton secara visual karena 9 frame hanya mengulang sudut pandang ruangan yang sama di depan jendela hujan.
- materi: Materi hanya menyajikan nasihat normatif DCA (beli rutin, jangka panjang) yang sudah umum diketahui oleh audiens investasi.
- materi: Tidak menjelaskan mekanisme fundamental mengapa Antam turun Rp45.000 atau harga dunia anjlok 2,80%.
- tampilan: Subtitle kata per kata di area tengah bawah kerap bertumpuk langsung di atas badan karakter kuning.
- tampilan: Frame terasa repetitif tanpa adanya grafik harga riil atau data pergerakan pasar yang memperjelas angka.
- kalimat: Logika kalimat 'Apa ini pertanda dompet kamu aman?' janggal dan membingungkan konteks penonton saat harga komoditas jatuh.
- kalimat: Kalimat 'Langkah ini jaga kondisi finansial kamu' terasa kaku dan formal tanpa daya persuasi.
- alur: Alur melompat dari berita penurunan harga harian langsung ke tips dasar menabung tanpa menyajikan konflik atau belokan argumen.
- alur: Resolusi akhir tidak menjawab pertanyaan di hook awal mengenai apakah dompet penonton aman atau terancam.
- kalimat: Apa ini pertanda dompet kamu aman?
- kalimat: Langkah ini jaga kondisi finansial kamu.
- kalimat: Apakah kamu tertarik beli emas saat turun, tulis di komen.
### 2026-12-20-d3 pajak_dividen [nyata] hook:4 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- hook: Teks awal terpotong kata per kata ('Dividen saham' lalu 'tidak'), membuat pembaca harus menebak kalimat utuh di detik pertama.
- tampilan: Teks di bagian bawah terlalu dekat dengan batas aman (safe zone) dan kadang menimpa elemen visual latar.
- kalimat: Dividen saham kena pajak 10%. Banyak yang tidak tahu bisa nol.
### 2026-12-20-r7 rupiah_2027 [nyata] hook:4 pembawaan:5 materi:4 tampilan:3 kalimat:5 alur:5
- hook: Frame pertama langsung menampilkan angka proyeksi yang kuat, namun kalimat pembuka bisa dibuat lebih menantang asumsi penonton agar jempol benar-benar terkunci.
- materi: Materi sudah relevan dengan proyeksi makro, namun mekanisme mitigasi risiko (poin aksi) masih bersifat normatif dan umum.
- tampilan: Teks subtitle di bagian bawah (seperti pada frame 'Kuartal satu') terpotong dan bertabrakan dengan elemen latar belakang sehingga sulit dibaca dengan cepat.
- tampilan: Beberapa frame menampilkan kotak UI yang terlalu mendominasi ruang visual sehingga terkesan padat.
- kalimat: Kuartal satu Rp18.800, kuartal dua Rp19.300.
- CACAT TAMPILAN BERAT
### 2026-12-12-c rupiah_2027 [None] hook:4 pembawaan:3 materi:3 tampilan:3 kalimat:3 alur:3
- hook: Penyebutan tokoh fiktif 'seperti Andi' di detik pertama mengurangi urgensi personal dan keterkejutan penonton terhadap angka Rp19.500.
- pembawaan: Visual karakter voxel dan latar kamar statis berulang selama 85 detik tanpa variasi shot, menimbulkan kebosanan visual.
- materi: Topik makro kurs rupiah hanya diselesaikan dengan tips budgeting normatif (pangkas langganan, siapkan dana cadangan) tanpa membahas instrumen lindung nilai (hedging) yang relevan bagi investor.
- tampilan: Kartu 'US$100 JADI Rp1.950.000' muncul berulang di frame 5, 6, dan muncul kembali di frame 8 saat narasi sudah berganti membahas tabungan.
- tampilan: Ukuran kartu overlay terlalu besar dan kerap menutupi kepala karakter di beberapa frame.
- kalimat: Poin tips 'Ketiga, panik nggak turunkan kurs, cuma bikin capek' tidak memberikan aksi konkret dan terasa membuang durasi.
- alur: Durasi 85 detik terlalu panjang karena babak solusi berputar di ide yang sama (cek pengeluaran, tabung di awal) dari adegan 4 hingga 6.
- kalimat: Dompet Andi teriak tunggu, belanja harian bisa kena.
- kalimat: Ketiga, panik nggak turunkan kurs, cuma bikin capek.
- heuristik: terlalu padat angka (4): Akhir kuartal 1 **Rp18.800**, lalu kuartal 2 **Rp19.300**.
### 2026-12-12-j simpanan_timpang [None] hook:4 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- hook: Kalimat pertama 'Saldo kebanyakan orang cuma Rp1,7 juta' cukup menarik, tapi kurang memberikan taruhan atau rasa penasaran yang mendesak untuk melanjutkan ke frame berikutnya.
- tampilan: Terdapat pengulangan teks 'Simpanan ini.' pada frame terakhir di lembar visual yang membuat layar terasa mubazir.
- kalimat: Simpanan ini.
### 2026-12-12-f rapikan_2027 [None] hook:4 pembawaan:5 materi:3 tampilan:4 kalimat:3 alur:3
- materi: Penyampaian 5 langkah keuangan dalam 60 detik terlalu padat sehingga materi terasa seperti daftar normatif yang terburu-buru.
- materi: Kurang ada fakta yang benar-benar berlawanan intuisi karena langkah-langkah yang dibagikan sudah sangat umum diketahui.
- kalimat: Kalimat '4 langganan Rp65.000 per bulan jadi Rp3.120.000' kurang jelas perhitungannya tanpa merinci jumlah langganan di awal kalimat.
- kalimat: Pemenggalan teks di layar seperti 'tabungan dan' dan 'gajian turun.' membuat sebagian kalimat menjadi terpotong konteksnya.
- alur: Terlalu banyak poin (5 langkah) membuat alur terpecah dan bergegas di bagian tengah, mengurangi fokus pada puncak pesan.
- alur: Transisi dari pembahasan dana darurat langsung melompat ke pelunasan utang dan pemisahan rekening tanpa benang merah yang mengikat.
- kalimat: 4 langganan Rp65.000 per bulan jadi Rp3.120.000.
- kalimat: Tiga, lunasi dulu utang yang bunganya besar.
- kalimat: Nah, bagian kelima ini yang sering kelewat.
- heuristik: terlalu padat angka (3): **4 langganan** Rp65.000 per bulan jadi **Rp3.120.000**.
- heuristik: terlalu padat angka (3): Biaya **Rp6.000.000**, simpan **Rp18.000.000** untuk 3 bulan.
### 2026-12-12-i simpanan_timpang [None] hook:4 pembawaan:5 materi:5 tampilan:3 kalimat:4 alur:4
- hook: Kalimat pembuka sudah kuat dengan data mengejutkan, tetapi frame pertama menampilkan teks yang terpotong secara visual.
- tampilan: Terdapat teks footnote di bagian bawah yang terlalu kecil dan berisiko terpotong antarmuka aplikasi Reels.
- tampilan: Beberapa frame memiliki kombinasi elemen visual yang terlalu statis dan kurang dinamis untuk mempertahankan retensi.
- kalimat: Ada frasa rujukan yang agak menggantung seperti 'Simpan ini' tanpa langsung memperjelas objek yang dimaksud pada awal kalimat.
- alur: Transisi dari data makro ke tips praktis di bagian akhir terasa sedikit melompat tanpa jembatan narasi yang mulus.
- kalimat: Padahal uang di bank Rp10.330 triliun, ke mana?
- kalimat: Intinya, Simpan ini.
- heuristik: terlalu padat angka (3): Dari **682,06 juta** rekening, **675 juta** di bawah Rp100 juta.
- heuristik: terlalu padat angka (3): Saldo **Rp5 miliar** ke atas pegang **58,34%**: Rp6.026,7 triliun.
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
