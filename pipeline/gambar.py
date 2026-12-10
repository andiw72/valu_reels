"""Gambar adegan gaya voxel 3D untuk reel (latar + pose tokoh), gratis.

Urutan sumber: Gemini (model gambar yang tersedia untuk GEMINI_API_KEY, bisa memakai gambar acuan supaya tokoh konsisten),
lalu Pollinations (gratis tanpa kunci, seed tetap) bila Gemini gagal atau kuota habis.
Tokoh dibuat di atas latar hijau polos (#00FF00) supaya bisa dipotong (chroma key) dan dianimasikan terpisah dari latar.

python3 pipeline/gambar.py <rencana.json> <folder_keluar>
rencana.json: {"gaya": "...", "aset": [{"id": "bg_kamar", "rasio": "9:16", "prompt": "...", "acuan": ["id_lain"], "seed": 7}]}
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://generativelanguage.googleapis.com/v1beta"
UKURAN = {"9:16": (1080, 1920), "3:4": (1080, 1440), "1:1": (1080, 1080)}


def _get(url, headers=None, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=timeout) as f:
        return f.read()


def model_gambar():
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        return []
    try:
        d = json.loads(_get(f"{API}/models?pageSize=200", {"x-goog-api-key": key}))
    except Exception as e:  # noqa: BLE001
        print("daftar model gagal:", e); return []
    ms = [m["name"].split("/", 1)[1] for m in d.get("models", [])
          if "generateContent" in m.get("supportedGenerationMethods", []) and "image" in m["name"] and "tts" not in m["name"]]
    print("model gambar Gemini:", ms, flush=True)
    return sorted(ms, key=lambda n: ("preview" in n, n))  # stabil dulu


def gemini(model, prompt, rasio, acuan):
    parts = [{"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(p, "rb").read()).decode()}} for p in acuan]
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": rasio}}}
    req = urllib.request.Request(f"{API}/models/{model}:generateContent", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=120) as f:
        r = json.load(f)
    for p in r["candidates"][0]["content"]["parts"]:
        dat = p.get("inline_data") or p.get("inlineData")
        if dat:
            return base64.b64decode(dat["data"])
    raise RuntimeError("tidak ada gambar di jawaban")


def pollinations(prompt, rasio, seed):
    w, h = UKURAN.get(rasio, (1080, 1920))
    q = urllib.parse.quote(prompt[:1800])
    url = f"https://image.pollinations.ai/prompt/{q}?width={w}&height={h}&seed={seed}&nologo=true&model=flux&enhance=false"
    b = _get(url, {"User-Agent": "valu-reels"}, timeout=120)
    if len(b) < 20000:
        raise RuntimeError("gambar Pollinations terlalu kecil")
    return b


def main(rencana, out):
    os.makedirs(out, exist_ok=True)
    R = json.load(open(rencana)); gaya = R["gaya"]; log = {}
    ms = [] if os.environ.get("GAMBAR_TANPA_GEMINI") else model_gambar(); mati = set()
    jeda = float(os.environ.get("GAMBAR_JEDA", "4"))
    for a in R["aset"]:
        path = os.path.join(out, a["id"] + ".png")
        if os.path.exists(path):
            continue
        prompt = a["prompt"] + " " + gaya + " " + a.get("tambah", "")
        acuan = [os.path.join(out, x + ".png") for x in a.get("acuan", []) if os.path.exists(os.path.join(out, x + ".png"))]
        if acuan:
            prompt = "Keep the exact same character design, colors, proportions and art style as the reference image. " + prompt
        b = None; sumber = None
        for m in ms:
            if m in mati:
                continue
            for coba in range(2):
                try:
                    b = gemini(m, prompt, a.get("rasio", "9:16"), acuan); sumber = m; break
                except urllib.error.HTTPError as e:
                    msg = e.read()[:200].decode("utf-8", "replace")
                    print(a["id"], m, "HTTP", e.code, msg, flush=True)
                    if e.code in (400, 403, 404, 429):  # 429 di model gambar tier gratis = kuota nol
                        mati.add(m); break
                    time.sleep(20)
                except Exception as e:  # noqa: BLE001
                    print(a["id"], m, type(e).__name__, e); break
            if b:
                break
        if not b:
            for coba in range(2):
                try:
                    b = pollinations(prompt, a.get("rasio", "9:16"), a.get("seed", 7) + coba * 101); sumber = "pollinations"; break
                except Exception as e:  # noqa: BLE001
                    print(a["id"], "pollinations", type(e).__name__, e, flush=True); time.sleep(max(30, jeda))
        if not b:
            print(a["id"], "GAGAL"); continue
        open(path, "wb").write(b); log[a["id"]] = sumber
        print(a["id"], "ok", sumber, len(b), flush=True)
        if os.environ.get("SIMPAN_TIAP"):
            os.system(os.environ["SIMPAN_TIAP"])
        time.sleep(jeda)
    json.dump(log, open(os.path.join(out, "sumber.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
