"""Efek suara per reel dan titik zoom penekanan (permintaan pemilik 16 Des 2026).

- Bunyi dibuat dengan earshot (github.com/Leonxlnx/earshot, MIT): CPU saja, tanpa model, tanpa API key, tanpa file audio
  berlisensi di repo (desain dihitung saat diminta). Tiap reel memakai seed dan kata permintaan yang berbeda, jadi bunyinya bervariasi.
  earshot tidak terpasang atau gagal: kembali ke bunyi sintetis lama di suara.py.
- Penempatan mengikuti aturan earshot untuk video bergerak: sedikit dan bermakna. Transisi adegan = whoosh pelan; zoom penekanan
  = whoosh/riser pendek tepat saat kamera masuk; muncul subtitle = ketukan sangat halus (sudah ada sebelumnya).
- `titik_tekan` dipakai produksi.py untuk spec Remotion (`spec.tekan`) DAN untuk audio, supaya bunyi zoom tepat di frame zoom.
"""
import os
import re
import shutil
import subprocess

import numpy as np

# Kata permintaan per peran; satu dipilih per reel (variasi). Semuanya halus: musik dan suara narator tetap utama.
PERAN = {
    "transisi": ["a soft whoosh for a scene transition in a calm finance video", "a gentle air swish between two scenes",
                 "a smooth soft sweep transition", "a light cloth whoosh, short"],
    "zoom": ["a short soft whoosh as the camera zooms in", "a quick soft riser into an emphasis, short",
             "a subtle swoosh for a punch-in zoom", "a soft fast whoosh, short and close"],
    "kata": ["a very soft pop when a word appears", "a tiny soft tap for on-screen text", "a soft subtle click for a caption"],
}


def _earshot():
    return shutil.which("earshot")


def bank(seed, sr, folder="/tmp/sfx"):
    """{peran: np.float32 mono} pada sample rate sr; {} bila earshot tidak tersedia."""
    exe = _earshot()
    if not exe or os.environ.get("SFX_EARSHOT", "1") == "0":
        return {}
    import soundfile as sf
    os.makedirs(folder, exist_ok=True)
    r = np.random.default_rng(seed); hasil = {}
    for peran, daftar in PERAN.items():
        want = daftar[int(r.integers(len(daftar)))]
        out = os.path.join(folder, f"{peran}-{seed}.wav")
        try:
            p = subprocess.run([exe, "make", want, "-o", out, "--seed", str(int(r.integers(1, 10 ** 6))), "--mono"],
                               capture_output=True, text=True, timeout=120)
            print(f"[sfx] {peran}: {p.stdout.strip().splitlines()[0] if p.stdout.strip() else p.stderr.strip()[:160]}", flush=True)
            x, s0 = sf.read(out, dtype="float32")
            if x.ndim > 1:
                x = x.mean(axis=1)
            if s0 != sr:
                import librosa
                x = librosa.resample(x, orig_sr=s0, target_sr=sr).astype(np.float32)
            hasil[peran] = (x / (np.abs(x).max() + 1e-9)).astype(np.float32)
        except Exception as e:  # satu peran gagal: peran itu memakai bunyi lama
            print(f"[sfx] {peran} gagal: {str(e)[:160]}", flush=True)
    return hasil


def puncak(x, sr):
    """Detik puncak energi bunyi (untuk menaruh puncak tepat di momen)."""
    if x is None or not len(x):
        return 0.0
    w = max(1, int(0.01 * sr)); e = np.convolve(np.abs(x), np.ones(w) / w, "same")
    return float(np.argmax(e)) / sr


def _kata(show):
    """Kata tampilan dengan tanda tebal, sejalan dengan kataDari di remotion/src/kit.tsx (versi ringkas)."""
    out = []
    for i, part in enumerate(show.split("**")):
        for w in part.split():
            if re.fullmatch(r"[.,!?:;)]+", w) and out:
                out[-1][0] += w
            elif re.fullmatch(r"(?i)(juta|ribu|miliar|triliun|tahun|bulan|hari|persen|jt|rb)[.,!?]*", w) and out and re.search(r"\d", out[-1][0]):
                out[-1][0] += " " + w
            else:
                out.append([w, i % 2 == 1])
    return out


def titik_tekan(timing):
    """Titik zoom penekanan (detik global): per adegan maksimal satu, kata kunci berangka diutamakan, lalu yang paling akhir.
    Jarak minimal 3,5 dtk, tidak di 0,6 dtk pertama, tidak di 0,5 dtk terakhir adegan. Cap 'zoom': True memaksa, False mematikan."""
    hasil = []; st = 0.0
    for sc in timing:
        calon = []
        for c in sc["caps"]:
            if c.get("zoom") is False:
                continue
            ks = _kata(c["show"]); pj = [len(w) + 1 for w, _ in ks]; tot = sum(pj) or 1; acc = 0
            for (w, k), L in zip(ks, pj):
                at = c["at"] + c["sp"] * acc / tot; acc += L
                if k or c.get("zoom") is True:
                    skor = (10 if c.get("zoom") is True else 0) + (3 if re.search(r"\d", w) else 0) + at / 100
                    calon.append((skor, st + at, st + c["at"] + c["dur"]))
        calon.sort(key=lambda x: -x[0])
        if calon:
            _, at, end = calon[0]
            if at > 0.6 and at < st + sc["dur"] - 0.5 and (not hasil or at - hasil[-1]["at"] >= 3.5):
                hasil.append({"at": round(at, 3), "tahan": round(min(1.6, max(0.9, min(end, at + 1.2) - at + 0.35)), 3)})
        st += sc["dur"]
    return hasil
