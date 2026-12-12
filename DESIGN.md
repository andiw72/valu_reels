---
name: valu.id reels
version: 1 (13 Des 2026, keputusan pemilik)
format: google-labs-code/design.md (Apache-2.0)
colors:
  latar-atas: "#08162C"
  latar-tengah: "#0C2242"
  latar-bawah: "#103058"
  panel: "rgba(8,22,44,0.82)"
  panel-pekat: "rgba(8,22,44,0.88)"
  panel-garis: "rgba(255,255,255,0.14)"
  aksen-mint: "#2FC98E"
  biru: "#5B8FD6"
  teks: "#F4F5F7"
  teks-sub: "#B4BCC6"
  teks-redup: "#6B7280"
  naik: "#10B981"
  turun: "#EF4444"
  wajar-model: "#F59E0B"
  wajar-riwayat: "#5B8FD6"
typography:
  keluarga: Inter
  bobot: [500, 600, 700, 800, 900]
  angka: tabular-nums
  catatan: Web valu.id memakai IBM Plex Sans (maks 700). Reels tetap Inter 800/900 supaya angka hook tebal di HP.
rounded:
  sm: 8px
  md: 12px
  lg: 18px
  full: 9999px
canvas:
  ukuran: 1080x1920
  fps: 30
  area-aman: {x0: 120, x1: 960, y0: 250, y1: 1040}
  takarir: {y0: 1080, y1: 1340, x1: 850}
sumber-kode: remotion/src/kit.tsx (C, R, PANEL, Z, FONT), remotion/src/Cover.tsx
---

# DESIGN.md: valu.id reels

Satu sumber token warna, huruf, sudut, dan area aman untuk reels @valu.id. Kode membaca token dari `remotion/src/kit.tsx`;
file ini menjelaskan nilainya dan alasannya. Ubah token di kedua tempat sekaligus.

## Overview
Tenang, berbasis data, bukan hype. Penonton harus bisa membaca angka dalam satu detik dan bisa mengeceknya di valu.id.
Gaya sinematik (standar pemilik 12 Des 2026): gambar realistis per adegan, warm grade, gerak kamera pelan, data di atasnya.

## Colors
- Latar cover dan panel data: navy (#08162C ke #103058), sama dengan halaman /unduh/ web valu.id.
- Mint #2FC98E hanya aksen merek (cover, pil, outro). Hijau #10B981 dan merah #EF4444 hanya arah naik/turun.
- Amber selalu wajar model valu.id. Biru selalu wajar riwayat 5 tahun. Abu selalu harga sekarang.

## Typography
- Inter. Angka selalu tabular-nums (dipasang di akar `Reel.tsx`) supaya angka tidak bergoyang saat dihitung naik.
- Maksimal tiga ukuran huruf per adegan: angka utama, label, keterangan.

## Shape
- Sudut kotak hanya 8/12/18. Bulatan (titik, pil, tombol bulat) tetap bulat. Ilustrasi (mis. bentuk HP) boleh mengikuti bendanya.

## Cek sebelum render (diadaptasi dari impeccable, Apache-2.0)
- Satu adegan, satu gerakan utama. Penanda data muncul dalam 0,5 detik pertama adegan; tidak ada layar kosong > 0,5 detik.
- Tidak ada kartu di dalam kartu. Satu panel per adegan data.
- Semua teks di area aman; takarir tidak menutup angka.
- Kontras teks di atas gambar: panel atau scrim gelap, bukan teks langsung di atas bagian terang.
- Tebal hanya untuk angka atau kata kunci.

## Jangan
- Kata beli/jual/murah/mahal/rekomendasi di layar harga wajar; selalu ada "Bukan rekomendasi".
- Angka yang tidak ada di data (valu.id, rumus, sumber publik).
- Meniru tata letak, judul, atau aset akun referensi.
- Panel kaca bertumpuk, gradasi ungu-pink generik, ikon hiasan tanpa arti.
