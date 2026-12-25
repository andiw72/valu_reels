"""Efek suara per reel dan titik zoom penekanan (permintaan pemilik 16 Des 2026).

- Sumber utama: rekaman asli dari Openverse (openverse.org, pemilik 16 Des 2026 22:33; API publik tanpa key). Hanya lisensi
  CC0, Public Domain Mark, dan CC BY (bebas komersial, tanpa share-alike/NC/ND). CC BY wajib atribusi: dicatat di KREDIT
  lalu produksi.py menaruhnya di caption. Tiap reel memilih rekaman acak (seed) dari puluhan hasil, jadi bunyinya bervariasi.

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


# kata cari Openverse per peran (kategori sound_effect, pendek)
CARI = {"transisi": ["whoosh", "swoosh", "swish transition", "air whoosh"],
        "zoom": ["whoosh short", "swish fast", "swoosh quick"],
        "kata": ["pop", "click soft", "tap"]}
LISENSI = "cc0,pdm"  # tanpa CC BY: caption tidak memuat kredit (pemilik 25 Des 2026)
KREDIT = []  # atribusi CC BY untuk caption reel ini: "judul oleh pencipta (CC BY 4.0)"
PILIH = []   # pilihan reel ini [{peran, sumber, q}] -> meta/riwayat "sfx" -> aturan.belajar menilai views per pilihan
BELAJAR = os.path.join(os.path.dirname(__file__), "..", "data", "sfx_belajar.json")


def _bobot():
    """Bobot kata cari per peran hasil aturan.belajar (data/sfx_belajar.json); kosong = rata."""
    import json
    try:
        return json.load(open(BELAJAR)).get("bobot", {})
    except (OSError, ValueError):
        return {}


def _pilih_q(peran, r):
    """Kata cari Openverse: 80% berbobot views (hasil belajar), 20% acak supaya varian baru tetap diuji."""
    daftar = CARI[peran]; b = _bobot().get(peran, {})
    if not b or r.random() < 0.2:
        return daftar[int(r.integers(len(daftar)))]
    w = np.array([max(0.05, float(b.get(q, 1.0))) for q in daftar]); w = w / w.sum()
    return daftar[int(r.choice(len(daftar), p=w))]
OV = os.environ.get("OPENVERSE_API", "https://api.openverse.org/v1")


_TOKEN = {}


def _ov_token():
    """Token OAuth Openverse dari OPENVERSE_CLIENT_ID/OPENVERSE_CLIENT_SECRET (gratis: daftar di api.openverse.org/v1/#tag/auth,
    lalu verifikasi email). Akses anonim ditolak dari runner GitHub (HTTP 401, 16 Des 2026)."""
    import json
    import urllib.parse
    import urllib.request
    cid, sec = os.environ.get("OPENVERSE_CLIENT_ID", ""), os.environ.get("OPENVERSE_CLIENT_SECRET", "")
    if (not cid or not sec) and os.environ.get("ARSIP_TOKEN"):  # hasil workflow openverse-daftar (Supabase koleksi pribadi, id openverse)
        try:
            import tiktok
            d = tiktok._rpc("baca_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "openverse"}) or {}
            cid, sec = d.get("client_id", ""), d.get("client_secret", "")
        except Exception as e:  # noqa: BLE001
            print("[sfx] kredensial Openverse tidak terbaca:", type(e).__name__, flush=True)
    if not cid or not sec:
        return None
    if "t" not in _TOKEN:
        body = urllib.parse.urlencode({"client_id": cid, "client_secret": sec, "grant_type": "client_credentials"}).encode()
        req = urllib.request.Request(f"{OV}/auth_tokens/token/", data=body, headers={"User-Agent": "valu-reels/1.0"})
        _TOKEN["t"] = json.load(urllib.request.urlopen(req, timeout=20))["access_token"]
    return _TOKEN["t"]


def _openverse(peran, r, sr, folder):
    """Satu rekaman Openverse untuk peran ini, dinormalkan; None bila gagal."""
    import json
    import urllib.parse
    import urllib.request
    import soundfile as sf
    q = _pilih_q(peran, r)
    url = f"{OV}/audio/?" + urllib.parse.urlencode({"q": q, "license": LISENSI, "category": "sound_effect", "length": "short",
                                                    "page_size": 40, "mature": "false"})
    hd = {"User-Agent": "valu-reels/1.0 (github.com/andiw72/valu_reels)"}
    tok = _ov_token()
    if tok:
        hd["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url, headers=hd)
    hasil = json.load(urllib.request.urlopen(req, timeout=20)).get("results", [])
    maks = {"kata": 800, "zoom": 1600, "transisi": 2500}[peran]
    calon = [x for x in hasil if x.get("url") and (x.get("duration") or 99999) <= maks * 2 and
             str(x.get("license", "")).lower() in ("cc0", "pdm")]
    r.shuffle(calon)
    for x in calon[:6]:
        try:
            raw = os.path.join(folder, f"ov-{peran}-{x['id']}")
            req = urllib.request.Request(x["url"], headers={"User-Agent": "valu-reels/1.0"})
            open(raw, "wb").write(urllib.request.urlopen(req, timeout=20).read())
            wav = raw + ".wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ac", "1", "-ar", str(sr),
                            "-af", "silenceremove=start_periods=1:start_threshold=-45dB", wav], check=True, timeout=60)
            a = sf.read(wav, dtype="float32")[0]
            a = a[: int(maks / 1000 * sr)]
            if len(a) < int(0.04 * sr) or np.abs(a).max() < 1e-3:
                continue
            f = min(len(a), int(0.03 * sr)); a[-f:] *= np.linspace(1, 0, f)  # ekor tanpa klik
            lis = str(x.get("license", "")).lower()
            if lis == "by":
                KREDIT.append(f"{x.get('title') or 'tanpa judul'} oleh {x.get('creator') or 'anonim'} (CC BY {x.get('license_version') or '4.0'})")
            PILIH.append({"peran": peran, "sumber": "openverse", "q": q})
            print(f"[sfx] {peran}: openverse {x.get('source')} {lis} '{(x.get('title') or '')[:40]}' {len(a)/sr:.2f}s", flush=True)
            return (a / (np.abs(a).max() + 1e-9)).astype(np.float32)
        except Exception as e:  # noqa: BLE001
            print(f"[sfx] openverse {peran} lewat: {str(e)[:120]}", flush=True)
    return None


def _earshot():
    return shutil.which("earshot")


def bank(seed, sr, folder="/tmp/sfx"):
    """{peran: np.float32 mono} pada sample rate sr; {} bila earshot tidak tersedia."""
    import soundfile as sf
    os.makedirs(folder, exist_ok=True)
    r = np.random.default_rng(seed); hasil = {}; KREDIT.clear(); PILIH.clear()
    import json
    try:
        ov_data = json.load(open(BELAJAR)).get("openverse", True)  # keputusan data: earshot lebih ramai = matikan Openverse
    except (OSError, ValueError):
        ov_data = True
    if os.environ.get("SFX_OPENVERSE", "1") != "0" and ov_data:  # rekaman asli dulu
        for peran in PERAN:
            try:
                a = _openverse(peran, r, sr, folder)
            except Exception as e:  # noqa: BLE001  (API tidak terjangkau: semua peran ke earshot)
                print(f"[sfx] openverse gagal: {str(e)[:150]}", flush=True); break
            if a is not None:
                hasil[peran] = a
    exe = _earshot()
    if not exe or os.environ.get("SFX_EARSHOT", "1") == "0":
        return hasil
    for peran, daftar in PERAN.items():
        if peran in hasil:
            continue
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
            PILIH.append({"peran": peran, "sumber": "earshot", "q": want})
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
