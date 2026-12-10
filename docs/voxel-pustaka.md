# Pustaka aset voxel (dibuat sekali, dipakai ulang tiap hari)

Dibuat manual di aplikasi Gemini atau Google AI Studio (gratis, bisa memakai gambar acuan supaya tokoh konsisten).
Simpan PNG dengan nama file persis seperti di bawah, kirim ke Claude; disimpan di branch `aset-voxel` folder `pustaka/`.
Tokoh: latar hijau polos #00FF00 (dipotong otomatis oleh `pipeline/potong.py`). Latar: rasio 9:16, tanpa orang.

## Gaya (tempel di akhir setiap prompt)
Cute stylized 3D voxel art, blocky cube-shaped characters with square heads and simple square eyes, chunky voxel details,
cinematic soft lighting, high detail, polished game-trailer render. Palette: deep navy blue, teal and mint accents, warm gold highlights.
No text, no letters, no logos.

## Latar (9:16, tanpa orang)
- bg_kamar: cozy small Indonesian bedroom at night, big window with rain and navy city lights, warm desk lamp, wooden desk with laptop and mug, bed with teal blanket, plants, bookshelf, open floor in the lower third.
- bg_meja: close-up of the same desk at night, open laptop, mug, plant, glowing lamp, rainy window bokeh behind, empty desk space in the lower middle.
- bg_kafe: cozy Indonesian coffee shop in the afternoon, wooden tables, plants, warm sunlight through big windows, open floor in the lower third.

## Tokoh
Buat gambar master dulu, lalu tiap pose: unggah master sebagai acuan + "Same character, same outfit and colors as the reference. Full body, centered, <pose>. Plain flat pure green background #00FF00, no shadow, no floor."

- dinda (master): young Indonesian woman about 23, voxel blocky style, navy blue hijab, burnt orange long-sleeve shirt, dark trousers, white sneakers, standing neutral, smiling.
- bima (master): young Indonesian man about 25, voxel blocky style, short black hair, teal hoodie, beige trousers, brown sneakers, standing neutral, smiling.
- koin (master): mascot, a thick round shiny gold coin made of voxels standing upright on short blocky legs, short blocky arms, cute face on the coin with two square black eyes and a small smile, hands on hips.

Pose manusia (dinda_*, bima_*):
- netral: standing relaxed, friendly smile
- bingung: holding a smartphone, scratching head, worried confused face
- mikir: arms crossed, thinking, looking to the side
- kaget: both hands on cheeks, mouth open, shocked
- senang: both fists raised, big happy smile
- dadah: waving one hand at the camera, smiling

Pose koin_*:
- pede: hands on hips, proud
- tunjuk: one arm pointing up to the side, explaining, enthusiastic
- kaget: arms up, shocked face
- senang: jumping happily, eyes closed smiling
- dadah: waving one arm high, happy
