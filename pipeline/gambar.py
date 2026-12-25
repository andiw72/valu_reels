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
import urllib.parse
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


# Urutan (13 Des 2026, keputusan pemilik): flux-2-klein-4b (~200 neuron/gambar 1080x1920), flux-1-schnell (~100 neuron), lalu foto
# Pexels (PEXELS_API_KEY; gratis, komersial boleh, kredit "Foto: Pexels" di caption). lucid-origin ~5.000+ neuron/gambar 1080x1920,
# jatah gratis Cloudflare 10.000 neuron/hari hanya ~2 gambar: pakai hanya lewat CF_GAMBAR_MODELS (mis. setelah Workers Paid).
CF_MODELS = [m.strip() for m in os.environ.get("CF_GAMBAR_MODELS",
             "@cf/black-forest-labs/flux-2-klein-4b,@cf/black-forest-labs/flux-1-schnell").split(",") if m.strip()]


def _multipart(fields):
    batas = "----valu" + os.urandom(8).hex(); out = b""
    for k, v in fields.items():
        out += f"--{batas}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    return out + f"--{batas}--\r\n".encode(), f"multipart/form-data; boundary={batas}"


def _potong(data, path):
    import subprocess  # potong tengah ke 1080x1920 (gambar persegi atau ukuran lain)
    tmp = path + ".src"; open(tmp, "wb").write(data)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                    "-q:v", "3", path], check=True)
    os.remove(tmp)


def _cf(prompt, path):
    acc, tok = os.environ["CF_ACCOUNT_ID"], os.environ["CF_AI_TOKEN"]; galat = []
    for m in CF_MODELS:
        if "flux-2" in m:  # FLUX.2 di Workers AI: input multipart/form-data
            data, ct = _multipart({"prompt": prompt, "width": 1080, "height": 1920})
        else:
            body = {"prompt": prompt}
            if "flux-1-schnell" in m:
                body["steps"] = 8
            else:
                body.update(width=1080, height=1920)
            data, ct = json.dumps(body).encode(), "application/json"
        req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{m}", data=data,
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": ct}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as f:
                rct = f.headers.get("Content-Type", ""); raw = f.read()
            if rct.startswith("image/"):
                img = raw
            else:
                d = json.loads(raw); r = d.get("result") or {}
                img = base64.b64decode(r["image"] if isinstance(r, dict) else r)
            _potong(img, path)
            return m
        except urllib.error.HTTPError as e:
            galat.append(f"{m}: HTTP {e.code} {e.read()[:200]!r}"); print(galat[-1], flush=True)
        except (KeyError, ValueError, TimeoutError, urllib.error.URLError) as e:
            galat.append(f"{m}: {type(e).__name__} {str(e)[:100]}"); print(galat[-1], flush=True)
    raise RuntimeError("gambar cloudflare gagal: " + " | ".join(galat))


_PEXELS_DIPAKAI = set()
_BUANG = set("a an the of in on at with and or to for from by into over under near its his her their very small large slightly "
             "is are while background foreground focus out".split())


def _kata_kunci(prompt):
    """Kata kunci cadangan dari deskripsi gambar (tanpa awalan gaya)."""
    import re
    inti = prompt.split("famous people. ")[-1] if "famous people. " in prompt else prompt.split(":")[-1]
    kata = [w for w in re.findall(r"[A-Za-z]+", inti.lower()) if w not in _BUANG and len(w) > 2]
    return " ".join(kata[:4])


def ada_teks(path):
    """OCR (tesseract, bila terpasang): True bila gambar memuat angka terbaca (angka karangan di gambar dilarang) atau kata jelas
    (merek, label). Ambang dari uji 13 Des 2026: OCR di foto ramai berderau, jadi hanya token berkeyakinan tinggi yang dihitung.
    Dipakai untuk Pollinations dan foto stok; tanpa tesseract dianggap bersih."""
    import re
    import shutil
    import subprocess
    if not shutil.which("tesseract"):
        return False
    r = subprocess.run(["tesseract", path, "-", "--psm", "11", "tsv"], capture_output=True, text=True, timeout=60)
    kena = []
    for baris in r.stdout.splitlines()[1:]:
        c = baris.split("\t")
        if len(c) < 12 or not c[11].strip():
            continue
        try:
            yakin = float(c[10])
        except ValueError:
            continue
        t = c[11].strip()
        if (re.search(r"\d{3,}", t) and yakin >= 50) or (re.search(r"\d{2,}", t) and yakin >= 80) \
                or (re.fullmatch(r"[A-Za-z]{5,}", t) and yakin >= 85):
            kena.append(t)
    if kena:
        print("gambar ditolak (teks/angka terbaca):", kena[:6], flush=True)
        return True
    return False


