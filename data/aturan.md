# Aturan segmen: belajar dari data

Reel dinilai: 38, median views akun 1241.

- aksi_korporasi: tidak ada data baru (n 1), maks kalimat 10
- aturan_bursa: n 2, views median 1528, ditonton 43%, durasi 39.5 dtk, maks kalimat 11 -> 11
- bedah_tunggal: tidak ada data baru (n 9), maks kalimat None
- daging_aturan: tidak ada data baru (n 2), maks kalimat 12
- daging_data_pasar: tidak ada data baru (n 1), maks kalimat 12
- daging_matematika: n 3, views median 1939, ditonton 38%, durasi 58.6 dtk, maks kalimat 12 -> 12
- daging_pajak: n 2, views median 12524, ditonton 53%, durasi 49.0 dtk, maks kalimat 11 -> 11
- instrumen_volatil: tidak ada data baru (n 1), maks kalimat 11
- kenyataan_pahit: tidak ada data baru (n 1), maks kalimat 13
- makro_dampak: tidak ada data baru (n 6), maks kalimat 8
- pemula: tidak ada data baru (n 8), maks kalimat 9
- tokoh_publik: tidak ada data baru (n 1), maks kalimat 10
- tren_harian: tidak ada data baru (n 1), maks kalimat 9

## Variasi per dimensi
- struktur: terbaik kerangka (n {'tanya_jawab': 4, 'kerangka': 6})
- pembuka: terbaik klaim (n {'janji': 3, 'klaim': 3})
- penutup: terbaik loop (n {'tanya': 4, 'loop': 3, 'rekap': 3})
- nada: terbaik - (n {'lugas': 5, 'hangat': 6, 'penasaran': 3})
- belokan: terbaik pelaku_tak_terduga (n {'pelaku_tak_terduga': 3, 'biaya_tersembunyi': 3})
- caption: terbaik - (n {'daftar': 3, 'satu_cerita': 3, 'angka': 4, 'tanya': 3})
- tempo: terbaik 1.08 (n {'1.08': 6, '1.12': 3, '1.04': 6})
- musik: terbaik - (n {'tegang': 5, 'minimal': 4, 'tenang': 4})
- aksen: terbaik #9B8CFF (n {'#29E3FF': 3, '#9B8CFF': 4, '#22C38E': 4})
- tata: terbaik 0 (n {'2': 7, '1': 5, '0': 3})
- pola: terbaik - (n {'1': 4, '0': 6, '2': 5})
- kartu: terbaik 1 (n {'0': 8, '1': 7})
- potong: terbaik 0 (n {'1': 8, '0': 7})
- lapis: terbaik - (n {'tanpa': 5, 'cuplikan': 3})
- papan: terbaik 0 (n {'1': 8, '0': 7})

# Efek suara: belajar dari data
Reel dengan catatan SFX: 15.
- belum cukup data (minimal 3 reel per kata cari).

# Audit outlier (skill ig-audit)
Median views 30 reel terakhir: 1241.
## Meledak (>= 3x median)
- 2026-12-20-d3 pajak_dividen 19.25x | pemicu penasaran | struktur mitos_fakta | hook: Dividen saham kena pajak 10%.
- 2026-12-11-a harga_wajar 13.93x | pemicu - | struktur - | hook: Kamu tahu BUVA sekarang Rp300?
- 2026-12-25-a harga_wajar 11.17x | pemicu - | struktur kerangka | hook: Kamu tahu saham BMRI sekarang Rp3.950?
## Sepi (<= 0,5x median)
- 2026-12-18-d5 desember_ihsg 0.0x | pemicu - | struktur - | hook: IHSG naik 7 kali di Desember.
- 2026-12-18-d7 trading_ai 0.0x | pemicu - | struktur - | hook: Coba bayangkan bot untung ribuan dolar.
- 2026-12-20-r8 wapres_lhkpn 0.0x | pemicu cerita | struktur tanya_jawab | hook: Andi Amran punya harta Rp1,7 triliun.
- 2026-12-22-a harga_wajar 0.0x | pemicu angka | struktur tanya_jawab | hook: Rp3.300. Itu harga saham RATU.
- 2026-12-24-x1 investor_rugi 0.0x | pemicu - | struktur kerangka | hook: Reksa dana ini untung 18% setahun, terbaik di Amerika selama satu dekade.
