"""Uji naskah teks saja (tanpa suara, gambar, render): python3 pipeline/uji_naskah.py topik1,topik2. Dipakai workflow uji-naskah."""
import json
import sys

import angka
import naskah
import topik

gagal = 0
for i, n in enumerate(sys.argv[1].split(",")):
    print(f"\n===== {n}", flush=True)
    try:
        b = topik.buat(n.strip(), 202612230 + i, visual="angka")
        angka.bulatkan_bahan(b)
        import mode
        if mode.boom():
            import belajar
            import meja
            h = meja.pilih(b, "tanya", belajar.playbook(), 202612230 + i)
            print("[MEJA]", json.dumps(h["meja"], ensure_ascii=False))
        else:
            h = naskah.tulis(b, "pertanyaan" if "pertanyaan" in naskah.GAYA_HOOK else next(iter(naskah.GAYA_HOOK)))
        print(f"[HASIL] {n} | {h['model']} | {json.dumps(h.get('paham'), ensure_ascii=False)}")
        for a in h["adegan"]:
            print("   ", " / ".join(a).replace("**", ""))
        print("    COVER", h.get("judul_cover"), "| CAPTION", (h.get("caption") or "")[:200].replace("\n", " | "), flush=True)
    except Exception as e:  # noqa: BLE001
        gagal += 1; print("[GAGAL]", n, type(e).__name__, str(e)[:600], flush=True)
sys.exit(1 if gagal else 0)
