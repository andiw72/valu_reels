# Aturan segmen: belajar dari data

Reel dinilai: 35, median views akun 1209.

- aksi_korporasi: tidak ada data baru (n 1), maks kalimat 10
- aturan_bursa: tidak ada data baru (n 1), maks kalimat 11
- bedah_tunggal: tidak ada data baru (n 9), maks kalimat None
- daging_aturan: tidak ada data baru (n 2), maks kalimat 12
- daging_data_pasar: tidak ada data baru (n 1), maks kalimat 12
- daging_matematika: tidak ada data baru (n 2), maks kalimat 12
- daging_pajak: tidak ada data baru (n 1), maks kalimat 11
- instrumen_volatil: tidak ada data baru (n 1), maks kalimat 11
- kenyataan_pahit: tidak ada data baru (n 1), maks kalimat 13
- makro_dampak: n 6, views median 604, ditonton 25%, durasi 49.3 dtk, maks kalimat 8 -> 8 (reel ramai lebih pendek (38 vs 67 dtk); rata-rata ditonton cuma 25%; terbaik berita_makro 1463 views pada 43 dtk.)
- pemula: tidak ada data baru (n 8), maks kalimat 9
- tokoh_publik: tidak ada data baru (n 1), maks kalimat 10
- tren_harian: tidak ada data baru (n 1), maks kalimat 9

## Variasi per dimensi
- struktur: terbaik kerangka (n {'tanya_jawab': 4, 'kerangka': 4})
- pembuka: terbaik klaim (n {'janji': 3, 'klaim': 3})
- penutup: terbaik loop (n {'tanya': 3, 'loop': 3, 'rekap': 3})
- nada: terbaik lugas (n {'lugas': 5, 'hangat': 4})
- belokan: terbaik pelaku_tak_terduga (n {'pelaku_tak_terduga': 3, 'biaya_tersembunyi': 3})
- caption: terbaik - (n {'daftar': 3, 'satu_cerita': 3, 'angka': 3, 'tanya': 3})
- tempo: terbaik 1.08 (n {'1.08': 5, '1.04': 5})
- musik: terbaik minimal (n {'tegang': 5, 'minimal': 3, 'tenang': 3})
- aksen: terbaik #9B8CFF (n {'#29E3FF': 3, '#9B8CFF': 3, '#22C38E': 3})
- tata: terbaik 2 (n {'2': 6, '1': 4})
- pola: terbaik 0 (n {'0': 5, '2': 5})
- kartu: terbaik 1 (n {'0': 7, '1': 5})
- potong: terbaik 0 (n {'1': 7, '0': 5})
- papan: terbaik 0 (n {'1': 7, '0': 5})

# Efek suara: belajar dari data
Reel dengan catatan SFX: 12.
- belum cukup data (minimal 3 reel per kata cari).

# Audit outlier (skill ig-audit)
Median views 30 reel terakhir: 1241.
## Meledak (>= 3x median)
- 2026-12-20-d3 pajak_dividen 19.25x | pemicu penasaran | struktur mitos_fakta | hook: Dividen saham kena pajak 10%.
- 2026-12-11-a harga_wajar 13.93x | pemicu - | struktur - | hook: Kamu tahu BUVA sekarang Rp300?
- 2026-12-25-a harga_wajar 10.92x | pemicu - | struktur kerangka | hook: Kamu tahu saham BMRI sekarang Rp3.950?
## Sepi (<= 0,5x median)
- 2026-12-17-a inst_crypto 0.0x | pemicu - | struktur - | hook: Satu bitcoin sekarang sekitar Rp832 juta.
- 2026-12-18-d5 desember_ihsg 0.0x | pemicu - | struktur - | hook: IHSG naik 7 kali di Desember.
- 2026-12-18-d7 trading_ai 0.0x | pemicu - | struktur - | hook: Coba bayangkan bot untung ribuan dolar.
- 2026-12-20-r8 wapres_lhkpn 0.0x | pemicu cerita | struktur tanya_jawab | hook: Andi Amran punya harta Rp1,7 triliun.
- 2026-12-22-a harga_wajar 0.0x | pemicu angka | struktur tanya_jawab | hook: Rp3.300. Itu harga saham RATU.
