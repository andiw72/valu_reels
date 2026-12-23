"""Render ulang reel yang sudah punya suara (tanpa TTS). python3 pipeline/render_ulang.py <id> [panggung]
Berkas masuk: src/meta.json dan src/video.mp4 (dari rilis). Keluar: video.mp4, dan bila `panggung`: meta.json, cover.jpg, serta kunci `panggung`
di data/riwayat.jsonl supaya reel berikutnya tidak memakai tema dan bentuk yang sama."""
import base64
import json
import os
import subprocess
import sys

import produksi
import qa

ROOT = produksi.ROOT
rid, baru = sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "panggung"
meta = json.load(open("src/meta.json")); spec = meta["spec"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "src/video.mp4", "-vn", "-ac", "2", "-ar", "48000", os.path.join("remotion", "public", spec["audio"])], check=True)
for sc in spec["scenes"]:  # label teks pada benda dihapus (pemilik 16 Des 2026)
    if sc.get("tpl") == "sinema" and isinstance(sc.get("data"), dict):
        sc["data"]["label"] = []
fu = os.path.join(ROOT, "data", "ubah_spec", f"{rid}.json")  # koreksi isi layar: {"nomor adegan": data baru}
if os.path.exists(fu):
    ubah = json.load(open(fu)); arah = ubah.pop("panggung", None)  # panggung: rencana tulisan tangan (tanpa svg)
    for i, d in ubah.items():
        spec["scenes"][int(i)]["data"] = d
else:
    arah = None
if baru:
    import zlib

    import belajar
    import panggung
    riw = [r for r in belajar.riwayat() if r.get("id") != rid]
    bahan = {"judul": meta.get("judul_cover") or meta["topik"], "adegan": spec["scenes"]}
    pg = panggung.lengkapi(arah) if arah else panggung.rencana(bahan, meta["naskah"], zlib.crc32(rid.encode()) % 100000, riw)
    for k in ("clay", "sinema", "klip", "papan", "latar", "gaya2d"):
        spec.pop(k, None)
    spec["panggung"] = pg; meta["panggung"] = panggung.ringkas(pg); meta.setdefault("pembawaan", {})["visual"] = "panggung"
produksi.render(spec, "ulang", os.path.abspath("video.mp4"))
h = qa.periksa("video.mp4"); print("[qa]", json.dumps(h), flush=True)
if h.get("salah"):
    raise SystemExit("QA gagal: " + "; ".join(h["salah"]))
if baru:
    d0 = spec["scenes"][0]["dur"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.6, min(d0 * 0.6, d0 - 0.3)):.2f}", "-i", "video.mp4", "-frames:v", "1", "-vf", "crop=1080:1060:0:0,scale=720:-2", "-q:v", "4", "/tmp/fr.jpg"], check=True)
    json.dump({"judul": meta.get("judul_cover") or meta["topik"], "seri": "harga wajar" if meta["topik"] == "harga_wajar" else "hitung-hitungan", "warna": spec["scenes"][0].get("warna", "hijau"),
               "gambar": "data:image/jpeg;base64," + base64.b64encode(open("/tmp/fr.jpg", "rb").read()).decode(), "no": meta.get("kode") or "edukasi"}, open("/tmp/cover.json", "w"), ensure_ascii=False)
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "Cover", "/tmp/cover.png", "--props=/tmp/cover.json", "--log=error"], cwd=os.path.join(ROOT, "remotion"), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/cover.png", "-q:v", "2", "cover.jpg"], check=True)
    json.dump(meta, open("meta.json", "w"), ensure_ascii=False)
    f = os.path.join(ROOT, "data", "riwayat.jsonl"); L = open(f).read().splitlines()
    for i, l in enumerate(L):
        r = json.loads(l) if l.strip() else {}
        if r.get("id") == rid:
            r["panggung"] = meta["panggung"]; r.setdefault("pembawaan", {})["visual"] = "panggung"; L[i] = json.dumps(r, ensure_ascii=False)
    open(f, "w").write("\n".join(L) + "\n")
