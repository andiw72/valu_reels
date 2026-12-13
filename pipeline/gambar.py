"""Gambar sinematik untuk gaya "gimana kalau" (uji pemilik 12 Des 2026).

Sumber utama: Cloudflare Workers AI (kuota gratis harian; model FLUX.1 schnell berlisensi Apache 2.0, Leonardo Lucid Origin),
butuh secret CF_ACCOUNT_ID dan CF_AI_TOKEN (token dengan izin Workers AI). Model gambar Gemini dicoba bila tersedia, tapi kunci
tier gratis kita kuotanya 0 untuk gambar (uji 12 Des 2026: semua model gambar 429 FreeTier).

gambar.daftar()                    -> model yang mendukung keluaran gambar untuk kunci ini
gambar.buat(prompt, path, rasio)   -> simpan PNG/JPG; coba model satu per satu (generateContent IMAGE, lalu Imagen :predict)
Env: GEMINI_API_KEY, GAMBAR_MODELS (opsional, dipisah koma).
"""
import base64
import json
import os
import time
import urllib.error
import urllib.request

API = "https://generativelanguage.googleapis.com/v1beta"


def _req(url, body=None, timeout=180):
    key = os.environ["GEMINI_API_KEY"]
    req = urllib.request.Request(url + ("&" if "?" in url else "?") + "key=" + key,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"}, method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.load(f)


def daftar():
    out, tok = [], ""
    while True:
        d = _req(f"{API}/models?pageSize=200" + (f"&pageToken={tok}" if tok else ""))
        for m in d.get("models", []):
            n = m["name"].split("/", 1)[1]
            if "image" in n or "imagen" in n:
                out.append((n, m.get("supportedGenerationMethods", [])))
        tok = d.get("nextPageToken")
        if not tok:
            return out


def _calon():
    env = os.environ.get("GAMBAR_MODELS")
    if env:
        return [x.strip() for x in env.split(",") if x.strip()]
    ms = daftar()
    # utamakan model Gemini flash image (generateContent), lalu imagen (predict)
    gen = [n for n, s in ms if "generateContent" in s and "image" in n and "tts" not in n]
    pre = [n for n, s in ms if "predict" in s]
    gen.sort(key=lambda n: ("preview" in n, "pro" in n, n), reverse=False)
    return gen + pre


# 13 Des 2026: flux-1-schnell bawaan (~100 neuron/gambar). lucid-origin ~5.000+ neuron/gambar 1080x1920, jatah gratis Cloudflare
# 10.000 neuron/hari hanya cukup ~2 gambar; pakai hanya bila CF_GAMBAR_MODELS diset (mis. setelah Workers Paid).
CF_MODELS = [m.strip() for m in os.environ.get("CF_GAMBAR_MODELS", "@cf/black-forest-labs/flux-1-schnell").split(",") if m.strip()]


def _cf(prompt, path):
    acc, tok = os.environ["CF_ACCOUNT_ID"], os.environ["CF_AI_TOKEN"]; galat = []
    for m in CF_MODELS:
        body = {"prompt": prompt}
        if "flux-1-schnell" in m:
            body["steps"] = 8
        else:
            body.update(width=1080, height=1920 if "lucid" not in m else 1920)
        req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{m}", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as f:
                ct = f.headers.get("Content-Type", ""); raw = f.read()
            if ct.startswith("image/"):
                data = raw
            else:
                d = json.loads(raw); r = d.get("result") or {}
                data = base64.b64decode(r["image"] if isinstance(r, dict) else r)
            tmp = path + ".src"; open(tmp, "wb").write(data)
            import subprocess  # potong tengah ke 1080x1920 (gambar persegi atau ukuran lain)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                            "-q:v", "3", path], check=True)
            os.remove(tmp)
            return m
        except urllib.error.HTTPError as e:
            galat.append(f"{m}: HTTP {e.code} {e.read()[:200]!r}"); print(galat[-1], flush=True)
        except (KeyError, ValueError, TimeoutError, urllib.error.URLError) as e:
            galat.append(f"{m}: {type(e).__name__} {str(e)[:100]}"); print(galat[-1], flush=True)
    raise RuntimeError("gambar cloudflare gagal: " + " | ".join(galat))


def buat(prompt, path, rasio="9:16", models=None):
    if os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_AI_TOKEN"):
        return _cf(prompt, path)
    galat = []
    for m in models or _calon():
        for k in range(2):
            try:
                if "imagen" in m:
                    d = _req(f"{API}/models/{m}:predict", {"instances": [{"prompt": prompt}],
                                                          "parameters": {"sampleCount": 1, "aspectRatio": rasio}})
                    b64 = d["predictions"][0]["bytesBase64Encoded"]
                else:
                    d = _req(f"{API}/models/{m}:generateContent", {
                        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": rasio}}})
                    parts = d["candidates"][0]["content"]["parts"]
                    b64 = next(p["inlineData"]["data"] for p in parts if p.get("inlineData"))
                open(path, "wb").write(base64.b64decode(b64))
                return m
            except urllib.error.HTTPError as e:
                t = e.read().decode(errors="replace"); import re
                lim = re.findall(r'"quotaId": "([^"]+)"|"quotaValue": "([^"]+)"', t)
                galat.append(f"{m}: HTTP {e.code} {lim[:4]} {t[:120]!r}"); print(galat[-1], flush=True)
                if e.code == 429 and k == 0:
                    time.sleep(30); continue
                break
            except (KeyError, IndexError, StopIteration, TimeoutError, urllib.error.URLError) as e:
                galat.append(f"{m}: {type(e).__name__}"); break
    raise RuntimeError("gambar gagal: " + " | ".join(galat[-6:]))


if __name__ == "__main__":
    for n, s in daftar():
        print(n, s)
    p = ("Cinematic photograph, vertical 9:16, warm golden-hour light, film grain, shallow depth of field: an Indonesian traditional "
         "market stall at dusk, sacks of rice with small blank price tags, a middle-aged vendor in the background slightly out of focus. "
         "Realistic, no text, no logos, no watermark.")
    print("dipakai:", buat(p, "uji-gambar.jpg"))
