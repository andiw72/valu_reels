# Log perubahan

## 9 Des 2026 — pipeline pertama
- Template data (hook, angka, banding, daftar, mitos, cta), 30 fps, area aman dari tinjauan rekaman layar Instagram pemilik.
- 11 topik: cicilan flat, target tabungan, jajan harian, inflasi, dana darurat, mulai investasi, 50/30/20, KPR, checklist, mitos/fakta, harga wajar.
- Gemini menulis kalimat; angka divalidasi terhadap fakta hasil rumus. Gemini TTS per kalimat, cek ASR, musik buatan sendiri.
- Posting otomatis bila secret `IG_TOKEN` ada; belajar mingguan dari insight (skip 3 detik, rasio tonton, share+save, reach).
- Data awal: 3 reel manual 9 Des 2026 dicatat di `data/riwayat.jsonl`.

## 9 Des 2026 malam — gaya cerita (referensi pemilik)
- Referensi pemilik (2 reel): tokoh kartun/3D, latar hangat (kedai, kamar malam), properti kecil, subtitle 1-3 kata, grafik di dalam adegan.
- Baru `remotion/src/tokoh.tsx`: tokoh SVG (ekspresi datar, senang, bingung, kaget, sedih; mulut bergerak saat bicara; kedip; jilbab/kacamata)
  dan latar SVG (kamar, kedai, kantor). Template `cerita`: tokoh + label nama + kartu angka (coret lalu nilai baru) + properti (HP, amplop, kalender).
- Adegan pertama tiap topik otomatis jadi `cerita` dengan tokoh fiktif (`pipeline/topik.py` `jadikan_cerita`); adegan data memakai latar yang diredupkan.
- Subtitle diganti potongan 1-3 kata, 52-84 px, putih dengan garis tepi.
- Mode autopilot (keputusan pemilik 9 Des 2026): posting tanpa persetujuan, hasil tidak dikirim ke chat; pemilik memantau di Instagram.

## 10 Des 2026 — balas komentar otomatis
- Keputusan pemilik: komentar dibalas otomatis atas nama @valu.id. Workflow `komentar` tiap 2 jam; Gemini memilih balas/lewati (tidak pernah menyembunyikan atau menghapus komentar, keputusan pemilik);
  balasan ditolak bila ada kata terlarang (saran beli/jual, link, promosi) atau angka di luar caption reel. DM belum (aturan 24 jam).

## 10 Des 2026 — penjadwal detak
- Nol run 'schedule' di repo ini sejak dibuat (cron tidak memicu). Akibatnya posting 11:17 dan balas komentar tidak jalan.
- Perbaikan: workflow `detak` berjalan terus dan memicu produksi/komentar/belajar lewat workflow_dispatch; produksi input `otomatis` mencegah slot ganda.

## 10 Des 2026 — ikut tren
- `pipeline/tren.py`: momen kalender (3 hari sebelum hari H) mengarahkan pilihan topik dan pembuka; tren harian dari Google Trends dan Google News
  dipilih Gemini (skor relevansi >= 7) untuk slot malam, format tren: kartu 'lagi rame' + 3 tips umum + ajakan komentar. Checklist baru `checkout_promo`.

## 10 Des 2026 sore — arahan pemilik: kreatif bebas, kiblat konten viral
- Referensi tokoh bukan batasan: dimensi belajar baru `visual` (cerita tokoh atau angka besar), dipilih bobot dari skor reel.
- Naskah: struktur Reels viral (penasaran, open loop, jawaban sebelum detik 10, insight layak simpan), istilah keuangan langsung diterjemahkan ke bahasa sehari-hari.
- Harga wajar: label dan arahan diganti bahasa umum (modal x kemampuan cetak laba, laba per saham x kelipatan, analogi beli usaha), adegan cara 1 jadi 2 kalimat.

## 10 Des 2026 malam — cover seragam
- Cover reel tipografi (remotion/src/Cover.tsx): seri (harga wajar, lagi rame, checklist, mitos vs fakta, hitung-hitungan) + judul cover dari Gemini, dikirim lewat cover_url. Rujukan tata feed: @typemotion.id (masuk riset peer). Referensi reel pemilik di data/referensi.md.

## 10 Des 2026 (malam): bedah referensi pemilik
- Topik baru dari pola viral: `per_detik`, `gaji_habis`, `untung_jualan` (angka tetap dari rumus, ilustrasi berlabel).
- Subtitle: kata kunci di kotak warna aksen (teks putih bila aksen merah).
- Cover: gaya grid @typemotion.id (krem, potongan adegan pembuka, judul hitam dengan kata aksen bertitik, label seri). Diuji pada potongan 3:4.
- Metode cari bahan: `peers.py` menghitung pengali outlier (interaksi / median reel akun itu); `data/pola.md` masuk playbook naskah.
- Durasi: reel diperpanjang ke ~40-55 detik (arahan pemilik: kependekan, insight sedikit). Tiap adegan isi +1 kalimat penjelas tanpa angka baru,
  plus adegan "intinya" (3 insight) sebelum ajakan komentar. QA durasi 20-90 detik.
- Tren: 5 adegan (lagi rame, kenapa rame, efek ke dompet, 3 langkah, komentar). Reel tren 10 Des slot b cuma 17,5 detik tanpa tokoh; dinilai turun.
- Visual: cerita (tokoh) jadi bawaan; latar gelap angka hanya 15% eksplorasi.
- Porsi animasi: tokoh muncul lagi untuk bereaksi pada angka pertama, menutup cerita, dan membawakan adegan "intinya" (3-4 dari 7-8 adegan pakai tokoh).
  Visual cerita selalu dipakai (tanpa eksplorasi latar gelap). Kalimat penjelas +1 per adegan hanya sekali (duplikat dihapus).

## 10 Des 2026 malam — TikTok
- Keputusan pemilik: @valu.id juga di TikTok, jadwal sama dengan Instagram. Metricool gratis tidak punya API, jadi pipeline memakai
  TikTok Content Posting API langsung (`pipeline/tiktok.py`): unggah file (FILE_UPLOAD), caption sama dengan IG, label konten AI (is_aigc).
- Sebelum aplikasi TikTok lolos audit, API hanya boleh posting privat (SELF_ONLY); modul turun otomatis ke SELF_ONLY. Setelah audit: publik.
- Refresh token TikTok berotasi tiap refresh (berlaku 180 hari), disimpan di Supabase. Izin awal: workflow `tiktok-izin` (kode dari halaman izin).
- Reel 2026-12-09-a (JPFA) dan 2026-12-10-a (Dinda) sudah diposting manual ke TikTok lewat Metricool; dicatat di riwayat agar tidak ganda.
- Izin TikTok sandbox tersambung (10 Des 2026 malam). Direct Post ditolak `unaudited_client_can_only_post_to_private_accounts` (berlaku juga untuk SELF_ONLY,
  karena @valu.id akun publik). Cadangan: Upload API ke inbox TikTok pemilik; pemilik menyelesaikan posting di aplikasi TikTok. Uji 2026-12-09-b: SEND_TO_USER_INBOX.
  Setelah aplikasi lolos review + audit (key produksi), Direct Post publik otomatis; jalankan ulang tiktok-izin dengan key produksi.
- Pengganti 2 reel yang dihapus pemilik (tren 18:17 dan bunga 2,95%): (1) 2026-12-10-c untung_jualan 63 dtk, visual dirender ulang dari audio
  draft 2026-12-10-b dengan 4 dari 6 adegan dibawakan tokoh, terbit https://www.instagram.com/reel/DgxM7j6Aecs/.
  (2) per_detik dijadwalkan detak 11 Des 15:10 WIB (kuota TTS harian Gemini habis 10 Des, reset 15:00 WIB).
- Render manual dari sesi Claude tidak bisa membuat Release (ditolak): file dikirim ke branch `kiriman` (kiriman/<id>/), lalu workflow
  `terbit` dengan input kiriman=true.
- Detak: produksi gagal diulang tiap 60 menit sampai 10 jam setelah jatuh tempo; slot dianggap selesai bila id ada di riwayat.
- Anti-duplikat (pemilik 10 Des 2026 malam: referensi untuk belajar, bukan ditiru): `per_detik` diganti `harga_waktu` (harga barang
  dalam menit/jam kerja), `gaji_habis` jadi sudut "kamu urutan terakhir" (bayar diri sendiri dulu), `untung_jualan` jadi "omzet vs isi
  kantong" dengan produk lain. Cover pakai palet valu.id (mint ke biru, latar putih kebiruan, bingkai gradasi), bukan krem/oranye.
  `data/pola.md` dan AGENTS.md: ambil prinsip, jangan tiru hook/judul/premis/visual khas akun lain. Posting tambahan 11 Des 15:10 = harga_waktu.
- Cover: latar biru tua bergradasi palet valu.id (pemilik: jangan putih).
- Cover gaya grid gelap (rujukan pemilik @venturewise.id, prinsip saja): latar biru tua valu.id, label seri, judul kapital besar dengan aksen mint, adegan memenuhi bagian bawah dan memudar ke latar.
- Diagnosa views otomatis (`pipeline/diagnosa.py`, workflow `diagnosa` tiap 3 jam lewat detak): cuplikan insight per umur
  (`data/snapshot.jsonl`), pembanding pada umur yang sama, turun = views < 60% median. Akar masalah: hook (skip 3 detik),
  retensi (porsi ditonton), nilai (simpan+bagikan), distribusi. Tindakan otomatis 7 hari di `data/diagnosa.json`: batas kata
  kalimat pertama/lainnya (naskah.py), arahan ke penulis naskah (playbook), topik dijeda (produksi.py). Laporan `data/diagnosa.md`.
  Kasus awal 10 Des: hook (JPFA, skip 59%) dan retensi (checklist 2027, ditonton 21%).

## 10 Des 2026 malam — mesin animasi voxel 2.5D (belum dipakai produksi)
- Arahan pemilik: animasi gaya referensi (voxel 3D sinematik) jadi standar minimal. Jalur gratis dipilih: pustaka aset sekali buat
  (Gemini app, `docs/voxel-pustaka.md`) + animasi 2.5D di Remotion (`remotion/src/voxel.tsx`, aktif bila `spec.voxel` ada).
- API gambar gratis gagal: Gemini image kuota 0 (429), Pollinations anonim 402 + watermark, tidak konsisten.
- Contoh 19 dtk (reel Dinda) dirender dengan aset sementara dari `pipeline/vox_sementara.py` (renderer voxel OpenCV).
- Catatan render: Chrome biasa di workspace Claude kadang menggambar frame berulang (tile) saat render video; render urutan gambar bersih.
  Cek ulang di Actions (chrome-headless-shell) sebelum voxel dinyalakan di produksi; detektor frame rusak ada di log sesi.

## 10 Des 2026 malam — voxel jadi standar produksi
- Keputusan pemilik: animasi voxel 2.5D jadi standar semua reel, kecuali harga wajar emiten (gaya grafik profesional tanpa tokoh).
- `pipeline/voxel_aset.py`: pustaka aset buatan kode (8 persona x 7 pose, Koin x 5 pose, latar kamar/kedai/kantor/meja), dibuat saat produksi.
- `pipeline/voxel_rencana.py`: spec.voxel otomatis dari adegan (pose ikut ekspresi, Koin menjelaskan di adegan data, lambaian di CTA).
- Render voxel lewat urutan JPEG + deteksi frame rusak + render ulang frame itu + encode ffmpeg (`produksi.render_voxel`).
- Input baru workflow produksi: `tokoh`, `gaji` (paksa persona dan gaji untuk anggaran_503020). Matikan voxel: env VOXEL=0.

## 10 Des 2026 malam — harga wajar gaya profesional
- Keputusan pemilik: konten harga wajar emiten tanpa animasi tokoh; lebih profesional, penuh grafik, elegan, penjelasan ringan.
- `remotion/src/hw.tsx`: hw_hook (kartu kode + penggaris harga), hw_roe (cincin ROE "laba per Rp100 modal" + batang modal -> harga pantas),
  hw_per (menara blok laba setahun x pengali), hw_bar (FCFE bank), hw_garis (garis bilangan harga kini/cara 1/cara 2/wajar + pita selisih).
- Rumus mentah (BVPS x (ROE-3)/(15-3)) tidak lagi tampil di layar; narasi tanpa istilah teknis. Angka tetap dari data model.

## 11 Des 2026 — topik berita proyeksi rupiah 2027
- Permintaan pemilik: posting soal proyeksi rupiah Rp19.500/US$ akhir 2027 (analis sekuritas, diberitakan 10 Des 2026).
- `topik.rupiah_2027` di `BERITA` (tidak ikut rotasi acak). Angka proyeksi dari berita (Q1 Rp18.800, Q2 Rp19.300, akhir 2027 Rp19.500);
  ilustrasi US$100 dihitung dari proyeksi. Video tidak menyebut nama perusahaan; caption memberi kredit sumber (`bahan["sumber"]`).
- Dijadwalkan lewat detak EKSTRA: Sabtu 12 Des 15:20 WIB slot c (setelah reset kuota TTS).
- 11 Des pagi: pemilik minta selingan komedi. `bahan["nada"]` (baru, opsional) diteruskan ke prompt naskah; rupiah_2027 diberi 2-3 humor receh orisinal (personifikasi dompet), tanpa mengejek pihak mana pun dan tanpa angka baru.
- 11 Des siang: cover TikTok = cover Instagram. API TikTok tidak menerima gambar cover, jadi cover IG disisipkan sebagai frame pertama (1 frame) dan video_cover_timestamp_ms=0 (`tiktok.video_bercover`).

## 11 Des 2026 — antrean permintaan emiten dari komentar
- Pemicu: komentar "Coba AADI" di reel BUVA dibalas bot "masuk antrean" padahal antrean belum ada, dan AADI tidak bisa dihitung
  (laporan dalam USD, dikecualikan calon_wajar). Koreksi dikirim lewat `balas_tertunda` di data/permintaan.jsonl.
- `pipeline/permintaan.py`: deteksi kode emiten di komentar (huruf besar atau ada kata permintaan), status antre / tidak_bisa / dibahas.
- komentar.py memberi status ke Gemini (tanpa field permintaan dilarang bilang "masuk antrean"); produksi slot harga wajar mendahulukan
  antrean tertua yang valid; caption memberi kredit "Request dari @user"; terbit.py membalas peminta setelah reel tayang.

## 11 Des 2026 sore — topik berita Wapres baru + LHKPN
- Permintaan pemilik: 1 post soal Andi Amran Sulaiman dilantik Wapres (11 Des 2026) dan hartanya. Fakta diverifikasi ke beberapa media
  (pelantikan: detik, CNN Indonesia, Jawa Pos; LHKPN periodik 2025: Okezone, Fortune IDN, Pojoksatu).
- `topik.wapres_lhkpn` (BERITA): sudut edukasi cara membaca laporan kekayaan (aset - utang = kekayaan bersih), nada netral tanpa penilaian.
- Flag baru `tanpa_tokoh`: berita tentang orang nyata tidak diubah jadi cerita tokoh fiktif; voxel hanya Koin. Jadwal Sabtu 12 Des 16:40 WIB slot e.

## 11 Des 2026 malam — prioritas Sabtu (kuota TTS gratis ~2-3 reel/hari)
- Pemilik: reel tambahan c (rupiah) dan e (Wapres) jadi prioritas. detak: c diproduksi 15:00 WIB (reset kuota), e 15:02 tanpa posting
  lalu diterbitkan 17:15 lewat terbit-rilis (TERBIT) supaya tidak berdekatan. `PRIORITAS`: slot rutin a/b hari itu menunggu c dan e selesai.

## 11 Des 2026 malam: rotasi mingguan dan struktur 4 langkah
- `pipeline/rotasi.py`: kuota 14 slot/minggu per kategori (arahan pemilik), status dihitung dari `data/riwayat.jsonl` (field `kategori`),
  gugur setelah tayang (topik, kode emiten, instrumen), skor 0-100 (urgensi 40, performa per kategori 30, variasi 20, kesegaran 10). Aktif 14 Des.
- `produksi.pilih` memakai rotasi; harga wajar tetap Senin/Rabu/Jumat slot a. `kategori`, `skor_rotasi`, `pengisi` dicatat ke meta dan riwayat.
- `belajar.hitung_bobot` menambah dimensi `kategori`.
- `naskah.py`: struktur wajib stakes, pertanyaan besar, belokan, re-hook (dari reel bahan belajar pemilik); validator re-hook tiap 55 kata,
  di percobaan terakhir hanya peringatan.
