# Audit ideal reel (pipeline/audit.py)

Reel teraudit: 65. Skor rata-rata 20 terakhir (1-5): hook 4, pembawaan 4.15, materi 4.2, tampilan 3.6, kalimat 4.15, alur 4.2
Prioritas perbaikan: tampilan, hook, pembawaan

## Keputusan yang dipasang otomatis
- Pelajaran naskah (masuk prompt): Gunakan perbandingan yang lebih membumi untuk angka valuasi ekstrem agar langsung masuk akal di 3 detik pertama.; Gunakan hook berupa fakta mengejutkan atau pertanyaan provokatif yang menantang asumsi umum, bukan sekadar masalah keuangan dasar.; Gunakan perbandingan analogi sehari-hari yang sangat dekat dengan penonton pada 3 detik pertama untuk mempercepat pemahaman.; Gunakan tanggal atau skenario nyata masa lalu untuk membangun urgensi yang instan pada 3 detik pertama.; Pertahankan format penjelasan berbasis data matematis yang kontraintuitif seperti ini untuk menjaga retensi penonton.
- Dijeda dari pilihan: {"struktur": ["kerangka"], "visual": ["sinema3d", "clay"]}

## Backlog visual/audio (dikerjakan riset harian)
- Gunakan latar musik yang bernada netral atau sedikit serius untuk topik kerugian matematika investasi.
- Pastikan teks transparan di latar belakang tidak mengganggu kejelasan teks utama.
- Pastikan visual angka perbandingan utama (seperti selisih 97%) dibuat lebih kontras dan menonjol agar langsung terbaca.
- Atur hierarki tata letak agar kartu informasi atau teks pop-up tidak menutupi wajah atau badan karakter utama.
- Pastikan elemen grafik infografis tidak menutupi karakter atau terlalu dekat dengan batas tepi layar.
- Pastikan ukuran teks penjelas dan rumus memiliki kontras yang tinggi dan ukuran yang terbaca di layar ponsel.
- Optimalkan pembagian ruang vertikal 9:16 agar tidak meninggalkan area kosong besar di antara grafik dan teks subtitle.
- Pastikan semua elemen kartu dan teks utama berada di dalam area aman (safe zone) agar tidak terpotong.
- Hindari transisi yang membuat dua kartu data bertumpuk, jaga kontras subteks, dan pastikan semua poin di layar ikut dibahas di narasi.
- Pastikan teks di dalam layar sinkron dengan kalimat narasi saat itu serta cek batas atas frame agar komponen antarmuka tidak terpotong.

## Variasi
- struktur: 'kerangka' dipakai 11/14 reel terakhir
- visual: 'sinema3d' dipakai 10/14 reel terakhir
- kategori: 'simulasi' dipakai 11/14 reel terakhir
- kategori: 'simulasi' 3 reel berturut-turut

## QC dan skor vs views (Spearman, n=54)
- lufs: 0.12
- durasi: 0.03
- avg_watch: 0.56
- hook: 0.3
- pembawaan: 0.4
- materi: 0.34
- tampilan: 0.44
- kalimat: 0.4
- alur: 0.41

## Temuan per reel (terbaru dulu)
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
### 2026-12-27-x3 pajak_marketplace [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Terdapat sedikit penumpukan elemen teks dan kartu di beberapa frame tengah yang agak padat dibaca secara cepat.
- heuristik: terlalu panjang (19 kata): Tiap awal tahun pajak harus dikirim lagi, jadi surat yang dikirim tahun 2026 tidak berlaku lagi mulai **Januari 2027**.
### 2026-12-26-x2 asing_jual [sinema3d] hook:5 pembawaan:5 materi:5 tampilan:4 kalimat:5 alur:5
- tampilan: Ada sedikit penumpukan teks di frame awal saat kalimat 'pembelinya investor lokal' muncul di atas teks lain.
- tampilan: Teks di bagian bawah pada beberapa frame terlihat terlalu dekat dengan batas aman layar.
- heuristik: terlalu padat angka (3): Dari tiap **Rp100** yang dijual, **Rp93** dibeli lagi oleh asing, sisanya **Rp7** oleh investor lokal.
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
