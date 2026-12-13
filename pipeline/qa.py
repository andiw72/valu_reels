"""QA video akhir. Gagal QA = video tidak diterbitkan.
Cek: spek (1080x1920, h264, aac), durasi, flicker satu frame, lompatan luminans tajam, klik audio, loudness terintegrasi."""
import json
import re
import subprocess
import sys

import numpy as np


def periksa(f, fps=30):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height",
                                      "-of", "json", f], capture_output=True, text=True).stdout)
    v = [s for s in info["streams"] if s.get("width")]; a = [s for s in info["streams"] if not s.get("width")]
    dur = float(info["format"]["duration"])
    w, h = 108, 192
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    flk = [i for i in range(1, len(fr) - 1) if np.abs(fr[i] - fr[i - 1]).mean() > 3 and np.abs(fr[i] - fr[i + 1]).mean() > 3
           and np.abs(fr[i - 1] - fr[i + 1]).mean() < 1.5]
    lum = fr.mean(axis=(1, 2)); loncat = int((np.abs(np.diff(lum)) > 4).sum())
    au = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(au, np.float32)
    hp = np.abs(np.diff(y, 2)); loc = np.convolve(hp, np.ones(240) / 240, "same")
    klik = int(((hp / (loc + 1e-6) > 12) & (hp > 0.15)).sum())
    ld = subprocess.run(["ffmpeg", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", ld); lufs = float(m[-1]) if m else None
    hasil = {"durasi": round(dur, 2), "w": v[0]["width"] if v else None, "h": v[0]["height"] if v else None,
             "vcodec": v[0]["codec_name"] if v else None, "acodec": a[0]["codec_name"] if a else None,
             "flicker": len(flk), "loncat": loncat, "klik": klik, "lufs": lufs}
    salah = []
    if (hasil["w"], hasil["h"], hasil["vcodec"], hasil["acodec"]) != (1080, 1920, "h264", "aac"):
        salah.append("spek video/audio")
    if not 20 <= dur <= 120:  # 13 Des 2026: bedah saham (kartu + berita + outro) bisa > 90 dtk; Reels IG maks 3 menit
        salah.append(f"durasi {dur:.1f} dtk di luar 20-120")
    if flk:
        salah.append(f"flicker {len(flk)} frame")
    if klik:
        salah.append(f"klik audio {klik}")
    if lufs is None or not -15.5 <= lufs <= -12.5:
        salah.append(f"loudness {lufs}")
    hasil["salah"] = salah
    return hasil


if __name__ == "__main__":
    r = periksa(sys.argv[1]); print(json.dumps(r))
    sys.exit(1 if r["salah"] else 0)
