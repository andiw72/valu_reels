"""Saklar aturan (pemilik 27 Des 2026 19:09: "siapin fallback, tinggal saya suruh balikin").

boom  satu reel per hari; naskah harus lulus ruang naskah (meja.py) SEBELUM suara dan render; patokannya reel akun lain, bukan reel valu.id.
lama  aturan sebelum 27 Des 2026: dua reel per hari, catatan dari reel sendiri, tanpa ruang naskah dan tanpa kurasi.

Membalikkan: python3 pipeline/mode.py lama  (atau workflow `mode`), lalu detak dimulai ulang. Cadangan kode utuh: commit b7c6a8c."""
import json
import os
import sys

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "mode.json")


def aturan():
    if os.environ.get("ATURAN_MODE") in ("boom", "lama"):
        return os.environ["ATURAN_MODE"]
    try:
        return "lama" if json.load(open(F)).get("aturan") == "lama" else "boom"
    except (OSError, ValueError):
        return "boom"


def boom():
    return aturan() == "boom"


if __name__ == "__main__":
    if sys.argv[1:2] and sys.argv[1] in ("boom", "lama"):
        import datetime as dt
        json.dump({"aturan": sys.argv[1], "sejak": dt.date.today().isoformat()}, open(F, "w"))
    print(aturan())