- Tahap 2 (belum): pembuat kategori makro, tokoh, kongres, insider, pidato, instrumen (termasuk obligasi). Sampai ada, slotnya diisi cerita.

## 11 Des 2026 malam: antrean request dan tahap 2a (instrumen)
- Antrean request (`permintaan.py`): skor = peminta unik x10 + like komentar x2 + umur hari (maks 20); maks 2 slot harga wajar/minggu dari
  antrean (`dari_permintaan` di riwayat); antrean valid > 6 kode: slot pengisi rotasi jadi `bedah_kilat` (3 emiten, template hw_garis).
- `instrumen.py`: inst_emas (Yahoo GC=F + IDR=X), inst_crypto (CoinGecko bitcoin IDR), inst_rdpu (FRED IRSTCI01IDM156N + inflasi),
  inst_komoditas (Yahoo BZ=F, MTF=F, HG=F; pilih yang paling bergerak), inst_obligasi (kupon contoh; FRED yield 10 th 404, Stooq tantangan bot).
  Diuji di Actions (`uji-data`): semua jalan. Data gagal saat produksi: slot jatuh ke cerita pengisi.

## 11 Des 2026 malam: tahap 2b (berita)
- `berita.py`: makro, tokoh, prabowo, insider, kongres dari RSS 72 jam. Gemini memilih berita dan menyalin angka/kutipan; kode membuang yang tidak
  tertulis persis di artikel, minimal 2 angka terverifikasi, pidato wajib kutipan terverifikasi (maks 15 kata). Link berita 30 hari terakhir tidak dipakai ulang.
- Insider dan Kongres sementara dari berita media: data resmi IDX di balik proteksi bot, data Kongres resmi berupa PDF/formulir.
- Uji Actions 11 Des: makro (subsidi BBM, CNBC), tokoh, prabowo (dana desa, CNN Indonesia) lolos verifikasi.

## 11 Des 2026 malam: suara Orus + cadangan Chirp Fenrir
- Suara tetap Gemini Orus (tidak lagi dipilih bobot). 429 harian/berulang: `suara.susun` mengulang seluruh reel dengan Chirp 3 HD Fenrir.
- Take cadangan beda suara dihapus (satu suara per reel). `meta.suara` mencatat `chirp:Fenrir` bila cadangan dipakai.

## 12 Des 2026 sore: karakter dimatikan
- Bawaan `VOXEL` jadi 0 di produksi dan topik: tanpa voxel, tanpa tokoh cerita. Alasan pemilik: reel karakter di bawah 500 views, membosankan.

## 12 Des 2026 sore: jam tayang dan jarak posting
- Temuan: reel yang terbit tengah malam karena ulang produksi (11-b 23:31 WIB, 12-a 04:13 WIB) hanya ~210-220 views, reel siang ~1.100-1.500.
- `detak`: posting (produksi dan terbit-rilis) hanya 07:00-21:30 WIB dan minimal 2,5 jam setelah reel terakhir terbit.
  Slot yang lewat 21:30 gugur, tidak tayang tengah malam.

## 12 Des 2026 sore: susunan rotasi baru (pemilik: "pasang")
- `rotasi.KUOTA`: harga wajar 4 (Sen/Rab/Jum a + 1 slot bebas, antrean permintaan didahulukan), makro dan kebijakan 3, aksi korporasi 2,
  instrumen 2, tren 1, tokoh 1, simulasi 1. Dikeluarkan: Kongres AS, insider terpisah, cerita karakter, kategori pidato Presiden.
- `berita.py`: kategori `aksi` (dividen, buyback, rights issue, stock split, IPO, merger, transaksi orang dalam); `makro` mencakup kebijakan
  pemerintah termasuk pernyataan Presiden soal ekonomi (dibahas sebagai kebijakan). Kategori insider, kongres, prabowo dihapus.
- Pengisi slot kosong: simulasi hitungan (topik kalkulator, tanpa tokoh), bukan cerita karakter.
- Slot b pindah 18:17 ke 19:17 WIB (detak dan cron cadangan).
- Uji rotasi 14-20 Des: semua kuota terisi tepat (HW 4, makro 3, aksi 2, instrumen 2, tren 1, tokoh 1, simulasi 1).

## 12 Des 2026 malam: hanya suara Gemini
- Cadangan Chirp dimatikan (`IZINKAN_CHIRP`), kuota habis = tunggu. Reel 12 Des f/i/j/g/h dan Wapres (e) bersuara Chirp: diarsip/ditahan pemilik.
- Minggu 13 Des: BACH (g2) dan SIMP (h2) diposting ulang dengan Gemini (`produksi` input `kode`), slot rutin menunggu keduanya.
- Draf revisi (subsidi BBM, rapikan 2027, simpanan LPS) via `uji-reel` dari detak (`UJI`), tidak diposting; dikirim ke pemilik untuk revisi.

## 12 Des 2026 malam: hemat kuota Gemini
- `suara.adegan_hemat`: satu permintaan TTS per adegan, dipotong di jeda hening terpanjang, tiap potongan dicek ASR; potongan kurang jelas
  atau jeda tidak cocok -> jalur per kalimat. Matikan dengan `TTS_HEMAT=0`. Belum diuji dengan kuota asli (uji pertama Minggu 13 Des 15:00).


## 12 Des 2026 malam: Chirp lebih mengalir, hemat kuota
- `suara.tts_chirp(markup=...)`: bila Chirp dipakai, satu adegan disintesis sekaligus dengan tag `[pause long]`, lalu dipotong di jeda
  (jalur hemat sekarang juga untuk Chirp). Gagal markup: teks biasa, lalu per kalimat.
- Potongan dari permintaan per adegan lolos bila CER <= 0,18 (sebelumnya 0,12), supaya kuota Gemini tidak habis untuk ulang per kalimat.
- Uji 16 suara pria Chirp (workflow `uji-suara`, prerelease uji-suara-chirp-48966541311): skor variasi nada tertinggi Sadachbia 6,60,
  Iapetus 6,45, Umbriel 6,19; Fenrir 5,52. Contoh dikirim ke pemilik untuk dipilih. Chirp tetap mati (IZINKAN_CHIRP) sesuai keputusan 12 Des 17:56.

## 12 Des 2026 18:09: Chirp Umbriel sebagai cadangan, BACH dan SIMP diposting ulang
- Pemilik: Orus tetap utama; kuota Gemini habis -> Chirp 3 HD Umbriel (cara per adegan). `IZINKAN_CHIRP` bawaan 1, `CHIRP_SUARA` bawaan Umbriel.
- BACH dan SIMP (versi Chirp Fenrir sudah dihapus dari IG): BACH slot 2026-12-12-k langsung terbit; SIMP slot 2026-12-12-l diproduksi
  tanpa posting, terbit 21:10 WIB lewat detak TERBIT. Jadwal ulang 13 Des untuk keduanya dihapus. Slot rutin b 12 Des menunggu keduanya.

## 12 Des 2026 malam: uji gaya sinematik "gimana kalau"
- Permintaan pemilik (contoh reel gambar realistis + label + penanda angka). Model gambar Gemini: kuota tier gratis 0 (semua 429 FreeTier).
- Jalur gambar: Cloudflare Workers AI (`pipeline/gambar.py`, secret CF_ACCOUNT_ID + CF_AI_TOKEN), dipotong 1080x1920.
- `remotion/src/sinema.tsx`: gambar per adegan dengan gerak kamera pelan, warna hangat, vignette, grain, label benda, penanda angka kiri atas.
  Hanya aktif bila spec punya `sinema`; template lain tidak berubah.
- Topik uji `andai_nabung` (premis sendiri: Rp10 ribu sehari sejak lahir; angka rumus, 5% setahun ditandai simulasi). Belum masuk rotasi.
- Workflow `uji-sinema`: draf ke prerelease, tidak posting.

## 12 Des 2026 20:09: standar sinematik untuk semua reel, suara hanya Orus
- Pemilik menyetujui draf uji-sinema (ide, tampilan, pembawaan, suasana) sebagai standar semua konten.
- `pipeline/sinema.py`: rencana gambar per adegan untuk topik apa pun (Gemini teks menulis deskripsi gambar dan label; angka di label/penanda
  wajib persis dari fakta). hook/cerita/mitos jadi adegan `sinema`; adegan data tetap template di panel semi-transparan (0,80) di atas gambar.
  produksi: `SINEMA=1` bawaan, gambar dibuat sebelum suara (gagal = berhenti sebelum memakai kuota suara). CF secret masuk produksi dan uji-reel.
- Suara hanya Orus: `IZINKAN_CHIRP` bawaan 0; kuota habis = tunggu. SIMP versi Chirp (2026-12-12-l) tidak diterbitkan.
- Minggu 13 Des 15:00: BACH (g2) dan SIMP (h2) diproduksi ulang dengan Orus + standar sinematik, slot rutin menunggu keduanya.

## 12 Des 2026 20:15: antrean pemilik
- `detak.ANTREAN` berurutan: BACH, nabung sejak lahir (andai_nabung), SIMP, Wapres LHKPN, rapikan 2027, LPS (simpanan_timpang),
  rupiah 2027, subsidi BBM (berita_makro, artikel CNBC). Semua standar sinematik + suara Orus.
- Produksi satu per satu tanpa posting kapan pun kuota ada (gagal 2x sejak reset 15:00 = tunggu reset berikutnya); terbit berurutan lewat
  terbit-rilis di jam tayang 07:00-21:30 dengan jarak 2,5 jam. Slot rutin a/b ditahan sampai antrean habis.
- produksi: gambar sinema dibuat SETELAH suara (kuota suara habis tidak membuang kuota gambar). Input baru `berita_link`.
- naskah: pembawaan sinematik (narator film pendek, ajak membayangkan, detail kecil, alur cerita); arahan adegan 1 menang atas gaya hook.

## 12 Des 2026 21:08: arahan ke aplikasi
- Tiap reel yang terbit: komentar akun sendiri "Mau cek harga wajar saham lain sendiri? Buka bit.ly/valuid-app" (`ig.komentari`, terbit.py).
- komentar.py: balasan boleh mengarahkan ke bit.ly/valuid-app bila ditanya saham lain/cara cek; alamat lain tetap ditolak.
- Reel bedah saham: penutup `outro_app` (~4 dtk, kalimat tetap, suara Orus): logo valu.id, "cek harga wajar saham lain sendiri", bit.ly/valuid-app.
- bit.ly/valuid-app menunjuk ke halaman /unduh/ yang membaca web/unduh.json (APK terbaru otomatis). APK dibangun ulang v1.0.1 (repo valu.id).

## 13 Des 2026: emiten berlaporan dolar AS bisa dihitung
- Model valu.id sudah mengonversi laporan dolar ke rupiah (field `kurs`, Google Finance; mis. AADI kurs Rp18.400 per 12 Des 2026).
  `topik.calon_wajar` tidak lagi menolak `cur` USD bila `kurs` ada; fakta + disclaimer caption menyebut kurs dan sumbernya.
- Antrean permintaan: AADI, RATU, PTRO, BULL dari "tidak bisa" jadi "antre". PSAB tetap tidak bisa: ROE normal 1,6% (model tidak bermakna).
- 13 Des 00:12: antrean q1 = AADI, q3 = PTRO (menggantikan BACH dan SIMP, keputusan pemilik).

## 13 Des 2026 00:19: bedah saham dari kartu emiten valu.id + berita
- `pipeline/kartu.py`: harga, wajar model, wajar band 5 tahun, laba vs normal, kas operasi vs laba, solvabilitas, dividen, harga 6 bulan, saham publik
  dari data valu.id; berita emiten dari valu.id (notif), kurang dari 2 ditambah Google News RSS; Gemini menandai baik/waspada (tanpa angka baru).
  Adegan: harga sekarang, kartu (banding), cek kesehatan (daftar), kabar terbaru (daftar), intinya, ajakan, penutup aplikasi.
- `topik.harga_wajar` memakai kartu.bedah_saham (gaya lama: gaya_lama=True). Pasangan = `kartu.bedah_duo` dengan keterkaitan bersumber.
- Urutan pemilik setelah antrean detak: DEWA, BBCA, RATU+RAJA (RAJA pengendali RATU 68,68%, bisa terdilusi ke 62,43%; Bisnis.com 31 Jul 2026), WIFI, BMRI.
- Makro: daftar angka resmi terbaru dari valu.id `meta/makro` (BI-Rate, JISDOR, HBA, ...). Aksi korporasi/tokoh: kartu emiten yang disebut di berita.

## 13 Des 2026 — humanizer, impeccable, DESIGN.md (keputusan pemilik 02:09 WIB)
- Evaluasi 7 skill (taste-skill, awesome-design-md, design.md, diagram-design, frontend-slides, humanizer, impeccable, ui-ux-pro-max):
  hanya humanizer, impeccable (parsial), dan format design.md yang dipasang. Lainnya tidak dipasang. Sampel sebelum/sesudah di cabang
  `eksperimen-skill` (prerelease `uji-skill-49012654854`), tidak dipakai produksi.
- Naskah: blok BAHASA MANUSIA + ISTILAH TERKUNCI di prompt; `cek_manusiawi` (kata klise AI, awal kalimat berulang, istilah bergeser).
- Tampilan: `DESIGN.md` baru; `kit.tsx` token `R` (8/12/18/bulat) dan `PANEL` (navy rgba(8,22,44,0.82)); Panel data, kartu hook, dan
  kartu harga wajar memakai token itu (sudut 40/34/28 jadi 18); angka tabular-nums di akar `Reel.tsx`. Huruf tetap Inter.

## 13 Des 2026 sore — kunci Gemini baru (tier gratis), reset kuota gambar
- Pemilik mengganti `GEMINI_API_KEY` ke project tanpa billing (project lama Tier 1 Prepay, saldo habis, HTTP 402). Uji 16:17 WIB: naskah dan
  suara Orus AADI berhasil; gagal di gambar (Cloudflare Workers AI 10.000 neuron harian habis, HTTP 429).
- `detak.antrean`: batas "2 kali gagal sejak reset" kini memakai reset terakhir dari 07:00 WIB (Cloudflare, 00:00 UTC) atau 15:00 WIB (Gemini),
  supaya antrean dicoba lagi pagi hari setelah kuota gambar pulih.
- Gambar: bawaan Cloudflare kini `flux-1-schnell` (~100 neuron per gambar). `lucid-origin` 1080x1920 ~5.000+ neuron per gambar (636 per tile
  512x512), jatah gratis 10.000 neuron/hari hanya ~2 gambar; pemakaian 12 Des 45.520 neuron. lucid hanya lewat `CF_GAMBAR_MODELS`.
- Rantai gambar (keputusan pemilik 16:38 WIB): `flux-2-klein-4b` (multipart, 1080x1920, ~200 neuron), `flux-1-schnell`, lalu foto Pexels
  (`PEXELS_API_KEY`; kata kunci `cari` dari `sinema.rencana`, cadangan dari deskripsi gambar). Foto Pexels = kredit "Foto: Pexels (fotografer)"
  di caption (syarat API Pexels). Ditolak: Gemini image (tanpa tier gratis), Hugging Face (kredit < $0,10/bulan), Together schnell-Free
  (promo, deprecation), NVIDIA (FLUX.1 dev nonkomersial), Pollinations (watermark, lisensi tidak jelas), akun Cloudflare kedua.
- Pexels menghentikan penerbitan kunci API baru (13 Des 2026). Tambah Pixabay (`PIXABAY_API_KEY`, 100 permintaan/60 detik, foto diunduh,
  sumber di caption). Urutan foto stok: Pexels bila kunci ada, lalu Pixabay.
- Cadangan (pemilik 17:02 WIB): Canva Craft (`pipeline/canva.py`, Image generation API preview, OAuth PKCE, refresh token rotasi di Supabase
  pribadi/canva, model `craft_v1_2k`, rasio `portrait_1_2` lalu dipotong 9:16) di antara Cloudflare dan foto stok; workflow `canva-izin`.
  TTS cadangan ElevenLabs (`ELEVENLABS_API`, model `eleven_multilingual_v2`, suara pria bawaan pertama yang tersedia) bila kuota Gemini habis,
  hanya bila variabel repo `ELEVENLABS_AKTIF=1` (paket gratis: nonkomersial + wajib atribusi, menunggu keputusan pemilik). Satu reel satu suara.
