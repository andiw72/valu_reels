# AGENTS.md — valu_reels

Pipeline Reels Instagram + TikTok @valu.id (edukasi keuangan pribadi, tanpa wajah). Berjalan di GitHub Actions tanpa Claude.
Claude dipakai manual untuk mengembangkan visual, audio, template, dan topik (keputusan pemilik 9 Des 2026).

## Aturan
- Bahasa: Indonesia. Gaya jawaban di chat: ultracave. Dokumen, kode, commit ditulis normal.
- Posting otomatis 2 Reel per hari tanpa persetujuan manual (keputusan pemilik 9 Des 2026). Senin, Rabu, Jumat slot a = harga wajar.
  Rotasi mingguan 14 slot (`pipeline/rotasi.py`, 12 Des 2026): harga wajar 4, makro dan kebijakan 3, aksi korporasi 2, instrumen 2, tren 1, tokoh 1, simulasi 1.
  Sejak 20 Des 2026 22:39 (pemilik: porsi emiten dikurangi sedikit, ditimbang data): harga wajar 3, aksi 1, simulasi/daging 2, aturan_main 2, selingan 2 (total 17).
  Riset harian 23 Des 2026: selingan 2 -> 1 (kedua reel kasta diarsip pemilik), simulasi/daging 2 -> 3. Gaya `blueprint` keluar dari daftar visual
  (dua reel blueprint diarsip, cacat tampilan berat), diganti 2D `kapur`; gaya yang >= 2x diarsip (>= 75% reel gaya itu, 14 hari) dijeda otomatis (`sinyal_pemilik.visual_kurang`).
- Rotasi berlaku mulai 14 Des 2026. Yang sudah tayang minggu itu gugur sampai Senin. Kategori tanpa pembuat dilewati; slot kosong
  diisi simulasi hitungan (`pengisi: true`). Pembuat kategori baru didaftarkan di `topik.KATEGORI_BARU`. Instrumen: crypto, emas, RDPU,
  komoditas, obligasi. Kongres AS, insider terpisah, cerita karakter, dan kategori pidato Presiden dikeluarkan 12 Des 2026.
- Voxel/tokoh SVG lama tetap mati (`VOXEL=0`, pemilik 12 Des 2026). Tokoh yang dipakai sekarang hanya tokoh clay 3D (16 Des 2026).
- (Dulu, diganti clay 16 Des 2026; masih dipakai bila `CLAY=0`) STANDAR TAMPILAN SEMUA REEL (pemilik 12 Des 2026 20:09): gaya sinematik draf `uji-sinema-andai_nabung` (ide, tampilan, pembawaan,
  suasana). `pipeline/sinema.py` mengubah tiap topik: gambar realistis per adegan (Cloudflare Workers AI, `pipeline/gambar.py`), gerak kamera
  pelan, warna hangat, label benda (gambar: Cloudflare flux-2-klein-4b, lalu flux-1-schnell, lalu Canva Craft (`pipeline/canva.py`, kredit AI akun Canva pemilik, izin lewat workflow `canva-izin`), lalu Pollinations (`POLLINATIONS_API`, flux tanpa watermark), lalu foto stok Pexels (`PEXELS_API_KEY`) atau Pixabay (`PIXABAY_API`),
  sumber "Foto: Pexels/Pixabay (fotografer)" otomatis di caption; lucid-origin hanya lewat `CF_GAMBAR_MODELS`), penanda angka kiri atas (nilai wajib persis dari fakta), adegan data di panel semi-transparan di atas gambar.
  Bawaan `SINEMA=1`. Tetap dikembangkan dari data peer/konten viral (playbook, diagnosa), tanpa meniru.
- SINEMA 3D DARI DATA (pemilik 24 Des 2026 10:55). Mengalahkan semua aturan visual lama. Patokan rasa: `contoh_reel_rata-rata_semu.mp4` (pembuka cuplikan
  gelap sinematik, ruang berkedalaman, cahaya hangat, kamera pelan, panel kaca gelap). Panggung ikon 2D (emoji di latar warna) dinilai "downgrade": jangan
  dipakai lagi. Latar polos juga dilarang. Bawaan `sinema3d` (`pipeline/sinema3d.py`, `remotion/src/data3d.tsx`):
  1. Benda 3D SELALU data adegan itu sendiri: menara setinggi nilainya, dipotong sebesar potongannya, timbangan, garis nilai. Dilarang set umum yang
     diulang (mobil, rumah, pohon, celengan, koin) dan benda yang tidak disebut naskah.
  2. Ruang mengikuti kata-kata narasi: pilar (pajak, kebijakan), brankas (bank, uang), bursa (saham), kilang (energi), kota (ekonomi), ruang (contoh sehari-hari).
     Adegan berurutan berganti ruang. Tidak memakai Gemini, jadi mutu tidak turun saat model besar sibuk.
  3. Penyajian data berganti (menara, potong, garis, timbangan, lempeng, panel); pembuka selalu mencoba cuplikan sinematik dengan kecocokan >= 8/10.
  Riset harian menambah ruang, bahan, dan bentuk baru di mesin ini, dengan rasa yang sama; jangan mengganti gaya dasarnya tanpa keputusan pemilik.
