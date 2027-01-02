# Aturan segmen: belajar dari data

Reel dinilai: 48, median views akun 1330.

- aksi_korporasi: tidak ada data baru (n 1), maks kalimat 10
- angka_viral: tidak ada data baru (n 1), maks kalimat 13
- aturan_bursa: tidak ada data baru (n 2), maks kalimat 11
- bedah_tunggal: tidak ada data baru (n 11), maks kalimat None
- daging_aturan: tidak ada data baru (n 4), maks kalimat 13
- daging_data_pasar: tidak ada data baru (n 1), maks kalimat 12
- daging_gaji: tidak ada data baru (n 1), maks kalimat 12
- daging_indeks: tidak ada data baru (n 1), maks kalimat 12
- daging_matematika: tidak ada data baru (n 4), maks kalimat 11
- daging_pajak: tidak ada data baru (n 3), maks kalimat 11
- di_balik_harga: n 1, views median 1650, ditonton 48%, durasi 52.2 dtk, maks kalimat 12 -> 12
- instrumen_volatil: tidak ada data baru (n 1), maks kalimat 11
- kenyataan_pahit: tidak ada data baru (n 1), maks kalimat 13
- makro_dampak: tidak ada data baru (n 6), maks kalimat 8
- pemula: tidak ada data baru (n 8), maks kalimat 9
- tokoh_publik: tidak ada data baru (n 1), maks kalimat 10
- tren_harian: tidak ada data baru (n 1), maks kalimat 9

## Variasi per dimensi
- struktur: terbaik kerangka (n {'tanya_jawab': 4, 'kerangka': 16})
- pembuka: terbaik klaim (n {'janji': 3, 'klaim': 3})
- penutup: terbaik loop (n {'tanya': 4, 'loop': 3, 'rekap': 3})
- nada: terbaik - (n {'lugas': 9, 'hangat': 8, 'penasaran': 6})
- belokan: terbaik pelaku_tak_terduga (n {'pelaku_tak_terduga': 3, 'biaya_tersembunyi': 3})
- caption: terbaik - (n {'daftar': 3, 'satu_cerita': 7, 'angka': 7, 'tanya': 4, 'reaksi': 4})
- tempo: terbaik - (n {'1.08': 8, '1.12': 7, '1.04': 10})
- musik: terbaik - (n {'tegang': 10, 'minimal': 7, 'tenang': 6})
- aksen: terbaik - (n {'#29E3FF': 4, '#9B8CFF': 7, '#F2B544': 3, '#22C38E': 6})
- tata: terbaik - (n {'2': 10, '1': 8, '0': 7})
- pola: terbaik - (n {'1': 8, '0': 9, '2': 8})
- kartu: terbaik - (n {'0': 14, '1': 11})
- potong: terbaik - (n {'1': 14, '0': 11})
- lapis: terbaik - (n {'tanpa': 13, 'cuplikan': 5})
- papan: terbaik - (n {'1': 14, '0': 11})
- tebak: terbaik - (n {'0': 5, '1': 7})

# Efek suara: belajar dari data
Reel dengan catatan SFX: 25.
- belum cukup data (minimal 3 reel per kata cari).

# Audit outlier (skill ig-audit)
Median views 30 reel terakhir: 1242.
## Meledak (>= 3x median)
- 2026-12-20-d3 pajak_dividen 19.23x | pemicu penasaran | struktur mitos_fakta | hook: Dividen saham kena pajak 10%.
- 2026-12-25-a harga_wajar 11.2x | pemicu - | struktur kerangka | hook: Kamu tahu saham BMRI sekarang Rp3.950?
- 2026-12-30-a harga_wajar 4.22x | pemicu - | struktur kerangka | hook: Saham ADRO sekarang Rp2.370.
## Sepi (<= 0,5x median)
- 2026-12-18-d5 desember_ihsg 0.0x | pemicu - | struktur - | hook: IHSG naik 7 kali di Desember.
- 2026-12-18-d7 trading_ai 0.0x | pemicu - | struktur - | hook: Coba bayangkan bot untung ribuan dolar.
- 2026-12-20-r8 wapres_lhkpn 0.0x | pemicu cerita | struktur tanya_jawab | hook: Andi Amran punya harta Rp1,7 triliun.
- 2026-12-22-a harga_wajar 0.0x | pemicu angka | struktur tanya_jawab | hook: Rp3.300. Itu harga saham RATU.
- 2026-12-24-x1 investor_rugi 0.0x | pemicu - | struktur kerangka | hook: Reksa dana ini untung 18% setahun, terbaik di Amerika selama satu dekade.