- ElevenLabs paket gratis dinyalakan (pemilik 17:07 WIB): bawaan `ELEVENLABS_AKTIF` = 1, matikan dengan variabel repo `ELEVENLABS_AKTIF=0`.
- ASR: koma ribuan gaya Inggris dari Whisper ("Rp 9,125") dinormalkan jadi ribuan, bukan desimal; AADI gagal QA suara karena ini (WER 0,34, setelah perbaikan 0,115).
- Uji produksi AADI 17:40 WIB: naskah + Orus lolos (ASR diperbaiki), gambar 0-4 dari Canva Craft, gambar 5 gagal: Canva `credit_quota_exceeded`
  (kredit AI akun Canva habis setelah ~7 gambar termasuk uji). Tanpa kunci foto stok, reel gagal. Perbaikan: bila semua sumber gambar gagal
  dan sudah ada >= 3 gambar unik, adegan sisanya memakai ulang gambar sebelumnya (gerak kamera beda), ditandai `ulang` di spec.
- Pemilik menambah secret `POLLINATIONS_API` dan `PIXABAY_API` (18:03 WIB). Urutan gambar: flux-2-klein-4b, flux-1-schnell, Canva Craft, Pollinations (gen.pollinations.ai, flux, nologo, private), foto stok Pixabay; semua habis = pakai ulang gambar (min 3 unik).
- Uji 18:08 WIB: Pollinations dan Pixabay jalan. Pollinations menggambar label harga dengan angka karangan ("1640"); Pixabay memberi foto
  luar negeri dengan merek. Penyaring `gambar.ada_teks` (tesseract, token berkeyakinan tinggi: >= 3 digit, 2 digit yakin >= 80, kata >= 5 huruf
  yakin >= 85) menolak gambar Pollinations/stok berisi angka/kata (Pollinations coba 3 seed, Pixabay 4 foto). Pixabay mencari "<kata> indonesia"
  dulu. Batas: merek kecil di foto stok tidak selalu terbaca OCR.
- QA durasi 20-90 jadi 20-120 detik: AADI bedah saham 100,7 detik (kartu + berita + outro); Reels IG maks 3 menit.

## 13 Des 2026 malam: evaluasi pemilik atas reel AADI (18:55 WIB), berlaku untuk video berikutnya
- Istilah: "harga wajar", bukan "wajar model" (label layar, arahan, disclaimer; naskah diganti otomatis lewat `ISTILAH_GANTI`).
- Berita emiten: tanpa label "kabar baik/buruk"; tampil "dampak: ..." ke perusahaan (Gemini, tanpa angka baru) dan narasi menimbang dampaknya.
  Label baik/buruk di naskah ditolak.
- Kartu kondisi: tanpa tanda centang (ikon nomor), dinarasikan sebagai alur sebab-akibat; label kartu ("level biasa", "lolos cek",
  "0,75x laba normal") tidak boleh dibacakan apa adanya (`LABEL_KARTU`).
- Prompt naskah: BERCERITA, BUKAN MEMBACA KARTU (hook, isi, penutup; kalimat lengkap dengan imbuhan; sambung antar adegan; olah bahasa
  aplikasi valu.id jadi bahasa konten, seperti analisa sendiri yang diceritakan ke teman).
- Subtitle: waktu potongan memakai panjang ucapan (angka dieja) supaya tidak mendahului suara.
- ElevenLabs: setelan lebih ekspresif (stability 0,35, style 0,55); workflow `uji-eleven` menguji beberapa suara (Brian, Liam, Will, Chris, Liam v3).
- Dipertahankan: tahapan penjelasan, gambar, suara.
- Suara cadangan ElevenLabs bawaan: Liam + eleven_v3 (uji 19:00 WIB: variasi nada 5,5 semitone vs Brian 3,0; Chris v2 4,5; ASR WER 0,068).
- Pemilik 19:00 WIB: AADI (2026-12-13-q1, terbit 18:43 WIB) dihapus dan diganti versi aturan baru (2026-12-13-q1b). Workflow `ig-hapus`
  (manual, hanya atas permintaan pemilik) + `ig.hapus`; status riwayat "dihapus" dianggap selesai oleh antrean detak (draf lama tidak terbit ulang).