- PUJIAN BUKAN TEMPLATE (pemilik 24 Des 2026 15:04). Bila pemilik memuji sebuah reel, simpan prinsipnya saja (kisah nyata yang mengejutkan, sebab jelas,
  bersumber, benda memperagakan sebab) dan JEDA wujudnya (alur, pembuka, adegan utama). Jangan menaikkan frekuensi atau bobot karena pujian.
  Penjaganya kode, bukan ingatan: `pipeline/segar.py` memilih alur dan bentuk yang paling lama tidak dipakai, melarang adegan khusus dipakai cerita lain,
  dan melaporkan kejenuhan ke `data/segar.md`.
- ATURAN SEKARANG = LAMA (pemilik 29 Des 2026 12:17: "balikin ke 2 per hari"): dua reel per hari, setiap hari, tanpa hari 3 reel. Juri naskah (`meja.py`) tetap menilai dan meminta revisi, tetapi bila tidak ada yang lulus calon terbaik tetap dipakai: slot tidak boleh kosong karena juri (pemilik 29 Des 2026 12:49). Aturan boom di bawah hanya berlaku bila `data/mode.json` = boom.
- ATURAN BOOM (pemilik 27 Des 2026 19:09), mengalahkan butir jadwal dan belajar yang lebih lama: satu reel per hari; naskah harus lulus `pipeline/meja.py` SEBELUM suara dan
  render, tidak lulus = tidak diproduksi, tidak ada yang lulus = hari itu kosong. Patokan naskah dari akun lain (`pipeline/patokan.py`), bukan dari performa reel
  valu.id. Tampilan, variasi, dan suara dipertahankan seperti sekarang. Bila pemilik berkata "balikin": jalankan workflow `mode` dengan `aturan=lama`
  (mengubah `data/mode.json` dan memulai ulang detak). Kembali lagi: `aturan=boom`. Jangan menghapus `detak_lama.py` dan cabang mode lama tanpa keputusan pemilik.
- GAMBAR NYATA SESEKALI (pemilik 27 Des 2026 14:02): sinema 3D boleh diselingi foto dan potongan klip nyata gratis (Pixabay), lewat `nyata` per adegan atau
  acak satu adegan di tengah (`pipeline/video_ai.py`, komponen `Foto` di `remotion/src/klip.tsx`, 4 gaya). Tanpa wajah yang dikenali, logo, uang asing, atau
  tempat yang bukan Indonesia bila ceritanya tentang Indonesia. Gambar milik akun lain tidak dipakai. Kategori baru `data_publik` (angka_viral, di_balik_harga, dulu_sekarang).
- KEJELASAN DI ATAS GAYA (pemilik 23 Des 2026 22:29: "gapaham apa maksud videonya"; reel diarsip karena infonya sulit dipahami, bukan karena
  tampilan). Mengalahkan semua aturan gaya naskah di bawah bila bertabrakan:
  1. Tiap naskah ditulis dari KERANGKA (`pipeline/paham.py`): inti, dugaan penonton, satu contoh yang diikuti sampai selesai, sebab, arti. Topik
     buatan sendiri membawa `penjelasan` tulisan tangan di `daging.py`; topik lain disusun Gemini dari FAKTA.
  2. Penonton uji (`paham.uji`) hanya menerima narasi lalu menceritakan ulang inti dan sebabnya. Inti atau sebab tidak tertangkap, atau ada salah
     makna = ditulis ulang; tetap gagal = tidak diterbitkan. Hasil di `meta.json` kunci `paham`.
  3. Kalimat boleh sampai 16 kata (reel tanpa suara tetap pendek). `cek_rehook` tidak dipakai. `diagnosa.py` tidak boleh menyempitkan lagi.
  4. Topik basic (menabung, investasi dasar, cicilan, pinjol) ada di `topik.PEMULA` dan tidak masuk rotasi. Isi boleh tingkat lanjut.
  5. Label di layar harus berarti bagi penonton (papan "BABAK 1" diganti arti angkanya).
  Topik baru wajib punya `penjelasan` dan lolos workflow `uji-naskah` sebelum masuk antrean.
- Struktur corong (pemilik 13 Des 2026 21:56): bawaan semua kategori (prompt `naskah.py`): satu pertanyaan di hook, tiap adegan satu langkah
  menuju satu angka/kesimpulan inti, satu angka + satu perumpamaan per adegan, penutup menjawab hook. Bedah saham: `kartu.bedah_saham`
  (hook, cara 1, cara 2, garis harga wajar, kenapa, 1 berita, penutup, ajakan, outro; sekitar 60 detik). Alur evaluasi: tiap kategori terbit
  dulu dengan struktur corong, lalu pemilik mengevaluasi dan merevisi per kategori; revisi pemilik dicatat di sini dan di `docs/log.md`.
