# Aturan segmen: belajar dari data

Reel dinilai: 45, median views akun 1273.

- aksi_korporasi: tidak ada data baru (n 1), maks kalimat 10
- angka_viral: tidak ada data baru (n 1), maks kalimat 13
- aturan_bursa: tidak ada data baru (n 2), maks kalimat 11
- bedah_tunggal: tidak ada data baru (n 10), maks kalimat None
- daging_aturan: n 4, views median 1389, ditonton 37%, durasi 50.3 dtk, maks kalimat 12 -> 13 (reel ramai lebih panjang (56 vs 43 dtk); terbaik jebakan_dividen 1934 views pada 60 dtk.)
- daging_data_pasar: tidak ada data baru (n 1), maks kalimat 12
- daging_gaji: tidak ada data baru (n 1), maks kalimat 12
- daging_matematika: tidak ada data baru (n 4), maks kalimat 11
- daging_pajak: tidak ada data baru (n 3), maks kalimat 11
- instrumen_volatil: tidak ada data baru (n 1), maks kalimat 11
- kenyataan_pahit: tidak ada data baru (n 1), maks kalimat 13
- makro_dampak: tidak ada data baru (n 6), maks kalimat 8
- pemula: tidak ada data baru (n 8), maks kalimat 9
- tokoh_publik: tidak ada data baru (n 1), maks kalimat 10
- tren_harian: tidak ada data baru (n 1), maks kalimat 9

## Variasi per dimensi
- struktur: terbaik kerangka (n {'tanya_jawab': 4, 'kerangka': 13})
- pembuka: terbaik klaim (n {'janji': 3, 'klaim': 3})
- penutup: terbaik loop (n {'tanya': 4, 'loop': 3, 'rekap': 3})
- nada: terbaik - (n {'lugas': 7, 'hangat': 8, 'penasaran': 5})
- belokan: terbaik pelaku_tak_terduga (n {'pelaku_tak_terduga': 3, 'biaya_tersembunyi': 3})
- caption: terbaik - (n {'daftar': 3, 'satu_cerita': 5, 'angka': 7, 'tanya': 4, 'reaksi': 3})
- tempo: terbaik - (n {'1.08': 7, '1.12': 6, '1.04': 9})
- musik: terbaik - (n {'tegang': 9, 'minimal': 6, 'tenang': 5})
- aksen: terbaik - (n {'#29E3FF': 3, '#9B8CFF': 6, '#F2B544': 3, '#22C38E': 5})
- tata: terbaik - (n {'2': 9, '1': 7, '0': 6})
- pola: terbaik 0 (n {'1': 7, '0': 8, '2': 7})
- kartu: terbaik - (n {'0': 12, '1': 10})
- potong: terbaik - (n {'1': 12, '0': 10})
- lapis: terbaik - (n {'tanpa': 10, 'cuplikan': 5})
- papan: terbaik - (n {'1': 12, '0': 10})
- tebak: terbaik - (n {'0': 4, '1': 5})

# Efek suara: belajar dari data
Reel dengan catatan SFX: 22.
- belum cukup data (minimal 3 reel per kata cari).

# Audit outlier (skill ig-audit)
Median views 30 reel terakhir: 1204.
## Meledak (>= 3x median)
- 2026-12-20-d3 pajak_dividen 19.84x | pemicu penasaran | struktur mitos_fakta | hook: Dividen saham kena pajak 10%.
- 2026-12-25-a harga_wajar 11.55x | pemicu - | struktur kerangka | hook: Kamu tahu saham BMRI sekarang Rp3.950?
- 2026-12-30-a harga_wajar 4.07x | pemicu - | struktur kerangka | hook: Saham ADRO sekarang Rp2.370.
## Sepi (<= 0,5x median)
- 2026-12-18-d5 desember_ihsg 0.0x | pemicu - | struktur - | hook: IHSG naik 7 kali di Desember.
- 2026-12-18-d7 trading_ai 0.0x | pemicu - | struktur - | hook: Coba bayangkan bot untung ribuan dolar.
- 2026-12-20-r8 wapres_lhkpn 0.0x | pemicu cerita | struktur tanya_jawab | hook: Andi Amran punya harta Rp1,7 triliun.
- 2026-12-22-a harga_wajar 0.0x | pemicu angka | struktur tanya_jawab | hook: Rp3.300. Itu harga saham RATU.
- 2026-12-24-x1 investor_rugi 0.0x | pemicu - | struktur kerangka | hook: Reksa dana ini untung 18% setahun, terbaik di Amerika selama satu dekade.