- Draf AADI q1b (19:45 WIB) tidak diterbitkan: naskah menyebut transaksi Saratoga Rp17,5 triliun seolah kas AADI berkurang (salah: jual-beli
  antar pemegang saham tidak mengubah kas perusahaan), berita dividen kembar (AADI = Adaro Andalan), teks berita terpotong "…", label kartu
  masih bahasa aplikasi. Perbaikan: buang berita kembar (`kartu._mirip`), ringkas maks 34 huruf tanpa elipsis, arahan berita membedakan
  kas perusahaan vs transaksi pemegang saham dan melarang menjumlahkan angka antar berita, label kartu ramah ("sekitar biasanya, 0,75 kali
  laba normal", "kas cukup menutup utang", "Rp532 per saham setahun"), angka di narasi wajib lengkap dengan pembandingnya.
- Draf q1c: Saratoga sudah benar, tapi dividen interim yang sama (Rp9,2/Rp9,21 triliun, 3 berita) masih dinarasikan dua kali. `_mirip` kini membandingkan angka dibulatkan 1 desimal. Produksi ulang q1d.
- 20:5x WIB: hapus AADI lama lewat API gagal (`(#10) Insufficient permissions`, Instagram API tidak mengizinkan hapus media); pemilik hapus
  manual. AADI versi aturan baru (2026-12-13-q1d, suara Orus, gambar Pollinations) diterbitkan lewat `terbit-rilis`.
- Evaluasi pemilik 20:18 WIB untuk bedah saham berikutnya (AADI tetap): tanpa kata "kartu" di narasi (dicek `naskah.periksa`); perumpamaan
  barang bekas boleh "lihat harga wajarnya dulu biar bisa dijual kembali" (`BOLEH_SAHAM`: jual kembali, beli/jual barang sehari-hari; beli/jual
  saham tetap dilarang); wajar band = "rata-rata pasar menilai 5 tahun ke belakang" (label layar "Rata-rata pasar 5 tahun", aturan humanizer
  "bukan rata-rata pasar" dicabut); variasi naskah: sudut pembuka dan gaya tutur acak per video, kalimat bedah saham yang sudah tayang
  (riwayat `naskah`, diisi `terbit.py`) masuk prompt sebagai larangan mengulang.
- Pemilik 21:24 WIB: "wajar valu.id" jadi "harga wajar" saja (label layar banding, arahan, ganti otomatis di naskah).
- Pemilik 21:36 WIB: caption tanpa disclaimer/catatan sumber data/"bukan rekomendasi" (prompt caption + baris disclaimer dibuang otomatis). Disclaimer di video sudah dihapus sejak 12 Des 2026.
- Pemilik 21:54 WIB: pembawaan BUVA (11 Des, 53 dtk) lebih ringan dan harga wajarnya langsung ditangkap dibanding AADI (87 dtk). Analisa:
  BUVA satu benang merah (pantasnya berapa, 1 angka + 1 perumpamaan per adegan, garis ukur, kesimpulan jelas); AADI melebar ke banyak data,
  3-5 angka per adegan, dua angka wajar bertentangan (harga wajar vs rata-rata pasar 5 tahun), penutup mengambang. `kartu.bedah_saham`
  ditulis ulang: kerangka BUVA (`topik.harga_wajar` gaya lama) + adegan "kenapa" (maks 2 fakta) + 1 berita + penutup menjawab hook,
  13 kalimat. Rata-rata pasar 5 tahun hanya disebut bila searah dengan harga wajar. `bedah_duo` (RATU+RAJA) belum diubah.
- Pemilik 21:56 WIB: struktur corong (ala BUVA) jadi bawaan semua kategori sebelum revisi pemilik per kategori; tiap kategori akan
  dievaluasi pemilik setelah terbit. Bedah saham sudah memakai kerangka harga wajar (commit 5a15b6f); kategori lain lewat prompt naskah.

## 14 Des 2026
- Reel DEWA (2026-12-14-a) terbit 02:23 WIB: run `produksi` dari cron cadangan (jadwal 12:57 UTC, jalan 19:06 UTC karena antrean cron GitHub)
  langsung posting (`IG_TOKEN` diberikan untuk event schedule), melewati jam tayang 07:00-21:30 dan antrean pemilik. Perbaikan: cron `produksi`
  dihapus; `IG_TOKEN` hanya bila `posting=true` (detak memakai terbit-rilis untuk antrean).
- Pemilik 13:41 WIB: reel Amran (q4, wapres_lhkpn) terdengar tanpa suara. File arsip berisi narasi ElevenLabs Liam (18 kalimat lolos ASR,
  -14,9 LUFS, AAC 48 kHz stereo, format sama dengan q3 PTRO). Belum ketemu penyebab di sisi file; dicek di aplikasi Instagram.

## 16 Des 2026 malam — subtitle pantul per kata + zoom penekanan (permintaan pemilik)
- Referensi pemilik: TikTok @talkaboutngonten "Day1 bikin series editing video pake Claude" (subtitle satu baris, animasi rebound out per kata,
  zoom in untuk penekanan, zoom out kembali ke topik). Prinsip saja, tanpa meniru tampilan khas mereka.
- `kit.tsx` `Captions`: subtitle SATU BARIS (maks 3 kata / 16 huruf, huruf mengecil bila panjang, tidak pernah turun baris). Tiap kata muncul
  saat diucapkan (waktu proporsional panjang ucapan, angka dieja) dengan pantulan `Easing.back(2.6)` (skala 0,35 ke 1 lewat lebih besar, naik 28 px, 0,2 dtk).
  Frasa tebal pendek (<= 14 huruf) tetap satu kotak aksen.
- `kit.tsx` `titikTekan` + `zoomKamera`, dipakai `Reel.tsx`: per adegan maksimal satu zoom in 1,16x (0,22 dtk) ke kata kunci berangka (inti/punchline),
  selain itu kata kunci terakhir; tahan 0,9-1,6 dtk lalu zoom out 0,45 dtk kembali ke 1x. Jarak antar-zoom minimal 3,5 dtk, tidak di 0,6 dtk pertama.
  Latar dan adegan ikut zoom; subtitle tidak (tetap di pita aman). `Cap.zoom` opsional: true memaksa, false mematikan.
- Uji: render 20 dtk reel 2026-12-16-b (gambar adegan diganti frame video lama), cek kontak sheet tiap 0,5 dtk.

## 16 Des 2026 malam — pustaka pola hook (permintaan pemilik)
- Baru `pipeline/hook.py`: 28 pola hook berbahasa Indonesia, diadaptasi dari rediumvex/viral-hooks-skill (MIT, 100 formula, 10 pemicu)
  untuk akun tanpa wajah (tanpa klaim pengalaman pribadi, angka hanya dari FAKTA, tanpa janji hasil).
- Prompt naskah memberi 3 pola per reel: satu penghenti scroll (tanya/negasi/spesifik, mengikuti `gaya` yang dipilih belajar), satu penahan
  (cerita/emosi/pengakuan umum), satu bebas. Gemini memilih satu dan menulis id-nya di `pola_hook`; disimpan di `data/riwayat.jsonl`
  supaya performa per pola bisa dipelajari. Arahan adegan 1 (mis. hook bedah saham "pantasnya berapa?") tetap didahulukan.

## 16 Des 2026 malam — SFX earshot bervariasi + bunyi zoom (permintaan pemilik)
- Baru `pipeline/sfx.py`: bunyi transisi, zoom, dan muncul subtitle dibuat earshot (github.com/Leonxlnx/earshot, MIT; CPU, tanpa model,
  tanpa API key, tanpa file audio berlisensi di repo). Tiap reel memilih kata permintaan dan seed sendiri (variasi antar video).
  Puncak bunyi ditaruh tepat di momen (potongan adegan, kamera mencapai zoom). earshot gagal/tidak ada: bunyi sintetis lama.
  Matikan dengan `SFX_EARSHOT=0`.
- `sfx.titik_tekan` menghitung titik zoom di Python; `produksi.py` menaruhnya di `spec.tekan` sehingga zoom di gambar dan bunyi zoom
  memakai titik yang sama (Remotion memakai heuristik sendiri hanya bila `spec.tekan` tidak ada).
- `requirements.txt`: earshot dipin ke commit 7a7f7c5.
- Catatan: skill real-sfx (Clipwing) butuh pustaka rekaman milik sendiri; belum dipakai di pipeline sampai ada pustaka berlisensi.

## 16 Des 2026 malam — akar masalah views turun sejak 14 Des (permintaan pemilik)
Data `data/diagnosa.md` (16 Des 21:57 WIB) + `data/riwayat.jsonl`:
- Harga wajar tetap normal (1.453-2.447 views, BUVA 19.089). Yang TURUN semua non-harga-wajar sejak 14 Des (97-445 views, skip 3 dtk 58-75%, ditonton 9-28%).
- Penyebab 1, banjir posting: 14 Des terbit 7 reel dalam sehari (antrean q2-q8, jarak 2,5 jam), 12 Des 8 reel dibuat dalam 3 jam. Reel saling memakan
  distribusi awal ke non-pengikut. Perbaikan: `detak.MAKS_HARI = 2` untuk antrean dan slot rutin.
- Penyebab 2, topik diulang: rapikan_2027, rupiah_2027, simpanan_timpang, wapres_lhkpn tayang lagi 2 hari setelah versi 12 Des. Penonton yang sama
  melewatinya (skip 69-75%); Instagram juga membatasi konten yang mirip dengan yang sudah dibagikan. Perbaikan: `produksi.py` tidak memilih topik
  yang terbit 10 hari terakhir (kecuali tidak ada calon lain).
- Penyebab 3, hook jauh dari dompet penonton: "Tinggal 18 hari lagi ke 2027?", "Rupiah diproyeksi Rp19.500 akhir 2027?", "Hingga Oktober, subsidi BBM
  terserap 98%." Ditangani pustaka pola hook (`pipeline/hook.py`) dan arahan diagnosa yang sudah aktif.
- Suara berganti-ganti (Fenrir, Brian, Liam, Orus) 11-14 Des; sejak 14 Des kembali Orus. Bukan penyebab utama.

## 16 Des 2026 22:40 — Openverse untuk SFX, PostHog untuk analisa views (pemilik)
- `pipeline/sfx.py`: sumber utama efek suara = rekaman asli Openverse (API publik tanpa key), lisensi CC0/PDM/CC BY saja
  (tanpa share-alike, NC, ND). Rekaman acak per reel; CC BY otomatis dikreditkan di caption ("Efek suara (Openverse): ...").
  Gagal/kosong: earshot. Matikan: `SFX_OPENVERSE=0`.
- `pipeline/posthog_kirim.py` (step di workflow `diagnosa`): tiap cuplikan insight jadi event PostHog `reel_snapshot`
  (views, reach, skip, porsi ditonton, simpan/bagikan per reach, kategori, pola_hook, jam, hari).

## 16 Des 2026 23:10 — dunia 3D clay dari kode, tahap 1 (pemilik pilih "dunia 3D clay dari kode")
- Baru `remotion/src/clay.tsx` (three.js lewat @remotion/three): 6 set diorama clay dari primitif (meja, celengan, grafik, kota, pasar, rumah),
  bahan clay matte dengan tekstur bekas jari (canvas, tanpa aset), matahari hangat + bayangan lembut, langit pagi/sore/malam, kabut tipis,
  lingkungan luar (bukit, pohon, rumah jauh, awan) atau dalam ruangan (dinding, jendela, rak). Koin jatuh menumpuk, batang grafik tumbuh, mobil lewat.
- `sinema.py`: Gemini memilih `set3d` dan `waktu` per adegan. `produksi.py`: `CLAY=1` (variabel repo) memakai clay, tanpa gambar AI; render WebGL `--gl=swangle`.
  Bawaan masih `CLAY=0` sampai pemilik menyetujui contoh. Render lokal ±0,4 dtk/frame (reel 60 dtk ±12 menit).
- Openverse: akses anonim dari runner ditolak (HTTP 401). Pakai secret `OPENVERSE_CLIENT_ID` + `OPENVERSE_CLIENT_SECRET`; tanpa itu SFX earshot.

## 16 Des 2026 23:30 — clay jadi standar, tokoh clay, label dihapus, repost reel arsip (pemilik)
- Pemilik setuju contoh clay: `CLAY=1` bawaan (produksi dan uji-reel). Tokoh clay fiktif (badan, kepala, rambut/jilbab, mata berkedip, mulut
  senyum/sedih) dengan aksi diam, lambai, tunjuk, senang, sedih, pikir; Gemini memilih per adegan; maks 2 per adegan; harga wajar tanpa tokoh.
- Label teks pada benda ("Lampu Kota", "Buku Catatan") dihapus untuk semua gaya.
- Reel yang diarsip pemilik (sinema dengan label): andai_nabung, rapikan_2027, mulai_umur, inflasi, simpanan_timpang, rupiah_2027, wapres_lhkpn,
  berita_aksi, berita_makro. Dibuat ulang lewat `detak.ANTREAN` r2-r10 (r1 = dana_darurat versi suara Orus). Antrean terbit maks 1/hari,
  slot a rutin tetap jalan, total tetap maks 2/hari, jam tayang 07:00-21:30.

## 17 Des 2026 16:44 — konten terlalu normatif (pemilik)
- Keluhan: beda kategori tapi ujungnya diversifikasi, dana darurat, aset aman; info normatif, kurang fakta baru. Target: keuangan advance, penjelasan simpel.
- `naskah.py`: blok DAGING di prompt + `cek_normatif` (tolak nasihat pemula kecuali bagian topik).
- Baru `pipeline/daging.py`: 9 topik mekanisme (rumus, aturan resmi bersumber, data Yahoo ^JKSE). Fakta regulasi dicek 17 Des 2026:
  batas manfaat ekonomi pinjaman daring konsumtif 0,3%/hari (tenor <= 6 bln) dan 0,2%/hari (> 6 bln), total biaya+denda maks 100%
  (SEOJK 19/SEOJK.06/2025; angka 0,1% dari SEOJK 19/2023 sudah dicabut); dividen OP dalam negeri 10% final, dikecualikan bila
  diinvestasikan di Indonesia paling lambat akhir Maret tahun berikutnya dan ditahan 3 tahun pajak (UU PPh jo. HPP, PMK 18/2021);
  PPh final bunga deposito 20%, kecuali saldo <= Rp7,5 juta (PMK 212/2018).
- `topik.PEMULA` keluar dari rotasi otomatis. `instrumen.py`: daftar emas dan RDPU diganti mekanisme (kurs, bunga riil, pajak reksa dana).
- Antrean: draf r2-r5 (andai_nabung, rapikan_2027, mulai_umur, inflasi) dibatalkan; diganti d1-d6 topik daging, selang-seling dengan r6-r10.
- 17 Des 2026 16:55: topik `trading_ai` (pemilik: kenyataan trading pakai AI yang "tinggal ditinggal"). Empat contoh viral di X
  memakai template sama; sebagian mengaku sendiri hasilnya simulasi/paper trading, satu memakai leverage 10x stop 0,28%. Fakta pembanding:
  polbots.com (BTC 5/15 menit Polymarket 1-7 Nov 2026: 70% dari 23.104 dompet rugi; biaya taker US$1,19 juta), Polymtradebot (2.500 bot
  28 hari: 32% untung; 786 bot win rate >= 70%: 31% untung), Pantera Research Lab 2026 H1 (146 dari 1,75 juta dompet untung 6 bulan
  beruntun), Chague dkk. (97% day trader Brasil > 300 hari rugi), Barber dkk. 2014 (< 1% day trader Taiwan konsisten untung), Bareskrim/LPSK
  (NET89 janji 1%/hari, Ponzi, restitusi sekitar Rp1,5 triliun untuk 7.871 korban). Nama akun X tidak disebut. Antrean d7 (setelah r1).

## 17 Des 2026 malam: selingan kasta
- Referensi pemilik (reel merge kentang/helikopter/kucing, 18,9 rb sampai 1,2 jt like): benda kecil jatuh, dua yang sama melebur naik tingkat, penghitung.
- Baru: `remotion/src/tier.tsx` (fisika Verlet 2D, labu neon, koin clay berkode kasta, tangga kasta kiri, penghitung koin, kamera dorong saat kasta puncak lahir),
  `pipeline/selingan.py` (kasta_emiten, kasta_instrumen), kategori rotasi `selingan` 2/minggu.
- Fakta: Peraturan BEI I-X 2026 (kriteria harga/likuiditas PPK dihapus 28 Sep 2026, 92 keluar, 42 tetap), syarat semesta IDX80 Mei 2026, LPS 3T, PP 91/2021, OJK kripto 10 Jan 2025.
- Pelajaran referensi animasi: bahan tidak polos (noise, kotor, variasi kekasaran), cahaya memantul, kamera setinggi mata; cerita bertokoh dengan papan angka besar per babak dan cliffhanger.

## 17 Des 2026 18:00: durasi per kategori
- Pemilik setuju ikut data. Selain bedah saham, perpanjang (+1 kalimat per adegan + adegan "intinya") dimatikan; maksimal 12 kalimat (~45 dtk).
- Riset: Head of Content 2026 (median keuangan pribadi 39 dtk), Socialinsider 2026 (45-60 dtk median views tertinggi), Buffer 2026 (di bawah 90 dtk durasi hampir tidak berpengaruh ke jangkauan).
- render-ulang: path keluaran absolut. Openverse: workflow `openverse-daftar` (email diisi pemilik saat run), kredensial di Supabase pribadi.

## 17 Des 2026 19:00: aturan per segmen yang belajar sendiri
- Pemilik: aturan lebih bersegmen per kategori dan jenis, autopilot belajar dari data, ubah aturan tanpa persetujuan.
- `pipeline/aturan.py`: 16 subjenis (bedah tunggal/kilat, kasta, instrumen volatil/lindung/pendapatan, makro dampak, aksi korporasi, tokoh,
  tren, daging matematika/aturan/data pasar, kenyataan pahit, simulasi utang, pemula), aturan naskah masuk prompt; belajar tiap diagnosa.
- Belajar pertama (19 reel): pemula 10 -> 9 kalimat (reel ramai 43 vs 60 dtk); makro ditonton 11% pada 68 dtk, aksi 22% pada 73 dtk.
- r1 versi render ulang terbit 18 Des 07:15 WIB (versi lama diarsipkan pemilik).

## 17 Des 2026 23:30: pembawaan per subjenis
- Pemilik minta asesmen per kategori: 3D clay atau tidak, suara atau tidak, tokoh atau tidak, slide atau reel, berbasis data; pasang langsung bila yakin.
- Data: akun sendiri 26 reel (bedah saham terbaik; makro bersuara padat skip 74%); Virlo IG Okt-Nov 2026 (animasi 1,17x, tanpa suara 1,06x,
  voiceover 0,98x); Scrptly 998 reel (ucapan padat = jangkauan kecil); Emplifi (ucapan 3 dtk pertama +24,7% bertahan 10 dtk, musik saja +11,9% ulang);
  Socialinsider/Buffer/Fanpage Karma 2026 (Reels jangkauan, carousel simpan; keuangan Reels 32 vs carousel 29).
- Dipasang: `aturan.PEMBAWAAN` 17 subjenis, mode tanpa suara (`suara.mix(vokal=False)`), batas kata per segmen di prompt, makro 9 kalimat, aksi 10,
  eksplorasi 20% + belajar pembawaan, belajar idempoten (basis + n). Uji Actions: kasta_instrumen (musik), pinjol_setahun (penuh+tokoh), berita_makro (ringan).
- QC 18 Des dini hari: naskah berita_makro lolos validasi setelah toleransi kalimat (n..n+1, total +2) dan makro 10 kalimat; kasta_instrumen
  butuh izin_kata "dijamin" + 10 kata/kalimat. Render uji berhenti di TTS (kuota Gemini TTS harian habis, reset 15:00 WIB); uji lanjutan
  tidak dipaksakan supaya kuota dipakai produksi. QA produksi tetap menahan reel yang gagal.

## 20 Des 2026 — Openverse tersambung; SFX dan foto belajar dari data (pemilik: "hasil data analytic jadi decision tanpa persetujuan")
- Kredensial Openverse didaftarkan lewat workflow `openverse-daftar` di repo privat andiw72/valu.id (email pemilik tidak tampil di log
  repo publik ini), tersimpan di Supabase IHSG koleksi pribadi id `openverse`; uji cari audio berhasil. `pipeline/sfx.py` sudah membacanya,
  jadi SFX rekaman asli Openverse aktif mulai reel berikutnya (sebelumnya selalu jatuh ke earshot karena belum ada kredensial).
- `pipeline/gambar.py`: Openverse menjadi sumber foto stok ketiga setelah Pexels dan Pixabay (CC0/PDM/CC BY, potret, besar; foto berteks
  ditolak). Kredit "Foto: Openverse (pencipta, CC BY)" otomatis di caption. Matikan: `FOTO_OPENVERSE=0`.
- Pilihan SFX tiap reel dicatat (`meta.sfx`, `riwayat.sfx`: peran, sumber, kata cari). `aturan.py belajar` (workflow diagnosa) menilai
  views relatif terhadap median subjenis per kata cari (min 3 reel) -> bobot di `data/sfx_belajar.json`; `sfx.py` memilih kata cari 80%
  berbobot, 20% acak (eksplorasi). Bila earshot >= 1,3x lebih ramai daripada Openverse (min 4 reel per sumber), Openverse dimatikan otomatis.

## 20 Des 2026 01:00: gaya visual beragam + arahan sutradara
- Referensi pemilik: 10 gaya animasi Claude (matt_penny, 659 like/335 komentar), 9 gaya (tonistelk, 2,1 rb like/3,8 rb komentar), Blender+Claude+Seedance
  (pra-visual Blender jadi video realistis; Seedance = generator video AI berbayar, belum dipakai), jadwal dividen bergaya aplikasi bank
  (zahrul_zahni, 16,1 rb like, 94 dtk), terminal trading neon (luxalgo, 27,4 rb like), arahan animasi (varunmahaan_, 13,5 rb like, 17,8 rb komentar).
- Dipasang: gaya 3D kertas/blueprint/lowpoly, gaya 2D ponsel/terminal, pilihan visual per subjenis + belajar visual, kamera beralasan, momen hening.

## 20 Des 2026 02:00: variasi per reel di semua aspek
- Pemilik: jangan template; audio, visual, pembawaan variatif; keputusan dari riset data banyak; pipeline kerja ekstra.
- Riset (Parallel deep research): Postdom Okt 2026 (1.272 video: teks pembuka 1,79x, daftar 2,12x views + 1,39x simpan, cerita 1,5x, rekap 1,52x + 1,21x simpan,
  open loop 1,46x, 10-25 potongan/menit 1,53x), Refluenced 2025-26 (5.528 Reels), Blossom Nov 2026 (loop mulus 4,22x vs 2,24x; sering ganti sudut 5,81x vs 1,46x),
  Xiao dkk. Internet Research 2024 (2.511 video: potongan U terbalik, bicara cepat lebih banyak share), Emplifi 2026, TikTok Creative Center (keragaman +13%),
  Socialinsider 9,79 juta Reels Jan-Jun 2026 (45-60 dtk rata-rata views tertinggi).
- Dipasang: variasi.py (11 dimensi), konsumen di naskah (prompt), suara (laju + nada TTS), musik (4 suasana), clay (fov/tinggi/potong), gaya2d (aksen, pola, tata, gelembung chat),
  belajar per dimensi.

## 20 Des 2026 10:00: tinjau arahan semalam
- r1 (dana_darurat render ulang) belum terbit ulang: terbit-rilis TERBIT tertahan aturan "antrean didahulukan". TERBIT sekarang dikecualikan; r1 dijadwal 20 Des 17:15 WIB.
- 9 draf antrean (d1, r7, d3, r8, d2, r9, d4, r10, d6) diproduksi 18-19 Des sebelum pembawaan/variasi baru: draf dibuang dari riwayat supaya diproduksi ulang dengan aturan baru.
- pinjol_setahun: arah hook menegaskan 0,3% untuk tenor sampai 6 bulan (naskah uji sempat menyebut 0,2%).

## 20 Des 2026 pagi — optimasi produksi (skill ECC benchmark + latency-critical-systems)
- Ukur 3 run produksi sukses 19 Des: langkah Produksi 16,5-19,9 mnt. Celah terbesar satu run: render Remotion + QA ~10 mnt,
  sebelum rotasi ~5 mnt (belum jelas, kemungkinan pemilihan tren/topik), naskah Gemini 2,7 mnt (model pertama lambat, lalu ditolak 2x).
- Render: `--concurrency` bawaan sekarang = jumlah inti runner (`os.cpu_count()`, runner publik 4), dulu tetap 2. `CONC` tetap bisa menimpa.
- Pengukuran permanen: `produksi.tahap()` mencetak `[waktu] <tahap> <detik>` (pilih, bahan, rencana, naskah, suara, siap_render, render, qa)
  dan menyimpannya di `meta.waktu` + `riwayat.waktu`, supaya tahap paling lambat terlihat per reel dan optimasi berikutnya berbasis data.
## 20 Des 2026 (siang) — semua backlog arahan malam 19-20 Des
- Gaya 3D `nyata`: kamera setinggi mata (tinggi 1,9, fov 42), bahan roughnessMap + bump 0,04; still dicek (meja dan kota, objek utuh).
  Masuk daftar visual makro, tren, daging aturan, kenyataan pahit, simulasi utang, pemula, instrumen lindung; produksi meneruskannya ke clay.tsx.
- Kategori baru `aturan_main` (kuota 1/minggu, subjenis `aturan_bursa`, visual terminal/blueprint/nyata, suara penuh): `gocap_hilang`
  (harga minimum Rp1 sejak 28 Sep 2026, Kep-00136/BEI/09-2026), `trading_halt` (8%/15%/20%, Kep-00002/BEI/04-2025, kejadian 16 Okt 2026
  PR 093/BEI.SPR/10-2026), `fraksi_harga` (idx.co.id). Persentase ARB sengaja tidak dipakai (sumber berbeda; BEI mengumumkan aturan 2027 sebelum 31 Des).
- Seri bersambung `pipeline/seri.py`: rantai aturan_bursa (gocap, fraksi, halt) dan kasta (instrumen, emiten); teaser bagian berikutnya
  di penutup, rujukan bagian sebelumnya di pembuka, bagian berikutnya dipilih otomatis 1-3 hari setelahnya; nomor bagian masuk FAKTA.
- Papan angka per babak (variasi `papan`), dimensi variasi `caption` dan `belokan`, subtitle tidak menempel (gap 0,36em).
- Eksperimen frekuensi: slot c 15:17 WIB Selasa/Kamis/Sabtu 21 Des 2026-3 Jan 2027 (maks 3/hari hari itu). Dasar: median views per reel
  292/612/1.524/217 untuk 1/2/3/4+ reel per hari (37 reel, sampel kecil). Evaluasi 4 Jan 2027 di riset harian.
- Jalur "ide dari postingan orang" dan evaluasi terjadwal ditulis di docs/riset-harian.md. Openverse dicoret (sudah dikerjakan sesi lain).
- Uji trading_halt (20 Des): run 1-2 gagal validasi naskah (kalimat panjang, persona cerita dari VOXEL=1 di uji, judul seri berangka) lalu diperbaiki;
  run 3 lolos naskah tetapi TTS habis: Gemini TTS free tier 10 permintaan/hari per model (reset ~15:00 WIB), ElevenLabs sisa 16 dari 10.000 kredit.
  Uji berikutnya wajib `suara=uji` supaya kuota suara tersisa untuk produksi.

## 20 Des 2026 siang — skill Instagram dan ECC dipakai langsung di pipeline (pemilik: "jangan cuma dicatat")
- `pipeline/igskill.py` (adaptasi bahasa Indonesia dari skill MIT di akun pemilik; lisensi `docs/LICENSE-skill-ig.txt`):
  - ig-human: `bersihkan()` membuang karakter tak terlihat, em dash, kutip melengkung, elipsis dari tiap kalimat naskah dan caption.
  - ig-reel (hookscore): `skor_hook()` lima ciri hook (<= 10 kata, konkret, taruhan, inti di depan, sapa penonton); salam/pengantar maks 35.
    Skor < 50 = naskah diminta perbaiki (QC gaya, tidak mengikat di 2 percobaan terakhir). Skor dicatat `meta/riwayat.hook_skor`.
  - ig-caption: `cek_caption()` baris pertama <= 125 karakter tanpa salam/tagar, maks 5 tagar di akhir, satu ajakan, <= 2.200 karakter (QC gaya).
  - viral-hooks: dimensi variasi baru `pemicu` (penasaran, kontra, bukti, emosi, daftar, tanya, cerita, mitos, angka; tanpa "pengakuan
    pribadi" karena akun tanpa wajah). Pembuka diselaraskan dengan pemicu. Dipelajari otomatis dari views oleh `variasi.belajar`.
  - ig-audit: `aturan.audit_ig()` (workflow diagnosa) menghitung kelipatan outlier tiap reel terhadap median 30 reel akun sendiri,
    menulis `data/audit.json` + bagian di `data/aturan.md`; `belajar.playbook()` memasukkan hook reel sendiri yang meledak (>= 3x, ulangi
    pola) dan yang sepi (<= 0,5x, hindari) ke prompt naskah. Hasil pertama: BUVA 15,2x; lima reel 0,08-0,15x (pembuka "Tinggal 18 hari",
    "Rupiah diproyeksi", "Coba bayangkan bot", dst.).
  - ig-reply: `komentar.py` mengurutkan komentar sebelum dibalas: permintaan emiten, lalu pertanyaan, lalu like terbanyak (kuota per run terbatas).
  - riwayat sekarang menyimpan `hook` (kalimat pertama) untuk audit.
- ECC cost-aware-llm-pipeline: `gemini.STAT` mencatat model, detik, dan hasil tiap panggilan Gemini ke `meta.gemini`, dasar untuk
  mengatur urutan model bila satu model konsisten lambat (naskah 19 Des: 159 dtk di model pertama).
- Tidak dipasang ke pipeline: ig-carousel (aturan: semua Reels), ig-dm, ig-story, ig-profile (butuh tindakan manual di akun), ig-viral
  bagian menjelajah akun (sudah ada `peers.py` dengan kelipatan outlier yang sama).
- 20 Des siang, evaluasi pemilik atas uji gocap_hilang ("gitu-gitu aja, nggak bakal viral"): panel data di atas latar 3D = slideshow.
  Template baru `remotion/src/tangga.tsx`: satu dunia gerak utuh (sumbu harga/persen, bola harga jatuh memantul, lantai pecah + serpihan,
  rem darurat, layar membeku dengan cincin 30 menit, anak tangga melebar, bola pembanding, zona kategori, kata kinetik besar per babak,
  getar layar saat benturan, kamera sumbu bergerak antar babak). Tiga topik aturan_main ditulis ulang: POV "kamu", taruhan di kalimat 1,
  belokan di tengah, narasi mengikuti kejadian di layar. Subjenis aturan_bursa memakai visual `tangga`; alur babak tetap (variasi hanya pembuka/nada/penutup).
- 20 Des 11:52, pemilik setuju arah dunia gerak dan minta inovasi tanpa henti: `remotion/src/dunia.tsx` (dispatcher dunia gerak + wadah +
  tumpuk), `pipeline/dunia.py` (pembuat dunia per topik: volatility_drag -> tangga jt, deposito_riil -> wadah bocor pajak + uap inflasi,
  pinjol_setahun -> tumpuk balok harian menabrak plafon 100% di hari ke-334). Pilihan visual `dunia` masuk daging_matematika/daging_aturan;
  topik tanpa pembuat jatuh ke visual lain. aturan.belajar tidak lagi mengunci visual (pemenang bobot 2x). Bunyi plafon dan bocor.
  `data/inovasi.md` (daftar + antrean ide), riset harian wajib satu inovasi per run bergilir jenis.
- 20 Des 22:39: porsi emiten dikurangi (pemilik): harga wajar 4->3 (slot bebas dihapus, Sen/Rab/Jum tetap), aksi 2->1; simulasi/daging 1->2, aturan_main 1->2. Dasar median views per kategori di komentar rotasi.KUOTA.
- 20 Des 23:12, pemilik minta audit ideal (bukan berbasis risiko) atas reel yang sudah tayang + ambil keputusan: `pipeline/audit.py`.
  Per reel (>= 12 jam): Gemini multimodal (naskah + metadata + lembar 9 frame) menilai hook, pembawaan audio-visual, materi, tampilan (cacat),
  kalimat, alur (1-5, temuan, kalimat bermasalah, aturan umum); heuristik kalimat tanpa LLM; audit variasi lintas 14 reel (dominan > 45%,
  3x berturut-turut); audit QC (Spearman metrik QC dan skor vs kelipatan views). Keputusan otomatis `data/audit_keputusan.json`: pelajaran
  (aturan yang muncul di >= 2 reel) masuk prompt naskah; nilai variasi dominan dan gaya visual bercacat berat >= 2x dijeda (variasi._larang);
  prioritas perbaikan + temuan per reel di `data/audit.md` untuk riset harian. Rutin 3 reel per run diagnosa; manual workflow `audit`.

## 21 Des 2026 — [riset harian] dunia gerak `lomba`, perbaikan variasi dari audit
- Data (snapshot 20 Des + Windsor IG 21 Des): pajak_dividen (visual nyata, struktur mitos_fakta, pembuka tanya) 3.517 views, 43 simpan,
  10 share dalam <1 hari = reel terbaik per jam sejauh ini; volatility_drag (dunia tangga, mitos_fakta) 1.578; pinjol_setahun (dunia, cerita_pov,
  klaim) 185, wapres_lhkpn (blueprint, tanya_jawab) 187. Dua teratas sama-sama mitos_fakta; dipelajari otomatis setelah n >= 3 (variasi_belajar masih kosong).
  PostHog 822540 hanya berisi reel_snapshot (sama dengan snapshot.jsonl), tidak ada data baru.
- Inovasi (Senin, dunia gerak): `lomba` di remotion/src/dunia.tsx + pembuat urutan_return dan biaya_kecil di pipeline/dunia.py: dua jalur saldo
  berangkat dari titik sama, tiap babak membuka tahun berikutnya, label saldo muncul setelah kepala berhenti (nilai rumus dari pipeline),
  `hentak` (getar + bunyi dum di produksi.peristiwa_tangga), kurung merah `celah` berlabel selisih. Still lokal 4 babak dicek (area aman, label tidak tumpang tindih).
- Audit: (1) pemicu kontra/mitos menimpa jeda audit pada pembuka 'klaim' (sebab klaim tetap 3x berturut-turut); sekarang nilai yang dijeda
  tidak masuk lewat penyelarasan pemicu. (2) backlog musik ceria di topik serius: musik 'ceria' hanya untuk nada hangat/penasaran.
  Backlog subtitle terpotong: zona subtitle 1080-1340 sudah di area aman; kemungkinan besar efek lembar 9 frame saat kata memantul, tidak diubah.
- Riset: BEI belum memutuskan ARA/ARB 2027 (CNN, Kontan, Kompas, Bisnis 16 Des 2026; diumumkan sebelum 31 Des). Topik ARB tetap ditahan.
- QC: py_compile ok, tsc ok, still lomba ok; uji Actions run 50671327480 (urutan_return, visual=dunia, suara=uji) sukses: 1080x1920 h264/aac,
  -14,1 LUFS, klik 0, flicker 1 frame (di bawah ambang blokir 2). Catatan naskah uji: angka Rp15.808.000 dibulatkan jadi Rp16.000.000 (lolos cek angka).
- 21 Des 20:01: balasan komentar selektif (pemilik): reel biasa maks 6, reel hype (>= 20 komentar) hanya 5 top comment, komentar remeh dilewati, satu balasan per orang per reel (komentar.saring).
- 21 Des 20:02, pemilik: arsip reel / hapus komentar = kurang, jangan bingung. pipeline/sinyal_pemilik.py (2x pengecekan berturut-turut sebelum dianggap arsip), efek ke aturan._baris (views 0), topik.buat (topik+visual tidak diulang 21 hari), audit (catatan pemilik), komentar.minta (balasan dihapus = jangan ditiru). Balas selektif sudah dipasang sesi lain (86f95a9).

## 22 Des 2026 — [riset harian] subjenis baru `daging_pajak`
- Data (Windsor IG 22 Des 2026): pajak_dividen (nyata, mitos_fakta, pembuka tanya) melonjak ke 16.360 views, 309 simpan, 81 bagikan, 23 komentar
  (sekitar 13x median 1.198); volatility_drag 1.907 (mitos_fakta); harga_wajar 16 Des 1.032; rupiah_2027 1.262; wapres_lhkpn 210.
  pinjol_setahun dan berita_aksi 21 Des tidak muncul lagi di data 7 hari dan tercatat diarsip pemilik (data/sinyal_pemilik.json).
- Inovasi (Selasa, subjenis): `daging_pajak` di aturan.py (segmen, ATURAN, PEMBAWAAN visual nyata/ponsel/kertas, judul 2D "Bukti potong");
  pajak_dividen dipindah dari daging_aturan. Topik baru di daging.py: `pajak_jual_rugi` (PPh final 0,1% dari nilai jual bruto, rugi tetap dipungut;
  sisi lain: saat untung pajaknya 0,6% dari untung) dan `pajak_reksadana` (untung reksa dana bukan objek PPh, Pasal 4 ayat 3 huruf i; kupon
  obligasi di dalam portofolio kena 10% PP 91/2021 vs deposito 20%). Separuh reel daging_pajak memakai struktur mitos_fakta (topik.buat).
  `pajak_jual_rugi` masuk detak.ANTREAN (d8, visual nyata) setelah d6.
- Sumber fakta (dicek 22 Des 2026): pajak.go.id (PPh Pasal 4 ayat 2; PP 41/1994 jo. PP 14/1997; PP 91/2021; artikel DJP reksa dana 8 Feb 2021),
  opini.kemenkeu.go.id 4 Des 2026 (Pasal 244 PMK 81/2024), ortax.org 26 Okt 2026. Ide dan asal sudut dicatat di data/ide.md (baru).
- Riset: BEI masih belum memutuskan ARA/ARB 2027 (bantahan 16 Des 2026; CNN, Kontan, Kompas, CNBC, Bisnis); topik ARB tetap ditahan.
- QC: py_compile ok; uji Actions suara=uji: pajak_jual_rugi (visual nyata) run 50882756859 dan pajak_reksadana run 50882769192 sukses,
  1080x1920 h264/aac, -14,0 LUFS, klik 0, flicker 0. Naskah reksa dana membulatkan 5,85% jadi 6% (bulatkan_bahan) dan menulis "investor bukan
  objek pajak": contoh bunga diganti 5%/6% (hasil bersih satu desimal) dan arahan dipertegas (yang dikecualikan keuntungannya).

## 23 Des 2026 — [riset harian] gaya 2D `kapur`, sinyal arsip per gaya, kuota kasta
- Data (Windsor IG 23 Des 2026 + snapshot 22 Des): pajak_dividen (nyata) 21.343 views, 404 simpan, 108 bagikan, rata tonton 23,0 dtk;
  volatility_drag (dunia) 1.926; rupiah_2027 (nyata) 1.270; simpanan_timpang 1.209; harga_wajar 22 Des (clay, 90 dtk) 375.
  Pemilik mengarsip kedua reel blueprint 22 Des (wapres_lhkpn 211, biaya_kecil 369; audit: cacat tampilan berat, kartu mepet tepi atas)
  dan kedua reel kasta (19-20 Des) 21 Des. PostHog 822540 hanya reel_snapshot (sama dengan snapshot.jsonl).
- Keputusan: blueprint keluar dari semua daftar visual aturan.PEMBAWAAN; `sinyal_pemilik.visual_kurang` menjeda otomatis gaya yang >= 2x
  diarsip dalam 14 hari dan >= 75% dari reel gaya itu (sekarang: blueprint). Kuota selingan 2 -> 1 (batas bawah arahan pemilik "minimal 1x"),
  simulasi/daging 2 -> 3. daging_matematika mendapat `nyata`.
- Inovasi (Rabu, gaya visual): 2D `kapur` (gaya2d.tsx): papan tulis hijau tua berbingkai kayu y 236-1066 (di bawah bar atas IG, di atas zona
  subtitle), tiap kalimat ditulis kiri ke kanan dengan nomor langkah, baris terakhir digaris bawahi kapur aksen, maks 2 baris per kalimat.
  Isi tetap frasa tebal narasi (sudah lolos cek angka). Still lokal 3 frame dicek (area aman, tidak tumpang tindih, teks 2 baris terpotong rapi).
- Catatan data: harga_wajar 22 Des berdurasi 90 dtk (target ~60, `kartu.bedah_saham`); dipantau, belum diubah (n=1).
- QC: py_compile ok, tsc ok; uji Actions run 51151817830 (biaya_kecil, visual=kapur, suara=uji) sukses: 1080x1920 h264/aac, 37,1 dtk, -14,0 LUFS, klik 0, flicker 0.

## 23 Des 2026 malam — klip video Muse, Seedance, cuplikan (pemilik 20:23)
- Baru: `pipeline/video_ai.py`, `remotion/src/klip.tsx`, workflow `uji-video`, variasi `lapis`, gaya visual `rekaman` (7 subjenis), batas biaya US$10/30 hari.
- Uji: Muse kunci sah tetapi HTTP 402 billing_not_configured; Seedance (Nereo) kunci sah, harga 5 dtk 720p US$0,378 (2.0-fast) dan US$0,189 (2.0-mini),
  pesanan ditolak INSUFFICIENT_BALANCE; cuplikan Pixabay jalan; PEXELS_API_KEY tidak ada di secret. Biaya terpakai US$0.
- Klip gagal tidak menggagalkan reel: jatuh ke cuplikan, lalu dunia 3D.
- Dasar rancangan: caption referensi pemilik (videonya sendiri tidak bisa ditonton dari sini, hanya teks dan angka).
- Produksi uji kedua gagal karena Gemini menjawab daftar, bukan objek (sinema.py); sekarang sinema, naskah, dan sutradara menerima kedua bentuk.
- Naskah dari model kecil (gemini-3.5-flash-lite) terbukti lolos semua cek walau tidak bermakna ("Kamu kena apa? Return Rp100.000.000?"). `naskah._tanya_besar`
  menunggu model besar sampai 8 menit per reel sebelum memakai model kecil.
- Temuan belum diperbaiki (untuk riset harian): di `sinema.rencana` variabel `tk` (ticker) tertimpa oleh perulangan tokoh, jadi penanda angka kiri atas tidak
  pernah tampil di reel 3D. Perbaiki namanya, lalu pastikan tidak bertabrakan dengan `papan` sebelum dinyalakan.

## 23 Des 2026 malam: naskah dibuat bisa dipahami (keluhan pemilik)
- Sebab: aturan gaya menumpuk, kalimat dibatasi 6-12 kata, dan tidak ada yang mengecek apakah isinya bisa dimengerti.
- Baru: `paham.py` (kerangka penjelasan dan penonton uji), prompt `naskah.py` ditulis ulang, workflow `uji-naskah`. Aturan dan alasannya di AGENTS.md.
- Keluar rotasi: cicilan_flat, kpr_tenor, kartu_kredit, andai_nabung, pinjol_setahun, deposito_riil, biaya_kecil.
- Topik baru: sering_menang, per_puncak, laba_buyback, obligasi_turun, rights_issue (semua contoh hitungan, tanpa klaim data pasar).
- Antrean d6 (jebakan_dividen) dan d8 (pajak_jual_rugi) ditarik sebelum tayang, dibuat ulang sebagai d6b dan d8b.
- Uji teks: sering_menang 9/10, laba_buyback, volatility_drag, pajak_jual_rugi 8/10, lainnya 7/10. rights_issue gagal dua kali, lolos (7/10) setelah penjelasannya ditulis ulang.
- Batas: penonton uji adalah model Gemini, nilainya berayun 1-2 poin; ini saringan, bukan bukti penonton asli paham. Bandingkan dengan rasio tonton.
- Contoh revisi rata_rata_semu (55,7 dtk, tidak diposting): naskah tulisan tangan, nilai 6 dan 7/10, inti dan sebab tertangkap di dua uji.

## 24 Des 2026: tanpa 3D hiasan, dan salah hitung selisih harga wajar
- Keputusan pemilik: dunia 3D di belakang panel dilepas dari semua kategori. Gaya baru `bersih`; `rekaman` tidak lagi jatuh ke 3D. Aturan di AGENTS.md.
- Catatan data: pajak_dividen (sekitar 21 rb views) memakai gaya `nyata`; satu reel tidak cukup membuktikan 3D penyebabnya. Pantau rasio tonton.
- Salah hitung diperbaiki di kartu.py, topik.py, hw.tsx: "x% di bawah harga wajar" dulu memakai pembagi harga kini. WIFI (Rp745 vs Rp1.302) tertulis dan
  terucap 75%, yang benar 43%. Reel bedah saham yang sudah tayang memakai rumus lama.
- Judul "cara 1" di hw.tsx tidak lagi terpotong.
- Penulis naskah baru sempat menolak semua naskah bedah saham (dua uji gagal): hitungan kalimat per adegan dilepas, frasa 5 tahun diizinkan, kerangka
  tulisan tangan `kartu._penjelasan`, durasi kembali sekitar 63 dtk (tadinya 90-98). Bedah saham diterima mulai nilai 5 asal inti dan sebab tertangkap.
  Uji BMRI: lolos dengan 6/10, naskahnya masih padat istilah. Ini kategori yang paling perlu diperbaiki berikutnya.

## 24 Des 2026 dini hari: panggung 2D
- Koreksi pemilik: "tanpa animasi" bukan latar polos. Gaya `bersih` (beberapa jam umur) diganti `panggung`; 3 aturan pemilik ada di AGENTS.md.
- Ikon: @iconify-json/fluent-emoji-flat (Microsoft Fluent Emoji, MIT). Grafik hw_* harga wajar ikut diubah ke bentuk data yang berganti.
- Draf d6b dan d8b (latar polos) ditarik, dibuat ulang sebagai d6c dan d8c.
- Uji jalur produksi: harga wajar (BMRI, 67 dtk) dan berita makro (40 dtk, cuplikan nyata + panggung) lolos QA. pajak_jual_rugi (d8b) dirender ulang dengan arahan
  tangan dan jadi reel pertama gaya ini. d6b tidak ditayangkan (satu kalimat keliru soal cum-ex), diganti d6c setelah kuota TTS pulih 15.00 WIB.
- Penjaga baru: angka besar di layar wajib diucapkan; poin data yang tidak diucapkan dibuang; cuplikan uang asing ditolak untuk topik Indonesia; "Biosolar" tidak
  lagi dianggap kata terlarang "bio"; rencana ikon dibuat beberapa kali dan diambil yang paling nyambung.
- Kelemahan: saat model besar Gemini sibuk, pilihan ikon model kecil kadang lemah (nilai 4,6 sampai 7,4 di uji malam ini).

## 24 Des 2026 02:36 WIB: riset harian
- Data: pajak_dividen (daging_pajak) 24.701 views, 471 simpan, 129 bagikan (snapshot 23 Des 19:25 UTC), puluhan kali median 7 hari (sekitar 200-500).
  Follower baru per hari (Windsor IG) 2 -> 27 -> 40 -> 23 pada 19-22 Des, ikut reel itu. Harga wajar 23 Des 1.640 views, 27 simpan dalam 13 jam
  (98 dtk, sebelum potongan durasi). PostHog proyek 822540: tabel sessions kosong 10 hari terakhir, tidak ada data aplikasi untuk dikaitkan.
- Topik baru daging_pajak `pajak_kripto`: PPh 22 final 0,21% dari nilai tiap penjualan/pertukaran (PMK 50/2025 Pasal 12), 1% lewat platform luar negeri
  (Pasal 20), tanpa PPN (Pasal 2), berlaku 1 Agu 2025. Sumber: jdih.kemenkeu.go.id (teks PMK), pajak.go.id (siaran pers 1 Agu 2025). Contoh hitungan:
  Rp10 juta dijual 10 atau 20 kali setahun, semua angka dari rumus; `penjelasan` tulisan tangan.
- Gerak panggung baru `pungut` (inovasi Kamis, dunia gerak versi 2D): ikon lewat palang berulang, tiap lewat satu koin jatuh ke tumpukan, bunyi `tuk`.
- QC: py_compile ok, tsc ok, still lokal 5 frame (props reel d8b, satu aksi diganti `pungut`): tidak menabrak struk atau subtitle. Uji-naskah pajak_kripto dipicu.
- Uji-naskah pajak_kripto (run 51421648045): lolos, jelas 8/10, inti dan sebab tertangkap (model kecil, model besar sibuk). Tagar dikurangi ke 5 (cek caption gaya).

## 24 Des 2026 siang: sinema 3D dari data
- Pemilik menilai panggung ikon 2D downgrade dan memilih rasa contoh_reel_rata-rata_semu. Gaya bawaan baru `sinema3d`; panggung, ponsel, terminal, kapur
  tidak dipilih lagi. pajak_jual_rugi (d8b) terlanjur tayang pagi ini dengan panggung.
- Angka layar "Rp100 jt" kini disamakan dengan ucapan "Rp100.000.000" saat dicek.
- Uji produksi pertama memilih cuplikan layar hijau mentah (dinilai 8/10): kini ditolak lewat tag dan warna (`video_ai._layar_hijau`). Render 3D diperkecil
  0,62x lalu dibesarkan karena 60 detik video butuh 34 menit.
- 13:38 WIB: pemilik menyetujui rasa sinema 3D dari data dan minta lebih bervariasi ke depan. Riset harian kini menambah satu variasi tiap hari (tadinya dua
  kali seminggu).
- 24 Des 2026 13:39 WIB (pemilik): gaya sinema 3D disetujui, contoh `rata_rata_semu` boleh tayang setelah idenya diganti karena terlalu biasa.
  Topik baru `investor_rugi` (naskah tetap): reksa dana saham terbaik di Amerika 2000-2009 (+18% per tahun), investor tipikalnya rugi 11% per tahun.
  Sumber: Wall Street Journal 31 Des 2009 memakai data Morningstar (CGM Focus Fund; +80% di 2007, arus masuk US$2,6 miliar di 2008, -48% di 2008).
  Contoh rupiah hitungan sendiri: 48% x Rp118 juta = Rp56,64 juta. `rata_rata_semu` keluar dari rotasi. Antrean `x1`, sebelum `d6c`.
- Bentuk 3D baru: `kereta` (roller coaster, uang naik gerbong di puncak lalu terjun) dan `dua_arah` (panah naik dan panah jatuh). Topik bisa mengarahkan
  adegannya sendiri lewat kunci `s3d` di adegan (suasana, bentuk, bahan, kamera).
- Produksi 13:21 WIB gagal karena naskah `fraksi_harga` tidak lulus uji kejelasan dan percobaan terakhir salah jumlah adegan. Dua percobaan terbuang karena
  6 tagar, jadi kelebihan tagar sekarang dipotong sendiri.
- 24 Des 2026 14:32 WIB: pemilik menyukai `investor_rugi` (visual, cerita, ide, naskah). Dijadikan patokan mutu di AGENTS.md dan riset harian.
- 24 Des 2026 15:04 WIB (pemilik): pujian jangan berubah jadi template. `pipeline/segar.py`: tujuh alur cerita bergiliran (yang paling lama tidak dipakai
  didahulukan, tanpa bobot views), bentuk 3D memakai urutan yang sama, adegan khusus tidak boleh dipakai cerita lain selama 40 reel, laporan jenuh ke
  `data/segar.md`. Temuan: riwayat tayang tidak pernah menyimpan kunci `sinema3d`, jadi pencegah pengulangan 3D belum pernah bekerja; `terbit.py` kini
  menyimpannya. Semua topik ber-`penjelasan` sejak 23 Des memakai satu alur yang sama; sekarang bergilir.

## 25 Des 2026 02:36 WIB: riset harian
- Data (snapshot 24 Des 19:22 UTC): pajak_dividen tetap teratas 27.119 views, 524 simpan, 141 bagikan; trading_halt (aturan_main) 1.381 views dalam 8 jam,
  harga wajar 23 Des 1.898 views/30 simpan. pajak_jual_rugi 185 views di jam ke-3. `segar.py`: tidak ada yang jenuh, alur yang terpakai baru jejak_uang dan tabrakan.
- Riset: BEI resmi memperpanjang ARB 7% untuk 1 Januari-30 Juni 2027 (Kep-00186/BEI/12-2026, siaran pers PR No 0125/BEI.SPR/12-2026, 23 Des 2026;
  dimuat CNBC Indonesia, Katadata, detikFinance, SWA). ARA tetap 35%/25%/20% per rentang harga. Katadata: ARB turun dari 15% ke 7% sejak 19 Okt 2026.
  Backlog "ARB 2027" ditutup, ide 22 Des yang ditahan dipakai.
- Subjenis baru `aturan_sebab` (inovasi Jumat): aturan bursa berkerangka dengan sinema 3D, bukan dunia tangga. Topik `ara_arb_2027`, alur `tebakan`
  (belum pernah dipakai): batas 7% sehari hanya mencicil kejatuhan (turun 7% bertumpuk: hari ketiga hampir 20%, hari kelima lebih dari 30%, rumus 1-0,93^n)
  dan pesanan di bawah batas ditolak sehingga penjual antre. Persen ikut `bulatkan_bahan` (percobaan pertama 19,6%/30,4% ditolak validator).
  Masuk antrean `a1` setelah d6c supaya tayang sebelum 1 Januari 2027.
- Bentuk 3D baru `undakan` (data3d.tsx + sinema3d.py): anak tangga setinggi sisa nilai tiap baris hari/tahap, bola mundur sedikit lalu melompat turun, garis
  batas merah di tiap tepi, bunyi tuk saat mendarat. Dipilih otomatis untuk 3-5 baris berlabel hari/tahap.
- QC: py_compile ok, tsc ok, still lokal 6 frame (Chromium Playwright, label tidak bertabrakan). Uji-naskah 4 putaran: catatan penonton uji (25% membingungkan,
  metafora anak tangga, sebab tidak eksplisit) diperbaiki; versi akhir lulus (run 51655799759: inti dan sebab tertangkap, tanpa catatan, nilai 7).
  Uji-reel suara=uji (run 51655132383, naskah versi awal): QA lolos 49 dtk, flicker 0, klik 0, -14 LUFS; cuplikan pembuka ditolak (6/10), pembuka 3D dipakai.
  Prerelease uji tidak bisa dihapus dari sesi ini (izin rilis ditolak).
- 25 Des 2026 14:01 WIB (pemilik): tidak mau bayar video AI. Muse dan Seedance dimatikan di kode; klip hanya cuplikan gratis dan 3D. Posting TikTok lewat inbox diterima pemilik.
- 25 Des 2026 17:09 WIB (pemilik): caption tanpa sumber data, foto, audio, visual. Aset wajib atribusi (CC BY, Pexels, ElevenLabs gratis) berhenti dipakai.
- 25 Des 2026 17:11 WIB (pemilik): caption lebih manusiawi, sesekali kata gaul dan emoji (`igskill.suara_caption`). Gaya caption daftar bernomor diganti gaya reaksi. Caption draf d6c dan a1 ditulis ulang di `data/ubah_caption/`.
- 26 Des 2026 00:26 WIB (pemilik): draf inbox TikTok BMRI, WIFI, dan reksa dana terpotong dan rusak di tengah. Berkas yang dikirim utuh (durasi, gambar, suara dicek ulang; satu potongan unggah). Penyebab di sisi TikTok belum terbukti. Versi TikTok kini lebih ringan: keyframe tiap 1 detik, tanpa B-frame, maksimal 3 Mbps. Pantau draf berikutnya.

## 26 Des 2026 02:36 WIB: riset harian
- Data (Windsor IG, cache 25 Des): pajak_dividen 31.490 views, 597 simpan; harga wajar BMRI 25 Des (sinema3d, 74 dtk) 9.648 views, 95 simpan, 40 bagikan,
  rata-rata tonton 28 dtk dalam ~22 jam, kedua terbaik akun. investor_rugi 256 views, trading_halt 1.520. Pemilik mengarsip pajak_jual_rugi (panggung 2D) dan
  harga wajar 22 Des (clay 90 dtk). Follower baru 35 dan 54 pada 23-24 Des. PostHog 822540: hanya event pipeline (reel_snapshot, jadwal), tidak ada sesi aplikasi.
- Audit reel BMRI: penonton uji bingung di "pemilik minta 15%" dan "dikurangi modal kredit", adegan "kenapa" menjawab dengan kabar bagus, berita tidak tersambung
  ke hitungan, judul berita biru sulit terbaca. Perbaikan: `kartu._penjelasan` dan arahan cara 1/cara 2/kenapa/berita ditulis ulang (investor mengharapkan 15%,
  laba ditahan sebagai modal supaya bank boleh menambah kredit, "padahal ...", sambungkan berita ke laba/kas/dividen). `PapanHook`: kalimat panjang putih
  bergaris aksen; sub poin lempeng lebih besar dan terang.
- Ruang 3D baru `pelabuhan` (inovasi Sabtu; menjawab jenuh visual sinema3d 40%): dermaga malam, kontainer, derek gantri dengan kait berayun, air dan lampu
  natrium. Dipilih untuk kurs, ekspor-impor, dana asing.
- Topik baru `asing_jual` (daging_mat, alur `sisi_lain` pertama kali, antrean x2): net sell asing Rp106 T dari sisi pembeli. Ide dari reel MNC Sekuritas
  20 Des 2026. Fakta: riset Phintraco data 2 Jan-11 Des 2026 (Warta Ekonomi, EmitenNews, Herald 13 Des: beli Rp1.495,81 T, jual Rp1.601,47 T, net
  Rp105,66 T, IHSG -39,93%), BEI siaran pers 24 Des (Suara.com: Rp106,66 T s.d. 23 Des). Per Rp100 jual: Rp93 dibeli asing lagi, Rp7 lokal (hitungan sendiri).
  Percobaan pertama gagal validasi (Rp1.496 T dibulatkan `angka.bulatkan` jadi Rp1.500 T); angka disesuaikan.
- QC: py_compile ok, tsc ok, still lokal 6 frame (props reel 25-a, ruang diganti pelabuhan), periksa naskah tetap lolos lokal.
- Uji-naskah asing_jual (run 51838914470): lulus, jelas 9/10, inti dan sebab tertangkap, tanpa salah makna. Uji-reel suara=uji (run 51838916440): QA lolos
  58 dtk, flicker 0, klik 0, -14 LUFS; cuplikan pembuka ditolak (6/10), pembuka 3D pelabuhan dipakai; frame dicek: ruang pelabuhan, dua_arah, potong Rp93+Rp7, tanpa tabrakan label.
- 26 Des 2026 13:16 WIB (pemilik): variasi diperbanyak. Sinema 3D: 8 pembuka baru (`jam_pasir`, `retakan`, `gerbang`, `domino`, `pusaran`, `pendulum`, `lensa`, `gelembung`),
  3 bentuk data baru (`rebah`, `tabung`, `gunung`), 3 ruang baru (`arsip`, `gudang`, `langit`). Jumlah: 22 bentuk, 10 ruang. Pembuka dipilih `sinema3d.PEMBUKA`:
  kata di naskah menentukan bentuk yang cocok, riwayat menentukan yang paling lama tidak tayang. Menjawab laporan jenuh `panah` 83%.
  Menambah pembuka baru: tulis bentuknya di data3d.tsx, kata pemicunya di PEMBUKA, dan bunyinya di `peristiwa()`.

## 27 Des 2026 02:36 WIB: riset harian
- Data (Windsor IG, 20-27 Des): pajak_dividen 37.796 views, 707 simpan, 195 bagikan; harga wajar BMRI 25 Des 13.539 views, 146 simpan, rata-rata tonton 29 dtk
  (terbaik akun); WIFI 2.034, jebakan_dividen 1.852, trading_halt 1.548, Solar/Pertamax 1.462, investor_rugi 293. Pajak dan bedah saham sinema3d memimpin.
  `segar.py`: `panah` 83% dari 6 reel, tetapi keenamnya diproduksi sebelum pembuka baru 26 Des 13:21; belum ada reel sesudahnya, jadi tidak diubah lagi.
- Inovasi Minggu (dimensi variasi): `tebak` [0,1]. ~1,3 dtk sebelum titik tekan terdekat 55% durasi (titik momen hening `suara.mix`) isi layar disamarkan
  dan pil "Tebak dulu" muncul; layar jelas lagi saat angka diucapkan. Tanpa angka pengecoh. Dasar: efek generasi (Slamecka & Graf 1978; Potts & Shanks 2014).
  Versi pertama tanpa samar gagal di still: label -30% sudah tampil sebelum ditebak, jadi ditambah blur.
- Sinema 3D: `undakan` diberi debu saat bola mendarat; label anak tangga dinaikkan (dulu menutupi bola yang mendarat, terlihat di still ara_arb_2027).
- Topik baru `pajak_marketplace` (daging_pajak, alur `dua_orang` pertama kali, antrean x3): dua penjual omzet Rp20 juta/bulan (asumsi), potongan Rp100.000 vs Rp0;
  surat pernyataan omzet wajib dikirim lagi tiap awal tahun pajak. Sumber: PMK 37/2025 Pasal 6 ayat 2 dan 5a, Pasal 8, Pasal 10 (peraturan.bpk.go.id);
  siaran pers DJP 1 Okt 2026; pajak.go.id 29 Sep, 28 Okt, 12 Nov 2026 (Rp500 juta pertama tidak kena PPh, PP 55/2022 Pasal 60 ayat 2 jo. PP 20/2026; batas gabungan semua toko);
  Opini Kemenkeu 22 Sep dan 15 Okt 2026.
- Tantangan Minggu: calon arah "cetak terang" (duotone krem-navy-oranye, latar terang) di data/calon/, belum di kode; mengganti gaya dasar tetap keputusan pemilik.
- QC: py_compile ok, tsc ok, still lokal 9 frame (Chromium Playwright), `naskah.periksa` naskah tetap pajak_marketplace tanpa kesalahan.
  Uji-naskah 4 putaran (runs 51999997117, 52001094091, 52002591770, 52003555362): "surat tahun ini tidak menolong di Januari" rancu, "buatannya sendiri" salah
  makna (format baku PMK), "cara baru memungut" membingungkan; versi akhir lulus 8/10, inti dan sebab tertangkap. Sisa catatan: "cicilan pajakmu" di kalimat 12.
  Uji-reel suara=uji (run 51999999318, naskah versi awal, tebak=1): QA lolos 60,3 dtk, flicker 0, klik 0, -14 LUFS. Frame video: jendela tebak jatuh di
  "Rp500 juta" yang sudah disebut sebelumnya, jadi `tebakJendela` kini hanya memilih angka yang baru pertama kali diucapkan, dan layar jelas tepat saat kata
  angkanya muncul (still lokal ara_arb_2027: tebak sebelum "30%"). Cuplikan pembuka ditolak (7/10); satu cuplikan celengan dipukul palu diterima (8/10) di adegan
  puncak, klise yang perlu dipantau di `video_ai.sutradara`.
- 27 Des 2026 10:39 WIB (pemilik): reel ARB 2027 tayang dengan panah merah padahal `panah` sudah dilaporkan jenuh. Sebab: pengecekan hanya saat reel dibuat,
  drafnya dirender 25 Des. Sekarang bentuk yang tampil di >= 50% dari 6 reel 3D terakhir dilarang (juga untuk arahan `s3d`), dan `detak` merender ulang draf
  antrean yang memakainya sebelum tayang (`segar.perlu_disegarkan`, suara tetap, tanpa kuota TTS).

## 27 Des 2026 14:02 — foto nyata, kategori data publik, reel juara judol
- Permintaan pemilik: olah unggahan "Jabar juara judol dan pinjol" ditambah data, tayang 19:00, dan sesekali pakai foto atau potongan klip nyata.
- Topik baru `juara_judol` (`daging.py`): peringkat jumlah dibagi jumlah penduduk. Pemain judol 2025 (PPATK lewat ANTARA dan GoodStats): Jabar 2.927.602 =
  5,77% penduduk, urutan 7; Sumsel 7,23% urutan 1. Utang pinjol Des 2025 (OJK lewat Databoks): Jabar Rp23,94 T, Jakarta Rp15,62 T; dibagi penduduk BPS 2026
  (51,16 juta dan 10,67 juta) = sekitar Rp470 ribu dan Rp1,46 juta per orang.
- Foto nyata (`video_ai.foto`, Pixabay, dipilih Gemini nilai >= 7, tanpa wajah yang dikenali atau uang asing) dengan 4 gaya di `klip.tsx`: tumpuk, sobek, potong,
  kliping. Adegan bisa memintanya lewat `nyata`; sekitar 60% reel sinema3d lain mendapat satu foto atau klip nyata di tengah.
- Bentuk 3D baru `seratus` (dua kelompok 100 orang), khusus cerita ini (`segar.KHUSUS`).
- Kategori baru `data_publik` dengan subjenis `angka_viral`, `di_balik_harga`, `dulu_sekarang` (`aturan.py`).
- Workflow baru `terbit-nanti`: menunggu jam yang diminta lalu memicu `terbit-rilis`.
- Uji pertama meloloskan foto keluarga dengan wajah anak dan klip hutan (nomor gambar tertukar di penilaian banyak gambar). Sejak itu tiap foto dan klip diperiksa lagi
  satu per satu (`video_ai._lolos`: wajah, anak, merek, tempat asing; ragu = ditolak), klip diperiksa dari empat frame. Gambar yang sudah ditinjau dikunci lewat `pasti`.
  Workflow `pilih-gambar` menampilkan pilihan gambar satu topik dalam beberapa menit tanpa merender.

## 27 Des 2026 19:09 WIB — aturan "boom": satu reel per hari, naskah selesai sebelum render (pemilik)
- Permintaan: satu reel per hari yang naskahnya sudah maksimal sebelum tayang, bukan diperbaiki setelahnya; tampilan, variasi, dan suara tetap; penilaian tidak
  dari reel lama akun sendiri tetapi dari akun lain; siapkan jalan kembali.
- `pipeline/meja.py`: calon naskah dinilai dua juri dengan delapan pertanyaan berbukti kutipan, diadu dengan gagasan reel akun lain, direvisi paling banyak tiga
  putaran. Tidak lulus = tidak diproduksi. `kurasi.py` kini hanya menahan cacat berat pada video jadi.
- `pipeline/patokan.py`: 33 akun, 1.414 reel (180 hari), views asli dibagi median akunnya; 206 reel >= 4x median. Sepasang reel meledak dan reel biasa dari akun
  yang sama ditonton Gemini tanpa diberi tahu mana yang meledak. Batas panggilan Instagram per jam sempat habis (56 akun sekali jalan); sekarang daftar disimpan
  14 hari dan alamat video diambil hanya untuk akun yang dibedah.
- Studi luar: Trender, 231.626 reel (trndr.app, September 2026): pembuka situasi yang dikenali sekitar 25% di atas pembuka yang menjanjikan pelajaran. Adam Mosseri lewat Buffer
  (Oktober 2026): lama ditonton, suka per jangkauan, kirim per jangkauan.
- `belajar.playbook()` dan pilihan topik/gaya tidak lagi condong ke performa reel sendiri dalam mode ini.
- Jalan kembali: `data/mode.json` lewat workflow `mode` (boom atau lama). Mode lama memakai `detak_lama.py`, kuota lama, dan penulis lama. Cadangan kode: commit b7c6a8c.
- Bentuk 3D baru `lingkaran` (12 orang, uang berpindah), khusus topik contoh `arisan_terakhir`.

## 27 Des 2026 malam: ruang naskah dikalibrasi, reel contoh jatuh_80
- Patokan luar: 29 reel akun lain ditonton (13 meledak >= 4x median, 16 biasa, 18 akun). Membalik dugaan umum 85% lawan 44% (z +2,3), memancing emosi jelas 62% lawan 25%
  (z +2,0), pembuka berupa pertanyaan 15% lawan 50% (z -2,0). Sampel kecil dan banyak ciri diuji sekaligus: petunjuk, bukan bukti. AUC arena 0,61 (< 0,65): dicatat, tidak memblokir.
- meja.py: tiga juri suara terbanyak; wajib = pembuka, dibalik, sebab; `temuan` dihitung dan minimal satu juri harus mengakui (sebelumnya wajib semua juri; jawabannya berubah
  untuk naskah dengan angka sama dan cirinya tidak membedakan di patokan luar); batas kalimat lemah 15% panjang naskah; naskah tulisan tangan tidak ditulis ulang Gemini.
- arisan_terakhir v1 sampai v3 ditolak dan tidak dipakai (temuan lemah). jatuh_80 lulus di percobaan ke-8 dengan 7 dari 8; `menahan` belum terpenuhi.
- hitung_jatuh80.py + workflow `hitung`: hitungan data sendiri. 914 saham terbaca, 618 pernah jatuh 80%, 316 kemudian tinggal separuh lagi; lebih dulu 2x lipat 291, separuh 258.
- Reel contoh 2026-12-27-c1: draf, tidak masuk antrean, dijadwalkan tayang 28 Des 18:40 atas permintaan pemilik (daftar TERBIT).
- Saklar `mode` membatalkan detak yang menunggu juga; detak memakai main.

## 28 Des 2026 — riset harian: topik bunga_lps, angka resmi tidak dibulatkan
- Data akun 7 hari (Windsor.ai, insight IG): BMRI harga wajar 13.861 views (147 simpan, tonton rata-rata 29 dtk) jauh di atas reel lain (1.151-2.049).
  Sesuai aturan boom, angka akun sendiri hanya dicatat, tidak dikejar. Patokan luar diperbarui (workflow `patokan` n=40): 21 meledak lawan 26 biasa;
  pembuka berupa pertanyaan 24% lawan 58% (z -2,3), memancing emosi +1,8, membalik dugaan +1,4 (melemah dari +2,3 setelah sampel bertambah).
- Topik baru `bunga_lps` (daging_aturan, alur `tabrakan`, paling lama tidak dipakai): bunga simpanan di atas tingkat bunga penjaminan LPS membuat seluruh
  simpanan, pokok dan bunga, tidak dijamin. TBP 1 Des 2026-31 Jan 2027: bank umum 4,25%, BPR 6,5% (lps.go.id; ANTARA, Kompas, Bisnis 30 Nov 2026).
  Aturan tidak layak bayar dan cashback dihitung bunga: PLPS 1/2023, FAQ lps.go.id. 20 BPR/BPRS dicabut izinnya sepanjang 2026 s.d. 18 Des (CNBC Indonesia
  25 Des, Literasi Hukum 27 Des; 19 per 17 Des di Warta Ekonomi, Herald). Contoh Rp100 juta bunga 7% di BPR: tambahan Rp500.000 setahun = hitungan sendiri.
- Galat ditemukan: `angka.bulatkan_bahan` membulatkan persen >= 1 ke bilangan bulat (4,25% jadi 4%, 6,5% jadi 7%), sehingga batas resmi tertulis salah.
  Ditambah tanda `angka_pasti` per topik (bahan tidak dibulatkan); dipakai bunga_lps.
- uji-naskah: v1 gagal validasi angka (galat di atas); v2 meja 7,97, pembuka belum; v3 (pembuka langsung kerugian, kalimat pengisi dan cashback dibuang)
  LULUS 8,88, juri 8/8/8, paham 8/10. Masuk `detak.ANTREAN` x4; wajib tayang sebelum 31 Jan 2027 (TBP periode baru bisa berbeda).
- Jenuh `segar`: bentuk `runtuh` 44% dan visual sinema3d 80%. bunga_lps memakai retakan, menara, gerbang, timbangan, tabung (tanpa runtuh).
- Temuan data: reel x2 (asing_jual) dan x3 (pajak_marketplace) sudah tayang di Instagram 27 Des 13:45 WIB (Windsor.ai: DhcTvq1z0JU, DhcTppgzGhb), tetapi
  riwayat masih "draft", sehingga detak akan menilai lalu memposting ulang keduanya 29 dan 31 Des. Riwayat dikoreksi ke "terbit manual"; antrean berikutnya
  kini x4 bunga_lps (29 Des). Stok antrean lulus tinggal satu: 31 Des jatuh ke harga wajar.
- 28 Des 2026: slot 11:45 kosong karena naskah harga wajar AADI ditolak ruang naskah dua kali (nilai 3 dari 8; model Gemini besar sibuk). Sekarang harga wajar yang ditolak dua kali diganti stok antrean dan tidak lagi menghalangi produksi topik lain.
- 28 Des 2026: AADI hampir dibahas ulang (sudah tayang 13 Des). Sebab: ingatan hanya 12 reel terakhir, sementara ada permintaan AADI yang masuk setelah reelnya tayang. Sekarang emiten yang sudah tayang tidak diulang selama 90 hari (`permintaan.sudah_tayang`), kecuali dipaksa lewat KODE.

## 29 Des 2026 — riset harian: subjenis daging_gaji, topik naik_gaji_ter
- Data akun 7 hari (Windsor.ai, insight IG): BMRI harga wajar 14.076 views (149 simpan) tetap jauh di atas reel lain (1.194-2.176); jatuh_80 baru 493 views
  setelah beberapa jam. Aturan boom: hanya dicatat. PostHog dan Firecrawl tidak dipakai run ini (riset cukup dari Parallel Search).
- Riset: potongan PPh 21 gaji Desember ramai dijelaskan DJP (Kompas 24 Nov 2026, CNBC Indonesia 16 Des 2026). Topik `pph21_desember` (Rp540.000 = jatah Desember
  Rp155.000 + sisa sebelas bulan Rp385.000) ditolak ruang naskah dua kali (7,82 dan 6,95): temuannya sudah diketahui. Fungsinya dihapus.
- Pengganti `naik_gaji_ter`: tarif TER bulanan dikali seluruh gaji kotor (Lampiran PP 58/2023 di pajak.go.id; buku DJP Cermat Pemotongan; IAI; kawanpajak.com).
  Gaji TK/0 Rp12,5 juta (4% = Rp500.000) naik Rp100.000 jadi Rp12,6 juta (5% = Rp630.000): gaji bersih bulanan turun Rp30.000; hitung ulang Desember (PMK 168/2023,
  tarif Pasal 17): pajak setahun Rp7.500.000 jadi Rp7.680.000, gaji setahun +Rp1.200.000, bersih setahun +Rp1.020.000 (hitungan sendiri, ada assert di kode).
- uji-naskah: v1 (jejak_uang) 4,55; v2 (penyelidikan, pembuka kejanggalan) LULUS 8,0, juri 4/8/7, paham 7/10 inti dan sebab tertangkap; v3 (kalimat Desember diperjelas)
  5,7. Juri sangat berubah-ubah untuk naskah yang hampir sama (8,0 lalu 5,7). Naskah dikembalikan ke v2 yang lulus (dac2d37) dan masuk `detak.ANTREAN` x5.
- Subjenis baru `daging_gaji` (aturan.py: GAJI, ATURAN, PEMBAWAAN, judul 2D "Slip gaji"). Stok antrean lulus: x4 bunga_lps (29 Des), x5 naik_gaji_ter. Masih kurang dari 3.
- Catatan: varians meja tinggi (selisih 2,3 poin untuk perubahan empat kalimat); patut diukur dengan menilai naskah yang sama 3x sebelum mengubah ambang.

## 29 Des 2026 12:17 WIB — balik ke 2 reel per hari (pemilik)
- `data/mode.json` = lama. Eksperimen 3 reel (Selasa, Kamis, Sabtu) dihentikan. Antrean x4 dan x5 dipakai bersama lewat `detak.ANTREAN`.
- Reel c1 (jatuh_80) tayang 28 Des 19:00 WIB, tetapi run mati di batas 20 menit (pasang ffmpeg 18 menit) sebelum mencatat riwayat, komentar arahan, dan TikTok. Riwayat dilengkapi.
- Perbaikan: batas run 40 menit, ffmpeg dibatasi 5 menit, terbit yang mati diulang, dan caption yang sudah tayang tidak diposting dua kali (`ig.sudah_tayang`).
- 12:49 WIB: juri naskah dinyalakan lagi di aturan 2 per hari sebagai perbaikan (revisi sampai 3 kali), bukan penghalang; tidak lulus = calon nilai tertinggi dipakai (`meja.pilih(wajib=True)`).

## 30 Des 2026 — riset harian: bentuk 3D `iris`, topik pajak_undian
- Data akun 7 hari (Windsor.ai, insight IG): BMRI harga wajar 14.334 views (151 simpan, tonton 29 dtk) dan WIFI 2.064 (tonton 23 dtk) tetap teratas;
  bunga_lps 1.428 views dalam sehari dengan 9 bagikan (rasio bagikan tertinggi setelah BMRI); jatuh_80 terendah (1.073, tonton 13 dtk). Tidak ada perubahan aturan dari data.
  PostHog dan Firecrawl tidak dipakai run ini (riset cukup dari Parallel Search).
- `segar`: alur `penyelidikan` 4 dari 10 reel terakhir, visual sinema3d 70% (jenuh). Topik baru memakai alur `jejak_uang` (paling lama tidak dipakai) dan bentuk baru `iris`.
- Topik `pajak_undian` (daging_pajak): hadiah Rp20 juta dari undian dipotong PPh final 25% (Rp5.000.000), dipotong sebelum hadiah diserahkan, barang dinilai harga pasar
  (PP 132/2000 dan penjelasannya; PER-11/PJ/2015 Pasal 3; Buku Saku DJP Hadiah Undian 2023, pajak.go.id). Hadiah lomba orang pribadi: PPh 21 tarif Pasal 17 x bruto,
  lapisan pertama 5% = Rp1.000.000 (PER-11/PJ/2015; PMK 168/2023; DDTCNews 27 Okt 2026; kawanpajak.com 26 Des 2026; Taxnow 8 Des 2026). Hitungan sendiri dengan assert.
- uji-naskah (run 52599332057): LULUS meja 7,73, juri 8/7/6 (belum: temuan), paham 8/10 inti dan sebab tertangkap. Masuk `detak.ANTREAN` x6. Stok lulus: x5, x6.
- Inovasi Rabu (gaya visual): bentuk 3D `iris` di data3d.tsx + sinema3d.py: dua balok sama besar (`data.utuh`), pisau memotong lapisan setebal potongannya, lapisan
  jatuh ke depan, label di atas sisa balok, bunyi retak/tuk. Dipilih otomatis untuk banding 2 baris yang membawa `utuh`.
- QC: py_compile ok, pytest 14 lulus, tsc ok, still lokal 6 frame (versi pertama: potongan keluar layar dan label menimpa balok, diperbaiki), uji-reel suara=uji
  (run 52599392501) QA tanpa kesalahan (53,5 dtk, flicker 0, klik 0, -14 LUFS), frame video dicek: iris terbaca jelas.

## 31 Des 2026 — riset harian: bentuk 3D `pasir`, topik tarif_transjakarta (belum lulus meja)
- Data akun 10 hari (Windsor.ai, insight IG): BMRI harga wajar 14.532 views (152 simpan, tonton 29 dtk) tetap teratas; ADRO harga wajar 3.711 views dalam sehari
  (58 simpan, 124 suka, dari permintaan komentar); asing_jual 2.220; WIFI 2.087. Terendah jatuh_80 1.103 (tonton 13 dtk) dan pajak_marketplace 1.212. Pola sama dengan
  kemarin (bedah saham unggul jauh), kuota harga wajar sudah 3/minggu: tidak ada perubahan aturan. ADRO 83,7 dtk, masih di atas sasaran 60 dtk (prioritas audit 1).
  PostHog tidak dipakai run ini; Firecrawl tidak dipakai (riset cukup dari Parallel Search).
- `segar`: visual sinema3d 80% dari 10 reel (jenuh). Jawaban: bentuk data baru `pasir` (lihat bawah). Alur terlama: sisi_lain, lalu mundur.
- Riset: tarif Transjakarta Rp3.500 (sejak 2005, SK Gubernur 1912/2005) jadi maksimal Rp5.000 per 3 jam mulai 2 Januari 2027 (Pergub DKI 31/2026; Dishub DKI 26 Des;
  Kompas.com 28 Des; CNN Indonesia 26 dan 29 Des 2026). UMP DKI 2005 Rp711.843 (BPS; detikNews dan Tempo 1 Nov 2005), 2020 Rp4.276.349 (Pergub 121/2019; CNBC Indonesia),
  2026 Rp5.729.876 dan 2027 Rp6.136.941 (Kepgub 1270/2026; siaran pers Pemprov 20 Nov 2026; Antara). Upah sejam = 1/173 upah sebulan (PP 35/2021 Pasal 32 ayat 2).
  Hitungan sendiri (assert di kode): satu tiket = 51,0 menit kerja UMP (2005), 8,5 (2020), 6,3 (2026), 8,5 (2027).
- Topik `tarif_transjakarta` (subjenis dulu_sekarang, pertama kali terisi): tarif yang tidak naik sebenarnya turun terhadap upah; kenaikan 43% hanya balik ke beban 2020.
  uji-naskah 8 kali: v1 sisi_lain 4,68; v2 mundur 5,6; v3 tebakan 6,38; v4 3,4; v5 tabrakan 6,42; v6b 7,62 (juri 7/7/7); v7 6,75; v8 7,45 (juri 6/7/7, paham 9/10 inti dan
  sebab tertangkap). Satu-satunya syarat yang tetap gagal: "temuan yang belum diketahui pekerja 23-40 tahun pemilik aplikasi saham"; juri menilai topik ini trivia
  transportasi, bukan temuan keuangan. TIDAK dimasukkan ke `detak.ANTREAN`. Topik tetap terdaftar (bisa dipilih rotasi simulasi, juri merevisi saat produksi).
  Pelajaran: topik dulu_sekarang perlu mekanisme keuangan yang terasa ke dompet investor (bunga, pajak, kurs), bukan hanya harga layanan publik.
- Inovasi Kamis (dunia gerak di sinema 3D): bentuk `pasir` di data3d.tsx + sinema3d.py: dua jam pasir berkapasitas sama, pasir setinggi nilai/penuh mengalir ke bawah saat
  barisnya diucapkan, sorot hangat ke yang terberat, bunyi tuk. Dipilih otomatis untuk banding 2 baris `satuan: menit`; pembuka `jam_pasir` dihindari di reel yang sama.
- QC: py_compile ok, pytest 14 lulus, tsc ok, still lokal 4 frame (Chromium Playwright), uji-reel suara=uji (run 52825914595, naskah v1) QA tanpa kesalahan
  (43,9 dtk, flicker 0, klik 0, -14 LUFS), frame video dicek: dua jam pasir terbaca, label tidak bertabrakan.
- Stok antrean lulus tinggal x6 (pajak_undian). Di bawah 3: run berikutnya wajib mendahulukan satu topik daging yang lulus meja.

## 31 Des 2026 sore — reel PMK 95/2026 atas permintaan pemilik (`pnbp_tambang`)
- Reel ketiga hari itu, `2026-12-31-p1`, tayang di Instagram (DhmwsdnsHhw) dan masuk inbox TikTok. Permintaan: kaitkan ke emiten, pekerja, dan rakyat.
- Mekanisme: biaya tambang hanya diakui sampai 50% penjualan, sisanya dianggap untung (contoh jualan gorengan, hitungan sendiri dengan assert).
  AADI 16-77% dan PTBA sampai 156% dari simulasi Stockbit 29 Des 2026; belum ada daftar resmi perusahaan yang kena.
- Naskah menyajikan dua sisi (kas negara bertambah, investasi dan pekerja taruhannya), tanpa menyebut PHK karena tidak ada sumbernya, dan tanpa vonis ke pemerintah.
- uji-naskah: 2,78, gagal validasi, 4,1, lalu 8,12 (8 dari 8 syarat; tertahan karena tiga kalimat dinilai bisa dibuang). Saat produksi 7,27, tidak lulus penuh,
  dipakai lewat aturan 2 per hari. Tiga kalimat itu dipertahankan karena diminta pemilik atau menjaga akurasi.
- QA: 68,05 dtk (di atas sasaran 35-45 dtk), flicker 0, klik 0, -14,5 LUFS.
- Bila daftar perusahaan terbit: cek ulang angka, pertimbangkan reel lanjutan.

## 31 Des 2026 15:12 WIB — revisi pemilik untuk reel PMK 95 (`2026-12-31-p2`)
- Koreksi pemilik: jangan membuka dengan AADI, langsung kebijakan barunya; jangan kebanyakan angka, harus mudah dipahami.
- v2: buka dari aturannya, contoh gorengan tanpa nominal (laris, gede, tipis), emiten baru disebut setelah mekanismenya. 11 kalimat, 47,7 dtk (v1 68 dtk).
- Penonton uji 7/10, inti dan sebab tertangkap, tanpa salah makna. Juri naskah 5,45 (pembuka dinilai kurang memancing); tetap dipakai karena permintaan pemilik.
- Unggah Release gagal setelah render lolos QA: `terbit.rilis` kini mencoba sampai 4 kali, dan workflow `pulihkan-rilis` memulihkan hasil tanpa render ulang.

## 1 Jan 2027 — riset harian: `dua_saham_ihsg` (subjenis baru daging_indeks), stok antrean dipulihkan
- Data akun (Windsor.ai, IG 24-31 Des 2026, 13 reel): teramai harga_wajar BMRI 14.629 views (153 simpan) dan ADRO 4.870 (77 simpan); lainnya 773-2.237.
  Tersepi pnbp_tambang p2 773 views. Pola sama dengan data lama: bedah harga wajar menang jauh di views dan simpan. Kuota harga wajar tidak diubah
  (pemilik 20 Des mengurangi porsi emiten); dicatat sebagai dasar subjenis yang membongkar isi pasar, bukan emiten.
- Audit 31 Des (trading_halt) menyebut ambang halt 5% dan kejadian 16 Okt 2026 tidak nyata: keliru. Ambang 8% berlaku dan IHSG -11,57% pada 16 Okt 2026
  tercatat CNBC Indonesia 31 Des 2026. Keluhan hook (tanggal terdengar fiksi) tetap valid untuk revisi topik itu.
- Riset: IHSG 8.646,94 ke 5.151,49, -40,42%, hilang 3.495,45 poin (Okezone/RTI, Bareksa 30 Des; CNBC Indonesia 31 Des 2026). DSSA -301,09 dan BREN -294,64 poin,
  sekitar 17% (CNBC Indonesia, Bareksa, chatnews.id); 10 penekan 1.656,65 poin = 47,40% (Bareksa, demokratis.co.id). IDX High Dividend 20 -17,43% (Bareksa,
  Katadata Databoks). Metodologi IHSG capped free float market cap, cap 9% (Panduan Indeks COMPOSITE idx.co.id). Akhir 2025 BREN kapitalisasi terbesar 8,19%,
  DSSA ketiga 4,91% (IDX Daily Statistics 30 Des 2025; Kontan).
- Topik `dua_saham_ihsg` (alur mundur, bentuk iris/potong/menara/timbangan, tanpa `rebah` yang jenuh), subjenis baru `daging_indeks` (aturan.py: INDEKS, ATURAN,
  PEMBAWAAN, JUDUL_2D). uji-naskah: v1 6,68 (temuan, dikirim); v2 meja 8,68 lulus tetapi penonton uji 7/10 dengan 3 kalimat membingungkan; v3 penonton 9/10 tetapi
  juri 5,5 (jawaban langsung habis, kalimat angka); v4 LULUS meja 8,75 (juri 8/8/6) dan paham 8/10. Masuk `detak.ANTREAN` sebagai x7 (stok lulus sebelumnya 0).
- QC: py_compile ok, pytest 14 lulus, naskah.periksa bersih; uji-reel suara=uji run 53030478518 QA tanpa kesalahan (49,7 dtk, flicker 0,
  klik 0, -14 LUFS); 7 frame dicek: angka dan label terbaca, tidak bertabrakan. Bentuk: lensa, iris, potong, menara, tabung.
- Catatan juri: naskah v4 yang sama dinilai 8,75 di uji-naskah dan 4,55 di uji-reel (ayunan > 4 poin). Aturan 2 per hari tetap memakai calon terbaik,
  tetapi bila meja menulis ulang saat produksi, cek naskah tayang x7. Usulan run berikut: rata-rata dua penilaian juri sebelum memutuskan revisi.

## 1 Jan 2027 siang — reel isu pergantian tahun atas permintaan pemilik (`truk_odol`)
- Rapor IHSG 2026 sudah tayang pagi (x7), jadi dipilih aturan yang berlaku hari itu: truk kelebihan muatan dilarang (Zero ODOL). Topik pertama subjenis `di_balik_harga`.
- Sudut: ongkos angkut irit selama ini dibayar semua orang lewat jalan rusak (taksiran Rp43 triliun setahun, sekitar Rp150 ribu per orang, hitungan sendiri), sekarang pindah ke harga barang.
- uji-naskah: v1 meja 8,55 lulus tetapi penonton uji salah menangkap sebab; v2 penonton 9/10, inti dan sebab tertangkap, juri v2 gagal karena JSON cacat.
- `meja.juri` sekarang bertanya ulang sampai 3 kali bila JSON juri cacat.
- ID `2027-01-01-t1`, diproduksi tanpa posting, tayang 18:45 WIB lewat `detak.TERBIT` (reel ketiga hari itu). Cadangan produksi 15:05 lewat `detak_lama.EKSTRA`.
- Render pertama lolos QA (52,2 dtk) tetapi reel soal truk tidak menampilkan truk dan domino muncul dua kali. Bentuk baru `truk` di data3d.tsx: arah -1 muatan menumpuk,
  aspal retak lalu amblas, satu peti jatuh; arah 1 muatan dua baris, memutar dua kali, lalu tiap peti diberi label harga. Khusus topik ini (`segar.KHUSUS`).
  Waktu kejadian sama dengan domino, jadi suara lama tetap pas. Render ulang lewat `data/ubah_spec/2027-01-01-t1.json` (kunci `panggung`).
- Juri saat produksi 5,95 (pembuka dan temuan belum terpenuhi), di uji pertama 8,55 untuk pembuka yang sama. Pembuka dipertahankan: pemilik 31 Des meminta langsung ke kebijakannya.

## 2 Jan 2027 — riset harian: bentuk 3D `bagi`, topik `garis_miskin` (belum lulus meja)
- Data akun (Windsor.ai, IG 26 Des-1 Jan, 14 reel): teramai harga_wajar ADRO 5.228 views (90 simpan, 27 dtk ditonton rata-rata); lainnya 1.129-2.244. Tersepi jatuh_80 1.129.
  Pola sama dengan sebelumnya (bedah harga wajar menang di views dan simpan); tidak ada perubahan kuota. segar.py: jenuh ruang pembuka `bursa`, bentuk `pusaran`, visual sinema3d.
- Inovasi Sabtu (gaya visual/animasi): bentuk 3D `bagi` di data3d.tsx + sinema3d.py (satu lempeng dipotong pisau jadi `data.bagi` bagian, pecahan abu-abu, potongan
  melompat dan bergoyang saat mendarat; retak per pisau, tuk saat mendarat). Dipilih otomatis untuk banding 2 baris ber-`bagi`. Menjawab jenuh `pusaran`.
- Topik `garis_miskin` (angka_viral, daftar ANGKA_VIRAL): ejekan "Rp22 ribu sehari tidak miskin" = garis BPS per kepala Rp669.235 (Maret 2026); rumah tangga miskin
  rata-rata 4,62 orang, Rp3.091.866 sebulan (BPS siaran pers 5 Agu 2026, Profil Kemiskinan Maret 2026 Tabel 5; ANTARA, CNBC, Bisnis, Kompas 5 Agu 2026); di atas UMP 2027
  tujuh provinsi, NTT Rp2.602.441 sampai Bengkulu Rp3.059.085 (Kemnaker lewat Bakom RI; Katadata 9 Des, Liputan6 10 Des, Kompas 11 Des 2026). Hitungan sendiri dengan assert.
- uji-naskah lima versi, tidak ada yang lulus: v1 4,93 (paham 10/10), v2 6,93 (paham 8/10), v3 5,68, v4 3,8 (juri 4/5/1), v5 6,33 (paham 6/10, satu salah makna).
  Syarat yang terus gagal: `temuan` dan `menahan` (juri menilai "per kepala" sudah diketahui penonton sasaran pemegang aplikasi saham). TIDAK masuk detak.ANTREAN.
  Naskah tersimpan v5. Run berikut: kembali ke kerangka v2 (paham terbaik) dengan temuan UMP di akhir, atau ganti sudut ke garis provinsi lawan UMP provinsi yang sama.
- QC: py_compile ok, pytest 14 lulus, tsc ok, still lokal 6 frame `bagi` (Chromium Playwright); uji-reel suara=uji run 53190151538 (naskah v2) QA tanpa kesalahan
  (65,8 dtk dengan suara uji, flicker 0, klik 0, -14 LUFS); 7 frame video dicek: lempeng terbelah 4 + pecahan, label tidak bertabrakan.
- Stok antrean lulus tetap 0 (x7 sudah tayang). Aturan lama berjalan dari rotasi, tetapi run berikutnya wajib mendahulukan satu topik daging yang lulus meja.