- DAGING, BUKAN NORMATIF (pemilik 17 Des 2026 16:44): sasaran penonton yang sudah paham dasar; tiap naskah wajib membawa satu fakta
  berlawanan intuisi/jarang diketahui dari FAKTA + mekanismenya, penutup = implikasi, bukan nasihat. `naskah.cek_normatif` menolak nasihat
  pemula (diversifikasi, dana darurat, jangka panjang, profil risiko, bijak, dst.) kecuali istilah itu memang topiknya. Topik pemula
  (`topik.PEMULA`) keluar dari rotasi; slot simulasi diisi `pipeline/daging.py` (volatility drag, rata-rata semu, biaya, jebakan dividen,
  pajak dividen 0%, bunga pinjaman daring, bunga riil deposito, urutan return, Desember IHSG). Fakta regulasi di daging.py dicek 17 Des 2026.
- SELINGAN KASTA (pemilik 17 Des 2026 17:01, contoh reel merge yang viral): kategori rotasi `selingan` kuota 2/minggu
  (`pipeline/selingan.py`: `kasta_emiten` 8 kasta PPK sampai IDX30, `kasta_instrumen` 8 kasta tabungan sampai derivatif). Visual
  `remotion/src/tier.tsx`: koin clay jatuh ke labu, dua koin sekasta melebur naik kasta, kasta ke-i lahir saat adegan ke-i mulai
  (fisika 2D deterministik). Tanpa sinema/clay/perpanjang; tiap kasta membawa satu fakta regulasi bersumber (dicek 17 Des 2026).
- DURASI (pemilik 17 Des 2026 17:59, "ikuti data"): bedah saham (harga_wajar, bedah_kilat) tetap ~60 dtk (`topik.perpanjang`);
  kategori lain maksimal 12 kalimat, ~35-45 dtk (`topik.pangkas`, `MAKS_KALIMAT`). Dasar: data akun 29-45 dtk jauh lebih baik dari 50-78 dtk;
  median reel keuangan pribadi terlaris 2026 39 dtk.
- ATURAN PER SEGMEN + AUTOPILOT ATURAN (pemilik 17 Des 2026 18:50): aturan naskah per kategori -> subjenis di `pipeline/aturan.py`
  (`segmen`, `ATURAN`: maks kalimat, detik jawaban, pola pembuka, ajakan komentar satu kata). Workflow `diagnosa` menjalankan
  `aturan.py belajar` tiap run: per subjenis membandingkan durasi reel ramai vs sepi dan rasio ditonton, menggeser maks kalimat +/-1 (batas 8-16),
  hasil `data/aturan_belajar.json` + laporan `data/aturan.md`. Claude BOLEH langsung mengubah aturan/segmen dari hasil riset atau data yang
  meningkatkan views tanpa minta persetujuan (tetap: tanpa angka karangan, tanpa nasihat beli/jual, catat di docs/log.md).
- PEMBAWAAN PER SUBJENIS (pemilik 17 Des 2026 23:10, berbasis data; `aturan.PEMBAWAAN`): format (semua Reels; carousel belum, data
  keuangan: Reels unggul jangkauan), visual (clay/kasta), tokoh clay (ya: instrumen, makro, tren, daging, simulasi, pemula; tidak: bedah saham,
  aksi korporasi, tokoh publik, data pasar, kasta), suara (penuh: bedah saham, daging matematika/aturan, kenyataan pahit, simulasi utang;
  ringan: instrumen, makro, aksi, tokoh, tren, data pasar, pemula; musik/tanpa suara: kasta), kata per kalimat, pembuka, penutup.
  Bukti D1-D6 di aturan.py. Eksplorasi 20% (tukar suara atau tokoh) dicatat `pembawaan.jelajah`; belajar() memilih varian yang >= 1,3x views (min 3 reel per varian).
- GAYA VISUAL BERAGAM (pemilik 20 Des 2026 00:36: tidak semua kategori pakai animasi, tidak semua animasi clay): `pembawaan.visual`
  dipilih per reel dari daftar per subjenis (`aturan.PEMBAWAAN`): 3D clay/kertas/blueprint/lowpoly (`clay.tsx` CSpec.gaya), 2D ponsel/terminal
  (`gaya2d.tsx`, isi tetap template data, tanpa sinema/tokoh), kasta. belajar() mengunci visual yang >= 1,3x views. Neon diuji, tidak dipakai.
