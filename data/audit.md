# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 39. Skor rata-rata 20 terakhir (1-5): hook 3.7, pembawaan 4.15, materi 3.95, tampilan 3.7, kalimat 4, alur 4.1
Prioritas perbaikan: tampilan, hook, materi

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Hindari pemenggalan kalimat yang menggantung antar frame agar penonton tidak perlu menebak kata sambungnya.; Hindari menutup breakdown valuasi dengan wejangan normatif; tutup dengan rangkuman angka atau katalis spesifik emiten.; Gunakan perumpamaan yang lebih dekat dengan keseharian penonton keuangan agar konsep valuasi langsung masuk dalam satu detik.
- Dijeda dari pilihan: -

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
- kategori: 'simulasi' dipakai 9/14 reel terakhir

## QC dan skor vs views (Spearman, n=30)
- lufs: 0.11
- durasi: -0.15
- avg_watch: 0.5
- hook: 0.36
- pembawaan: 0.41
- materi: 0.33
- tampilan: 0.43
- kalimat: 0.31
- alur: 0.45

## Temuan per reel (terbaru dulu)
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
### 2026-12-20-d2 volatility_drag [dunia] hook:5 pembawaan:4 materi:5 tampilan:4 kalimat:5 alur:5
- pembawaan: Musik ceria kurang pas dengan narasi yang membahas kerugian dan jebakan investasi.
- tampilan: Terdapat teks latar belakang transparan yang agak bertumpuk dengan teks utama di beberapa frame sehingga sedikit menurunkan kenyamanan baca.
- heuristik: terlalu padat angka (3): Modal **Rp100.000.000** turun **20%**, lalu naik **20%**.
### 2026-12-20-d1 pinjol_setahun [dunia] hook:5 pembawaan:5 materi:5 tampilan:5 kalimat:5 alur:5
- heuristik: terlalu padat angka (3): Pinjam **Rp1.000.000** selama 90 hari, biayanya **Rp270.000**.
### 2026-12-20-d2 volatility_drag [dunia] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Terdapat teks latar belakang transparan yang agak bertumpuk dengan teks utama di beberapa frame.
- tampilan: Elemen visual bola emas berada terlalu dekat dengan garis batas atas area aman.
- heuristik: terlalu padat angka (3): Modal **Rp100.000.000** turun **20%**, lalu naik **20%**.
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