def _pixabay_key():
    return (os.environ.get("PIXABAY_API") or os.environ.get("PIXABAY_API_KEY") or "").strip()


def _pollinations_key():
    return (os.environ.get("POLLINATIONS_API") or os.environ.get("POLLINATIONS_API_KEY") or "").strip()


def _pollinations(prompt, path):
    """Pollinations (gen.pollinations.ai, kunci akun pemilik, tanpa watermark): cadangan setelah Canva."""
    key = _pollinations_key()
    if not key:
        raise RuntimeError("pollinations: tidak ada POLLINATIONS_API")
    import random
    for _ in range(3):
        q = urllib.parse.urlencode({"model": os.environ.get("POLLINATIONS_MODEL", "flux"), "width": 1080, "height": 1920,
                                    "nologo": "true", "private": "true", "seed": random.randint(1, 10**6),
                                    "negative_prompt": "text, letters, numbers, price tags, labels, logos, watermark"})
        url = f"https://gen.pollinations.ai/image/{urllib.parse.quote(prompt[:1500])}?{q}"
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + key, "User-Agent": "valu-reels"})
        try:
            with urllib.request.urlopen(req, timeout=180) as f:
                ct = f.headers.get("Content-Type", ""); data = f.read()
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"pollinations HTTP {e.code} {e.read()[:200]!r}") from None
        if not ct.startswith("image/"):
            raise RuntimeError(f"pollinations bukan gambar: {ct} {data[:200]!r}")
        _potong(data, path)
        if not ada_teks(path):
            return "pollinations:" + os.environ.get("POLLINATIONS_MODEL", "flux")
    raise RuntimeError("pollinations: 3 gambar berisi teks/angka")


def _pixabay(cari, path):
    """Foto stok Pixabay (cadangan terakhir). Unduh lalu simpan sendiri (Pixabay melarang hotlink permanen).
    Kata kunci + "indonesia" dulu; foto dengan teks/angka terbaca (merek, label harga) ditolak."""
    key = _pixabay_key()
    if not key or not cari:
        raise RuntimeError("pixabay: tidak ada PIXABAY_API atau kata kunci")
    import hashlib
    for q_cari in (cari + " indonesia", cari):
        q = urllib.parse.urlencode({"key": key, "q": q_cari[:100], "image_type": "photo", "orientation": "vertical", "safesearch": "true",
                                    "per_page": 20, "min_height": 1200})
        with urllib.request.urlopen(urllib.request.Request(f"https://pixabay.com/api/?{q}", headers={"User-Agent": "valu-reels"}), timeout=60) as f:
            foto = [x for x in json.load(f).get("hits", []) if ("pixabay", x["id"]) not in _PEXELS_DIPAKAI]
        mulai = int(hashlib.md5(path.encode()).hexdigest(), 16) % max(1, min(5, len(foto)))
        for x in (foto[mulai:] + foto[:mulai])[:4]:
            _PEXELS_DIPAKAI.add(("pixabay", x["id"]))
            with urllib.request.urlopen(urllib.request.Request(x["largeImageURL"], headers={"User-Agent": "valu-reels"}), timeout=120) as f:
                _potong(f.read(), path)
            if not ada_teks(path):
                return f"pixabay:{x['id']}:{x.get('user', '')}"
    raise RuntimeError(f"pixabay: tidak ada foto bersih untuk {cari!r}")


def _openverse(cari, path):
    """Foto Openverse (pemilik 20 Des 2026): hanya CC0 dan Public Domain Mark (tanpa kewajiban atribusi), potret,
    besar. Hasil 'openverse:<id>:<pencipta (CC BY x)>' untuk kredit caption. Token dari sfx._ov_token (kredensial pribadi)."""
    if not cari:
        raise RuntimeError("openverse: tidak ada kata kunci")
    import hashlib
    import sfx
    hd = {"User-Agent": "valu-reels/1.0 (github.com/andiw72/valu_reels)"}
    tok = sfx._ov_token()
    if tok:
        hd["Authorization"] = f"Bearer {tok}"
    q = urllib.parse.urlencode({"q": cari[:100], "license": "cc0,pdm", "aspect_ratio": "tall", "size": "large",
                                "mature": "false", "page_size": 20})
    with urllib.request.urlopen(urllib.request.Request(f"{sfx.OV}/images/?{q}", headers=hd), timeout=60) as f:
        foto = [x for x in json.load(f).get("results", []) if x.get("url") and ("openverse", x["id"]) not in _PEXELS_DIPAKAI
                and str(x.get("license", "")).lower() in ("cc0", "pdm")]
    mulai = int(hashlib.md5(path.encode()).hexdigest(), 16) % max(1, min(5, len(foto)))
    for x in (foto[mulai:] + foto[:mulai])[:4]:
        _PEXELS_DIPAKAI.add(("openverse", x["id"]))
        try:
            with urllib.request.urlopen(urllib.request.Request(x["url"], headers=hd), timeout=120) as f:
                _potong(f.read(), path)
        except Exception as e:  # noqa: BLE001  (sumber asli Flickr/Wikimedia kadang menolak)
            print("openverse foto lewat:", str(e)[:100], flush=True); continue
        if not ada_teks(path):
            lis = str(x.get("license", "")).lower()
            nama = (x.get("creator") or "anonim") + (f" (CC BY {x.get('license_version') or '4.0'})" if lis == "by" else "")
            return f"openverse:{x['id']}:{nama.replace(':', ' ')}"
    raise RuntimeError(f"openverse: tidak ada foto bersih untuk {cari!r}")