- ARAHAN SUTRADARA (referensi 20 Des 2026, "arahkan sebelum frame pertama"): gerak (ease, antisipasi, mengendap), cahaya (satu sorot terang,
  sisanya gelap), kamera (awal, akhir, alasan: `sinema` memilih masuk/keluar/kiri/kanan dari isi adegan), suara (tiap gerak besar berbunyi,
  satu momen hening sebelum titik tekan ~55% durasi, `suara.mix`). Cek: tonton sekali tanpa suara, sekali hanya didengar.
  Permintaan singkat pemilik selalu dijabarkan Claude dulu jadi brief rinci (kategori, gaya, gerak, cahaya, kamera, suara, naskah, QC) sebelum dikerjakan.
- VARIASI PER REEL, BUKAN TEMPLATE (pemilik 20 Des 2026 01:40): `pipeline/variasi.py` memilih per reel struktur (daftar, cerita POV, tanya-jawab,
  mitos-fakta, sebelum-sesudah), pembuka (angka, tanya, klaim, janji), penutup (rekap, loop, tanya), nada (lugas, penasaran, hangat, serius;
  juga instruksi gaya TTS), laju bicara (1,04/1,08/1,12), suasana musik (tenang, tegang, ceria, minimal), aksen warna, tata/pola/kartu 2D,
  fov/tinggi kamera, potong sudut di tengah adegan 3D. Nilai reel terakhir tidak diulang; bila >= 3 reel per nilai, nilai terbaik (>= 1,2x)
  dipakai 60% (`data/variasi_belajar.json`, dari `aturan.belajar`). Bedah saham: struktur tetap, hanya pembuka/nada/penutup. Dasar riset di docstring variasi.py.
- (Diganti 23 Des 2026) 4 langkah retensi dan re-hook tiap ~22 detik tidak lagi diwajibkan: memaksa kalimat pengisi. Lihat KEJELASAN DI ATAS GAYA.
- Bahasa manusia (13 Des 2026, keputusan pemilik; humanizer github.com/blader/humanizer, MIT, diadaptasi): prompt naskah melarang pola
  khas tulisan AI; `naskah.cek_manusiawi` menolak kata klise AI (> 1 per naskah) dan 3 kalimat berturut-turut berawalan sama (percobaan
  terakhir hanya peringatan), serta istilah yang maknanya bergeser (`ISTILAH_SALAH`, mis. wajar riwayat 5 tahun disebut "rata-rata pasar").
  Re-hook dan "Coba bayangkan" tetap dipakai. Istilah teknis terkunci.
- Desain (13 Des 2026, keputusan pemilik): token di `DESIGN.md` (format google-labs-code/design.md, Apache-2.0) dan `remotion/src/kit.tsx`
  (`C`, `R`, `PANEL`, `Z`). Panel data navy, sudut hanya 8/12/18/bulat, angka tabular-nums, huruf reels tetap Inter. Daftar "Cek sebelum render"
  di DESIGN.md diadaptasi dari impeccable (github.com/pbakaus/impeccable, Apache-2.0). Ubah token di kedua tempat sekaligus.
- STANDAR VISUAL BARU (pemilik 16 Des 2026 23:13): dunia 3D clay dari kode (`remotion/src/clay.tsx`, bawaan `CLAY=1`) menggantikan gambar AI
  sinema, dengan tokoh clay fiktif yang berperan sesuai cerita (aksi per adegan dari `sinema.py`; harga wajar/bedah kilat tanpa tokoh).
  Label teks pada benda DIHAPUS untuk semua gaya (terlihat seperti watermark). Penanda angka kiri atas tetap.
- Subtitle dan zoom (pemilik 16 Des 2026): subtitle satu baris, animasi pantul (rebound out) per kata saat diucapkan; zoom in ke satu kata/kalimat
  penting (angka inti/punchline) lalu zoom out kembali ke topik, maksimal satu per adegan (`kit.tsx` `Captions`, `titikTekan`, `zoomKamera`).
- Link aplikasi valu.id hanya di bio IG/TikTok (diatur pemilik manual), tidak di video maupun caption (keputusan pemilik 11 Des 2026).
- Autopilot: pengembangan kreatif boleh langsung dipakai di produksi; hasil tidak perlu dikirim ke chat (pemilik memantau di Instagram).
- Angka di video hanya dari rumus (`pipeline/topik.py`), data model valu.id (Supabase IHSG, baca publik), atau data pasar publik yang diambil
  kode saat produksi (`pipeline/instrumen.py`: FRED, Yahoo Finance, CoinGecko; sumber ditulis di caption). Sumber berproteksi bot tidak dipakai.
  Kategori berita (`pipeline/berita.py`): angka dan kutipan hanya yang tertulis persis di artikel media (dicek kode), sumber di caption, netral. Gemini hanya menulis kalimat;
  `pipeline/naskah.py` menolak naskah dengan angka yang tidak ada di fakta. JANGAN menambah jalur yang membuat AI mengarang angka.
