"""Gambar sinematik dari model gambar Gemini (uji gaya "gimana jadinya", pemilik 12 Des 2026).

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


def buat(prompt, path, rasio="9:16", models=None):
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
