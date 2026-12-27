"""Uji pilihan gambar nyata satu topik tanpa merender reel: python3 pilih_gambar.py <topik> <folder>. Mencetak nomor gambar untuk dikunci lewat `pasti`."""
import datetime as dt
import os
import re
import sys

import topik
import video_ai as V


def main(nama, keluar):
    os.makedirs(keluar, exist_ok=True)
    b = topik.buat(nama, int(dt.date.today().strftime("%Y%m%d")), visual="sinema3d")
    kal = (b.get("naskah_tetap") or {}).get("adegan") or [[a["arah"]] for a in b["adegan"]]
    for i, a in enumerate(b["adegan"]):
        x = a.get("nyata")
        if not x or not x.get("cari"):
            continue
        maksud = re.sub(r"\*\*", "", " ".join(kal[i])) + (f" (gambar yang dicari: {x['maksud']})" if x.get("maksud") else "")
        try:
            if x.get("jenis") == "klip":
                f = os.path.join(keluar, f"k{i}.mp4")
                s = V._stok(x["cari"], 6, f, maksud, True, x.get("pasti"))
                open(os.path.join(keluar, f"k{i}.jpg"), "wb").write(V._petak(f)); os.remove(f)
            else:
                s = V.foto(x["cari"], maksud, os.path.join(keluar, f"f{i}"), x.get("n", 3), x.get("pasti") or ())[1]
            print("[pilih]", i, s, flush=True)
        except (V.Gagal, ValueError, KeyError) as e:
            print("[pilih]", i, "gagal:", str(e)[:200], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
