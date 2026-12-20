# Daftar inovasi valu_reels

Tiap baris satu inovasi yang dipasang (tanggal, jenis, nama, tempat, status). Riset harian WAJIB menambah minimal satu baris tiap run
(lihat docs/riset-harian.md "Inovasi tanpa henti"). Status: dipasang -> diuji (QA lolos) -> tayang -> dinilai (views vs median subjenis).

| Tanggal | Jenis | Nama | Tempat | Status |
|---|---|---|---|---|
| 2026-12-17 | dunia gerak | kasta (koin melebur naik kasta) | remotion/src/tier.tsx | tayang |
| 2026-12-20 | gaya visual | 3D nyata (kamera setinggi mata) | remotion/src/clay.tsx | diuji |
| 2026-12-20 | gaya visual | ponsel, terminal (2D) | remotion/src/gaya2d.tsx | diuji |
| 2026-12-20 | kategori | aturan_main / subjenis aturan_bursa | pipeline/aturan_main.py | diuji |
| 2026-12-20 | format | seri bersambung | pipeline/seri.py | dipasang |
| 2026-12-20 | dunia gerak | tangga (lantai pecah, rem darurat, tangga melebar) | remotion/src/tangga.tsx | diuji |
| 2026-12-20 | dunia gerak | wadah (bocor pajak, uap inflasi) | remotion/src/dunia.tsx | dipasang |
| 2026-12-20 | dunia gerak | tumpuk (balok harian menabrak plafon) | remotion/src/dunia.tsx | dipasang |
| 2026-12-20 | variasi | papan angka, belokan, caption | pipeline/variasi.py | dipasang |
| 2026-12-20 | jadwal | 3 reel Selasa/Kamis/Sabtu | pipeline/detak.py | dipasang |
| 2026-12-21 | dunia gerak | lomba (dua jalur saldo berpacu per tahun, celah di garis finis): urutan_return, biaya_kecil | remotion/src/dunia.tsx, pipeline/dunia.py | dipasang (still lokal lolos) |

## Ide antrean (ambil dari sini, coret bila dipasang; tambah ide baru dari riset)
- Dunia: timbangan (harga vs nilai, PER), jam pasir (waktu dan bunga majemuk), bola salju (majemuk/DCA), domino (rantai makro:
  BI rate -> bunga kredit -> cicilan), balon (gelembung valuasi meletus), ember berlubang
  (biaya kecil reksa dana), peta panas sektor (IHSG per sektor), antrean bid/offer (order book), magnet (dana asing masuk/keluar).
- Kategori/subjenis: istilah bursa 30 detik, kalender emiten (RUPS, cum date dividen), mitos vs data, "kalau dulu" (simulasi historis
  bersumber), pajak investasi, perbandingan negara (bunga, IHSG vs indeks lain), kasus nyata yang sudah inkrah.
- Visual: kertas guntingan (stop motion), papan tulis kapur, peta Indonesia, infografis tipografi penuh, layar split dua kemungkinan.
- Format: carousel IG (bila data mendukung), seri harian 5 hari, jawab komentar jadi reel, kuis tebak angka sebelum jawaban.
- Dunia lomba lanjutan: rata_rata_semu (jalur rata-rata vs saldo nyata), mulai_umur (start telat), dua instrumen setahun dari data Yahoo.
- Kategori: pajak kreator afiliasi PPh 22 0,5% mulai 1 Jan 2027, dikecualikan bila komisi setahun <= Rp500 juta dengan surat pernyataan (PMK 37/2025; Warta Ekonomi 18 Des 2026, cek dokumen PMK sebelum dipakai).