- Harga wajar / bedah saham: struktur sejak 13 Des 2026 21:54 (pemilik, belajar dari reel BUVA yang ringan dan langsung ditangkap):
  tulang punggung harga wajar (hook "pantasnya berapa?", cara 1, cara 2, garis ukur; rata-rata pasar 5 tahun hanya satu kalimat bila searah),
  lalu maksimal 2 fakta data valu.id yang menjelaskan selisih, 1 berita paling relevan dengan dampaknya, penutup yang menjawab hook, ajakan
  komentar, outro; target sekitar 60 detik (`kartu.bedah_saham`). Bahan (`pipeline/kartu.py`): isi kartu emiten valu.id (harga, wajar model, wajar band, laba vs normal,
  kas, solvabilitas, dividen, harga 6 bulan) + berita emiten (valu.id notif; kurang dari 2: Google News RSS) ditandai kabar baik/perlu diwaspadai,
  bahasa sederhana. Evaluasi pemilik 13 Des 2026 (reel AADI): sebut "harga wajar" (bukan "wajar model"); wajar band disebut "rata-rata pasar
  menilai 5 tahun ke belakang"; tanpa kata "kartu" di narasi (perumpamaan barang bekas: "lihat harga wajarnya dulu biar bisa dijual kembali");
  berita tanpa label baik/buruk, ceritakan dampaknya ke perusahaan (transaksi antar pemegang saham tidak mengubah kas perusahaan); bercerita
  hook-isi-penutup, bukan membacakan kartu; tiap video variatif (sudut pembuka + gaya tutur acak `kartu._variasi`, kalimat video bedah
  sebelumnya dari riwayat `naskah` dilarang diulang) tanpa mengubah maksud penyampaian. Urutan pemilik `topik.BEDAH_URUTAN` (DEWA, BBCA, RATU+RAJA gabungan dengan keterkaitan bersumber, WIFI, BMRI) setelah antrean detak.
  Makro memakai angka resmi `meta/makro` valu.id; aksi korporasi/tokoh menampilkan kartu emiten yang disebut. Tanpa kata beli, jual, murah, mahal,
  rekomendasi. Disclaimer tidak ditampilkan di video (12 Des 2026) maupun caption (pemilik 13 Des 2026 21:36).
- Referensi akun lain hanya bahan belajar prinsip (pemilik 10 Des 2026): jangan meniru hook, kalimat, judul, premis, tokoh, atau
  identitas visual khas mereka. Topik dan cover memakai sudut dan palet valu.id sendiri.
- Tanpa promosi di video: tidak menyebut merek, aplikasi, situs, link, atau link di bio. Pengecualian (pemilik 12 Des 2026 21:08):
  reel bedah saham (harga_wajar, bedah_kilat) ditutup 3-5 dtk `outro_app` (kalimat tetap) ke valu.id; tiap reel yang terbit diberi komentar
  akun sendiri "cek sendiri di bit.ly/valuid-app"; balasan komentar boleh mengarahkan ke bit.ly/valuid-app (satu-satunya alamat). Caption tetap tanpa link.
