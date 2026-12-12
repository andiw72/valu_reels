"""EKSPERIMEN (cabang eksperimen-skill): sampel 10 detik sebelum/sesudah skill desain + humanizer. Tidak dipakai produksi.
Suara Chirp 3 HD Umbriel (gratis), gambar Cloudflare Workers AI, data DEWA dari valu.id."""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gambar, kartu, musik, produksi, suara, topik
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = os.path.join(ROOT, "remotion", "public"); os.makedirs(os.path.join(pub, "sinema", "uji"), exist_ok=True)
db = topik.emiten_db(); d = db["DEWA"]; kt = kartu.kartu("DEWA", d)
p, f, b = kt["p"], kt["f"], kt["b"]
img = os.path.join(pub, "sinema", "uji", "a0.jpg")
try:
    print("gambar:", gambar.buat("Cinematic photograph, vertical 9:16, Indonesian setting, warm golden film color grade, 35mm film grain, realistic, "
                                 "no text, no letters, no logos: an open-pit coal mine in Kalimantan at golden hour, huge haul trucks on terraced benches, "
                                 "dust in the warm light, wide establishing shot.", img))
except Exception as e:  # kuota Cloudflare habis: latar gradasi pengganti, sama untuk kedua versi
    print("gambar gagal, pakai gradasi:", str(e)[:120])
    import numpy as np
    from PIL import Image
    y = np.linspace(0, 1, 1920)[:, None, None]
    atas, bawah = np.array([14, 22, 38]), np.array([120, 72, 30])
    a = (atas * (1 - y) + bawah * y) * np.ones((1, 1080, 1)) + np.random.default_rng(1).normal(0, 6, (1920, 1080, 3))
    Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(img, quality=92)
shutil.copy(img, os.path.join(pub, "sinema", "uji", "a1.jpg"))
K = {"sebelum": [["**DEWA** lagi turun, wajarnya berapa?"],
                 [f"Harga DEWA sekarang {topik.rp(p)}, sedangkan wajar model sekitar **{topik.rp(f)}**.",
                  f"Kalau pakai rata-rata lima tahun, wajarnya **{topik.rp(b)}**."]],
     # humanizer: tanpa pembuka panggung (pertanyaan retoris), tanpa "sedangkan/kalau pakai", fakta dulu, satu kalimat satu ide
     "sesudah": [[f"Harga **DEWA** hari ini {topik.rp(p)}."],
                 [f"Model kami menghitung wajarnya cuma **{topik.rp(f)}**.",
                  f"Rata-rata pasar lima tahun malah **{topik.rp(b)}**, dua ukuran yang jauh berbeda."]]}
data = {"sebelum": [{"tpl": "hw_hook", "data": {"kode": "DEWA", "teks": topik.rp(p), "harga": p, "label": "harga saham sekarang", "sub": "isi kartunya apa?"}},
                    {"tpl": "banding", "data": {"judul": f"DEWA, data {kt['asof']}", "rows": [
                        {"label": "Harga sekarang", "nilai": p, "teks": topik.rp(p), "warna": "abu"},
                        {"label": "Wajar model valu.id", "nilai": f, "teks": topik.rp(f), "warna": "emas", "sorot": True},
                        {"label": "Wajar riwayat 5 tahun", "nilai": b, "teks": topik.rp(b), "warna": "biru"}]}}],
        "sesudah": [{"tpl": "x_buka", "data": {"kode": "DEWA", "harga": p, "konteks": "Batu bara dan jasa tambang · " + kt["fakta"].get("DEWA_harga_6_bulan", "")}},
                    {"tpl": "x_garis", "data": {"kode": "DEWA", "harga": p, "wajar": f, "band": b, "asof": kt["asof"]}}]}
os.makedirs(os.path.join(ROOT, "uji"), exist_ok=True)
for versi in ("sebelum", "sesudah"):
    suara.MESIN["aktif"] = "chirp"
    vo, timing, log = suara.susun(K[versi], "Orus")
    mus = f"/tmp/{versi}-musik.wav"; sf.write(mus, musik.buat(len(vo) / suara.SR + 2, 7), musik.SR)
    rid = f"uji-{versi}"; suara.mix(vo, timing, os.path.join(pub, f"{rid}.wav"), musik=mus)
    scenes = [{**x, "warna": "biru", **tm} for x, tm in zip(data[versi], timing)]
    spec = {"id": rid, "fps": 30, "audio": f"{rid}.wav", "disclaimer": "", "scenes": scenes,
            "sinema": {"dir": "sinema/uji", "adegan": [{"img": "a0.jpg", "gerak": "masuk"}, {"img": "a1.jpg", "gerak": "kanan"}], "ticker": None}}
    out = os.path.join(ROOT, "uji", f"{versi}.mp4"); produksi.render(spec, rid, out)
    print(versi, json.dumps([(x["wer"], x["dur"]) for x in log]), flush=True)
