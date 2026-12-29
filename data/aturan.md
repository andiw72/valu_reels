# Aturan segmen: belajar dari data

Reel dinilai: 40, median views akun 1241.

- aksi_korporasi: tidak ada data baru (n 1), maks kalimat 10
- angka_viral: tidak ada data baru (n 1), maks kalimat 13
- aturan_bursa: tidak ada data baru (n 2), maks kalimat 11
- bedah_tunggal: tidak ada data baru (n 9), maks kalimat None
- daging_aturan: tidak ada data baru (n 2), maks kalimat 12
- daging_data_pasar: tidak ada data baru (n 1), maks kalimat 12
- daging_matematika: n 4, views median 1402, ditonton 34%, durasi 57.7 dtk, maks kalimat 12 -> 11 (reel ramai lebih pendek (46 vs 58 dtk); terbaik asing_jual 2184 views pada 59 dtk.)
- daging_pajak: tidak ada data baru (n 2), maks kalimat 11
- instrumen_volatil: tidak ada data baru (n 1), maks kalimat 11
- kenyataan_pahit: tidak ada data baru (n 1), maks kalimat 13
- makro_dampak: tidak ada data baru (n 6), maks kalimat 8
- pemula: tidak ada data baru (n 8), maks kalimat 9
- tokoh_publik: tidak ada data baru (n 1), maks kalimat 10
- tren_harian: tidak ada data baru (n 1), maks kalimat 9

## Variasi per dimensi
- struktur: terbaik kerangka (n {'tanya_jawab': 4, 'kerangka': 8})
- pembuka: terbaik klaim (n {'janji': 3, 'klaim': 3})
- penutup: terbaik loop (n {'tanya': 4, 'loop': 3, 'rekap': 3})
- nada: terbaik - (n {'lugas': 6, 'hangat': 7, 'penasaran': 3})
- belokan: terbaik pelaku_tak_terduga (n {'pelaku_tak_terduga': 3, 'biaya_tersembunyi': 3})
- caption: terbaik - (n {'daftar': 3, 'satu_cerita': 3, 'angka': 5, 'tanya': 4})
- tempo: terbaik 1.08 (n {'1.08': 6, '1.12': 4, '1.04': 7})
- musik: terbaik minimal (n {'tegang': 5, 'minimal': 5, 'tenang': 5})
- aksen: terbaik #9B8CFF (n {'#29E3FF': 3, '#9B8CFF': 5, '#22C38E': 4})
- tata: terbaik 0 (n {'2': 8, '1': 6, '0': 3})
- pola: terbaik 0 (n {'1': 5, '0': 6, '2': 6})
- kartu: terbaik 1 (n {'0': 9, '1': 8})
- potong: terbaik 0 (n {'1': 9, '0': 8})
- lapis: terbaik - (n {'tanpa': 5, 'cuplikan': 5})
- papan: terbaik 0 (n {'1': 9, '0': 8})

# Efek suara: belajar dari data
Reel dengan catatan SFX: 17.
- belum cukup data (minimal 3 reel per kata cari).

# Audit outlier (skill ig-audit)
Median views 30 reel terakhir: 1242.
## Meledak (>= 3x median)
- 2026-12-20-d3 pajak_dividen 19.23x | pemicu penasaran | struktur mitos_fakta | hook: Dividen saham kena pajak 10%.
- 2026-12-25-a harga_wajar 11.2x | pemicu - | struktur kerangka | hook: Kamu tahu saham BMRI sekarang Rp3.950?
## Sepi (<= 0,5x median)
- 2026-12-18-d5 desember_ihsg 0.0x | pemicu - | struktur - | hook: IHSG naik 7 kali di Desember.
- 2026-12-18-d7 trading_ai 0.0x | pemicu - | struktur - | hook: Coba bayangkan bot untung ribuan dolar.
- 2026-12-20-r8 wapres_lhkpn 0.0x | pemicu cerita | struktur tanya_jawab | hook: Andi Amran punya harta Rp1,7 triliun.
- 2026-12-22-a harga_wajar 0.0x | pemicu angka | struktur tanya_jawab | hook: Rp3.300. Itu harga saham RATU.
- 2026-12-24-x1 investor_rugi 0.0x | pemicu - | struktur kerangka | hook: Reksa dana ini untung 18% setahun, terbaik di Amerika selama satu dekade.