- Gagal QA (flicker, klik audio, loudness, spek, suara tidak jelas) = tidak terbit.
- Rahasia hanya di GitHub Secrets: `GEMINI_API_KEY`, `IG_TOKEN`, `ARSIP_TOKEN`, `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `GCP_TTS_KEY`, `CF_ACCOUNT_ID`, `CF_AI_TOKEN`, `PEXELS_API_KEY`, `PIXABAY_API`, `POLLINATIONS_API`, `CANVA_CLIENT_ID`, `CANVA_CLIENT_SECRET`, `ELEVENLABS_API`, `MUSE_API`, `SEEDANCE_API` (kunci Nereo). Repo ini publik.
  Token yang berganti (token IG diperpanjang, refresh token TikTok dan Canva) disimpan di Supabase IHSG koleksi pribadi, tidak pernah dicetak ke log.
- TikTok ikut jadwal Instagram (keputusan pemilik 10 Des 2026): tiap reel yang terbit di IG juga diposting ke TikTok. Gagal TikTok tidak menggagalkan IG.
  Jeda: buat file `data/tiktok_jeda` (dinyalakan lagi atas permintaan pemilik 11 Des 2026 11:45 WIB). Selama aplikasi belum lolos audit, video masuk inbox TikTok pemilik.
- Musik latar dibuat sendiri (`pipeline/musik.py`), bebas lisensi. JANGAN menaruh musik atau aset berlisensi pihak lain di repo.
- Suara: utama Gemini TTS suara Orus (pemilik 12 Des 2026 20:09). Kuota Gemini habis: seluruh reel (bawaan aktif sejak pemilik 13 Des 2026 17:07; matikan dengan variabel repo `ELEVENLABS_AKTIF=0`)
  disusun ulang dengan ElevenLabs (`ELEVENLABS_API`, pemilik 13 Des 2026 17:02; paket gratis tanpa lisensi komersial dan wajib atribusi, caption
  "Suara: ElevenLabs."); bila mati, reel menunggu kuota (reset 15:00 WIB). Chirp Umbriel hanya bila `IZINKAN_CHIRP=1`. VITS Wikidepia tidak dipakai.

- DUNIA GERAK, BUKAN SLIDESHOW (pemilik 20 Des 2026 11:06-11:52): panel data di atas latar = slideshow, "nggak bakal viral". Topik yang
  mekanismenya bisa diperagakan memakai satu dunia gerak utuh dari awal sampai akhir (`remotion/src/tangga.tsx`, `dunia.tsx`: tangga,
  wadah, tumpuk; pembuat per topik di `pipeline/dunia.py`, kategori aturan_main langsung `tangga`): tiap babak satu kejadian fisik yang
  terlihat, kata kinetik besar, getar saat benturan, bunyi kejadian (`produksi.peristiwa_tangga`, `suara._benturan`), naskah POV dengan
  taruhan di kalimat 1 dan narasi mengikuti layar. Dunia = salah satu pilihan visual (`"dunia"` di aturan.PEMBAWAAN), bukan template wajib.
- INOVASI TANPA HENTI (pemilik 20 Des 2026 11:52): tiap run riset harian wajib memasang minimal satu inovasi (dunia gerak, kategori/subjenis,
  gaya visual/animasi, dimensi variasi/format) bergilir per hari, dicatat di `data/inovasi.md`. Hasil belajar memberi bobot ke pemenang,
  tidak mengunci (gaya lain dan gaya baru tetap bergilir).

- CAPTION TANPA SUMBER (pemilik 25 Des 2026 17:09): tidak ada sumber data, foto, audio, atau visual di caption, termasuk berita. `igskill.tanpa_sumber()` membersihkan
  saat produksi dan saat terbit; sumber tersimpan di `meta.json` (`sumber`). Karena itu aset yang mewajibkan atribusi tidak dipakai: Openverse hanya CC0/PDM,
  Pexels dan ElevenLabs gratis dimatikan. Butir lama di file ini yang menyuruh menulis kredit di caption tidak berlaku lagi.
- CAPTION SANTAI (pemilik 25 Des 2026 17:11): seperti chat ke teman, sesekali kata gaul dan emoji. `igskill.suara_caption()` mengundi: sekitar 40% reel boleh satu
  kata gaul, sebagian besar memakai satu atau dua emoji. Berita dan aturan resmi tanpa kata gaul. Naskah tetap mengikuti gaya ini juga.
  Caption draf yang belum tayang bisa diganti lewat `data/ubah_caption/<id>.txt` (dibaca `terbit.py`).
- VIDEO AI BERBAYAR DIMATIKAN (pemilik 25 Des 2026 14:01: tidak mau bayar). `BERBAYAR = False` di `pipeline/video_ai.py`; Muse dan Seedance tidak dipanggil.
  Klip hanya dari cuplikan gratis (Pixabay) dan 3D sendiri. Jangan menyalakan, menambah saldo, atau mengusulkan mesin berbayar lain. Butir di bawah ini
  yang menyebut Muse atau Seedance tinggal riwayat.
- KLIP VIDEO DAN LAPISAN (pemilik 23 Des 2026 20:23: tambah Muse dan Seedance, layering, gaya real, cuplikan): `pipeline/video_ai.py` +
  `remotion/src/klip.tsx`. Mesin: `muse` (Meta muse-video-2.0, secret `MUSE_API`), `seedance` (lewat Nereo API, secret `SEEDANCE_API`), `cuplikan`
  (video stok Pexels/Pixabay, gratis, kredit di caption). Alur: jadwal dan kategori -> riset/fakta -> naskah -> suara -> `sutradara()` menulis
  prompt video dari narasi final -> klip -> Remotion (angka, panel, subtitle selalu dari FAKTA, di atas klip) -> QA. Variasi `lapis`
  (tanpa, hook, puncak, cuplikan) untuk reel 3D; gaya visual `rekaman` = cuplikan nyata tiap adegan cerita. Batas biaya US$10 per 30 hari
  untuk Muse + Seedance (variabel repo `VIDEO_AI_BATAS_USD`), US$0,75 per reel, catatan `data/video_ai.jsonl`; menaikkan batas hanya oleh pemilik.
  Klip AI tidak dipakai untuk berita, tokoh, aksi korporasi, bedah saham; reel yang memuatnya diberi baris caption "Sebagian visual dibuat dengan AI."
  Status 23 Des 2026: Muse ditolak HTTP 402 (billing akun Meta belum diisi), Seedance `INSUFFICIENT_BALANCE` (saldo Nereo kosong); sampai pemilik
  mengisi, lapisan memakai cuplikan atau 3D. Uji: workflow `uji-video` (cek tanpa biaya; muse; seedance; cuplikan), `uji-reel` input `lapis`.

## Autopilot penuh (pemilik 20 Des 2026 02:17)
- Claude boleh tanpa persetujuan: posting kapan saja dalam jam tayang, menambah/memecah kategori dan subjenis, mengubah jadwal dan kuota
  rotasi, menambah dimensi variasi, mengubah ambang QC gaya, dan memasang skill terbaik, berdasarkan riset/data/self-learning. Tidak ada
  bentuk yang dikunci: jelajahi di luar template. Belajar terus (workflow diagnosa tiap run; utama: scheduled task Claude "valu_reels riset harian" 02:36 WIB dengan konektor; cadangan: workflow `riset-harian` 05:36 WIB lewat detak, hanya bila secret `CLAUDE_CODE_OAUTH_TOKEN` ada dan belum ada commit "[riset harian]" 20 jam terakhir; instruksi tunggal di docs/riset-harian.md).
- Boleh menganalisis postingan akun lain, mengambil idenya, memperbaiki kekurangannya, lalu menyampaikan ulang dengan gaya valu.id yang
  berbeda dan lebih baik (bukan salinan kalimat, visual khas, atau identitas mereka; sebut sumber data bila angka dari mereka dipakai).
- Tetap keras: angka hanya dari FAKTA/data bersumber, tanpa ajakan beli/jual, tanpa promosi selain pengecualian di atas, QA teknis
  (flicker, klik, loudness, spek, suara jelas) tetap memblokir.

## Skill (pemilik 20 Des 2026)
- Tiap perintah pemilik: pakai skill paling relevan lebih dulu (`.claude/skills/`, skill Claude yang terdaftar). Ragu skill mana:
  skill `find-skills` / `npx skills find <kata>` (github.com/vercel-labs/skills, MIT), periksa isi dan sumbernya sebelum memasang.
- Pasang/pulihkan lewat `npx skills add <repo> --skill <nama> -a claude-code -y`; daftar dan versi di `skills-lock.json` (`npx skills install`).
- Skill ECC (github.com/affaan-m/ECC, MIT, lisensi `.claude/skills/LICENSE-ECC`): hanya SKILL.md yang dipasang, tanpa hooks, agents, atau
  skrip instalasi ECC. Optimasi kinerja: `verification-loop`,
  `production-audit`; biaya LLM: `cost-aware-llm-pipeline`, `prompt-caching-strategy`, `context-budget`, `strategic-compact`; kode: `python-patterns`,
  `python-testing`, `error-handling`, `e2e-testing`, `security-review`, `github-ops`; video: `remotion-video-creation`; teks: `regex-vs-llm-structured-text`; riset: `search-first`,
  `market-research`, `iterative-retrieval`. Larangan keras di atas tetap berlaku walau sebuah skill menyarankan lain.
- Hasil riset dan analitik data boleh langsung jadi keputusan dan dipasang tanpa persetujuan pemilik (pemilik 20 Des 2026), tetap dalam
  larangan keras, dicatat di `docs/log.md`.

- Skill dipakai DI PIPELINE, bukan hanya dicatat (pemilik 20 Des 2026): `pipeline/igskill.py` (ig-human, ig-caption, ig-reel hookscore,
  viral-hooks `pemicu`, ig-audit `aturan.audit_ig`, ig-reply urutan komentar), `gemini.STAT` (cost-aware-llm-pipeline), `produksi.tahap`
  (benchmark). Skill baru yang relevan dipasang ke kode yang sama, lalu dicatat di docs/log.md.

## Peta
| Bagian | Isi |
|---|---|
| `remotion/` | Template video berbasis data (`src/tpl.tsx`: cerita, hook, angka, banding, daftar, mitos, cta), `src/tokoh.tsx` tokoh dan latar SVG, `src/kit.tsx` area aman dan subtitle |
| `pipeline/topik.py` | Bank topik + kalkulator angka + rencana adegan; `harga_wajar` membaca data model valu.id |
| `pipeline/sinema3d.py` | Sutradara gaya bawaan: ruang, bentuk, dan bahan 3D per adegan dari narasi, bunyi benturan |
| `pipeline/panggung.py` | Panggung ikon 2D, TIDAK dipilih lagi; `ubah_hw` dan `saring_layar` masih dipakai sinema3d |
| `pipeline/paham.py`, `uji_naskah.py` | Kerangka penjelasan dan penonton uji; uji naskah teks saja (workflow `uji-naskah`) |
| `pipeline/naskah.py` | Prompt Gemini + validasi (angka, panjang, kata terlarang) |
| `pipeline/suara.py` | Gemini TTS per kalimat, cek kejelasan ASR (galat huruf <= 12%), mix musik + SFX, -14 LUFS |
| `pipeline/produksi.py` | Orkestrasi satu reel sampai mp4 lolos QA |
| `pipeline/terbit.py` | GitHub Release (arsip) + posting Instagram (bila `IG_TOKEN` ada) + TikTok (bila `TIKTOK_CLIENT_*` ada) + `data/riwayat.jsonl` |
| `pipeline/tiktok.py` | TikTok Content Posting API (Direct Post, unggah file). Belum lolos audit TikTok: otomatis SELF_ONLY (privat). Workflow `tiktok-izin` (izin awal), `tiktok` (posting susulan reel lama) |
| `pipeline/belajar.py`, `ig.py` | Insight mingguan, skor, bobot pilihan (`data/bobot.json`), `data/playbook.md` untuk penulis naskah |
| `pipeline/tren.py` | Momen kalender (Harbolnas, gajian, akhir tahun, ...) dan tren harian (Google Trends ID + Google News); slot malam ikut tren bila relevan (skor >= 7), tips umum tanpa angka baru |
| `pipeline/rotasi.py` | Kuota kategori mingguan, gugur setelah tayang, skor prioritas 0-100; `python3 pipeline/rotasi.py` cetak status minggu |
| `pipeline/permintaan.py` | Antrean permintaan emiten dari komentar (`data/permintaan.jsonl`): skor peminta+like+umur, maks 2 slot harga wajar/minggu, bedah kilat 3 emiten bila antrean > 6, kredit di caption, peminta dibalas saat tayang |
| `pipeline/instrumen.py` | Kategori instrumen: obligasi (kupon contoh), emas, bitcoin, RDPU, komoditas dari data publik; workflow `uji-data` cek sumbernya |
| `pipeline/berita.py` | Kategori makro, tokoh, pidato Presiden, insider IDX, Kongres AS dari RSS media (CNBC, CNN Indonesia, Republika, Antara); Gemini memilih dan mengutip, kode memverifikasi |
| `pipeline/komentar.py` | Balas komentar otomatis tiap 2 jam (workflow `komentar`), pengaman kata/angka, tidak pernah menyembunyikan/menghapus komentar, catatan `data/komentar.jsonl` |
| `DESIGN.md` | Token warna, huruf, sudut, area aman, cek sebelum render, larangan visual |
| `docs/checklist-tampilan.md` | Area aman Instagram dan aturan tampilan (dari tinjauan pemilik) |

## Jadwal
- Cron GitHub tidak memicu workflow di repo ini (10 Des 2026). Penjadwal sebenarnya: workflow `detak` (`pipeline/detak.py`) yang berjalan terus,
  memicu tugas jatuh tempo lewat workflow_dispatch, dan memicu dirinya sendiri tiap ~5,6 jam. Cron `produksi` dihapus 14 Des 2026 (cron tertunda
  berjam-jam lalu langsung posting di luar jam tayang); cron lain (detak, diagnosa, komentar, belajar) tetap sebagai cadangan karena tidak posting reel.
- Antrean pemilik (`detak.ANTREAN`, 12 Des 2026 20:15) didahulukan: diproduksi satu per satu tanpa posting kapan pun kuota ada, terbit
  berurutan di jam tayang; slot rutin ditahan sampai semua terbit.
- `produksi`: 11:17 dan 19:17 WIB, dipicu detak saja. Posting hanya 07:00-21:30 WIB, jarak minimal 2,5 jam. Manual: Actions, produksi, Run workflow (posting bawaan mati).
- `komentar`: tiap 2 jam menit ke-23 (balas komentar 7 hari terakhir, maks 30 per run). Manual bawaan dry.
  Balas selektif (pemilik 21 Des 2026): tidak semua dibalas. Reel biasa maks 6 (pertanyaan dan permintaan emiten dulu, lalu ~35% komentar
  bermakna dengan like terbanyak, satu per orang); reel hype (>= 20 komentar) hanya 5 komentar teratas; komentar remeh dilewati. Permintaan emiten tetap masuk antrean.
  Kurasi pemilik (21 Des 2026): reel yang diarsip/dihapus dan balasan akun yang dihapus pemilik = "menurut pemilik kurang", bukan galat
  (`pipeline/sinyal_pemilik.py`, dicek tiap run komentar, `data/sinyal_pemilik.json`). Reel arsip: views dianggap 0 untuk belajar, ditandai
  di audit, kombinasi topik + visual tidak diulang 21 hari, tidak pernah diposting ulang otomatis. Balasan yang dihapus: contoh "jangan ditiru" di prompt balasan.
- `belajar`: Senin 07:07 WIB (perpanjang token, insight, bobot, laporan `data/laporan.md`).

## Cara kerja yang diharapkan
1. Ubah template atau topik: render contoh lokal, lihat beberapa frame, cek area aman.
2. Catat perubahan di `docs/log.md` dengan tanggal.