def _stok(cari, path):
    # Pexels dilepas 25 Des 2026: API-nya meminta sumber ditampilkan, sedangkan caption tanpa kredit (pemilik)
    galat = []
    for fn, ada in ((_pixabay, bool(_pixabay_key())),
                    (_openverse, os.environ.get("FOTO_OPENVERSE", "1") != "0")):
        if ada:
            try:
                return fn(cari, path)
            except (RuntimeError, urllib.error.URLError, KeyError, ValueError) as e:
                galat.append(str(e)[:160]); print(galat[-1], flush=True)
    raise RuntimeError("foto stok gagal: " + " | ".join(galat) if galat else "foto stok: tidak ada kunci Pexels/Pixabay/Openverse")


def _pexels(cari, path):
    """Foto stok Pexels (cadangan terakhir). Hasil: 'pexels:<id>:<fotografer>' untuk kredit caption."""
    key = os.environ.get("PEXELS_API_KEY")
    if not key or not cari:
        raise RuntimeError("pexels: tidak ada PEXELS_API_KEY atau kata kunci")
    import hashlib
    q = urllib.parse.quote(cari)
    req = urllib.request.Request(f"https://api.pexels.com/v1/search?query={q}&orientation=portrait&size=large&per_page=15",
                                 headers={"Authorization": key, "User-Agent": "valu-reels"})
    with urllib.request.urlopen(req, timeout=60) as f:
        foto = [x for x in json.load(f).get("photos", []) if x["id"] not in _PEXELS_DIPAKAI]
    if not foto:
        raise RuntimeError(f"pexels: tidak ada foto untuk {cari!r}")
    x = foto[int(hashlib.md5(path.encode()).hexdigest(), 16) % min(5, len(foto))]
    _PEXELS_DIPAKAI.add(x["id"])
    src = x["src"].get("large2x") or x["src"]["original"]
    with urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "valu-reels"}), timeout=120) as f:
        _potong(f.read(), path)
    return f"pexels:{x['id']}:{x.get('photographer', '')}"


def buat(prompt, path, rasio="9:16", models=None, cari=""):
    if os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_AI_TOKEN"):
        try:
            return _cf(prompt, path)
        except RuntimeError as e:
            galat_cf = e
            print("cloudflare gagal:", str(e)[:160], flush=True)
        import canva  # cadangan kedua: Canva Craft (kredit AI akun Canva pemilik)
        if canva.aktif():
            try:
                return canva.gambar(prompt, path, _potong)
            except (RuntimeError, urllib.error.URLError, KeyError, ValueError, TimeoutError) as e:
                print("canva gagal:", str(e)[:200], flush=True)
        if _pollinations_key():  # cadangan ketiga: Pollinations
            try:
                return _pollinations(prompt, path)
            except (RuntimeError, urllib.error.URLError, TimeoutError) as e:
                print("pollinations gagal:", str(e)[:200], flush=True)
        if not (os.environ.get("PEXELS_API_KEY") or _pixabay_key()):
            raise galat_cf
        print("pakai foto stok", flush=True)
        return _stok(cari or _kata_kunci(prompt), path)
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
    try:
        print("dipakai:", buat(p, "uji-gambar.jpg", cari="traditional market vendor rice"))
    except RuntimeError as e:
        print("gagal:", str(e)[:300])
    for nama, fn in (("pollinations", lambda: _pollinations(p, "uji-pollinations.jpg")),
                     ("pixabay", lambda: _pixabay("traditional market vendor rice", "uji-pixabay.jpg"))):
        try:
            print(nama + ":", fn())
        except Exception as e:  # noqa: BLE001
            print(nama, "gagal:", str(e)[:300])
