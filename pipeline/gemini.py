#!/usr/bin/env python3
"""gemini: panggil Gemini API (tier gratis) dengan urutan model cadangan. Salinan dari repo valu.id (scripts/gemini.py).
python3 gemini.py PROMPT_FILE [OUT_FILE] [--json]

Env:
  GEMINI_API_KEY  wajib (GitHub secret; jangan ditulis di repo)
  GEMINI_MODELS   opsional, dipisah koma; bawaan sama dengan combo VansRouter:
                  gemini-4-hydrogen, gemini-3.8-flash, gemini-3.5-flash-lite, gemini-3.1-flash-lite
Model berikutnya dicoba bila model sekarang kena batas kuota (429), sibuk (500/503),
tidak dikenal (404), atau jaringan gagal. Galat lain (400, 401, 403) langsung berhenti.
"""
import json, os, sys, time, urllib.error, urllib.request

BAWAAN = "gemini-4-hydrogen,gemini-3.8-flash,gemini-3.5-flash-lite,gemini-3.1-flash-lite"
MODELS = [m.strip() for m in os.environ.get("GEMINI_MODELS", BAWAAN).split(",") if m.strip()]
URL = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
STAT = []  # skill cost-aware-llm-pipeline (20 Des 2026): [model, detik, hasil] per panggilan, dicatat di meta.gemini
LANJUT = {402, 403, 404, 429, 500, 502, 503, 504}  # 402: kredit prabayar habis untuk model ini; 403: model tidak diizinkan; coba model lain


MACET = {}


def _panggil(model, body, key, tunggu=240):
    req = urllib.request.Request(URL.format(m=model), data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=tunggu) as f:
        r = json.load(f)
    parts = r["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def tanya(prompt, as_json=False, models=None, temperature=0.2, gambar=None, media=None):
    """Kembalikan (model_yang_menjawab, teks). RuntimeError bila semua model gagal.
    `gambar`: daftar bytes JPEG yang ikut dikirim (audit tampilan, 20 Des 2026). `media`: daftar (mime, bytes), mis. video untuk kurasi."""
    import base64
    key = os.environ["GEMINI_API_KEY"]
    parts = [{"text": prompt}] + [{"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(g).decode()}} for g in (gambar or [])] \
        + [{"inline_data": {"mime_type": t, "data": base64.b64encode(b).decode()}} for t, b in (media or [])]
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": temperature}}
    if as_json:
        body["generationConfig"]["responseMimeType"] = "application/json"
    galat = []; daftar = models or MODELS
    segar = [m for m in daftar if MACET.get(m, 0) < time.monotonic()]   # model yang baru saja macet dilewati 10 menit, kecuali semuanya macet
    for m in segar or daftar:
        for coba in range(2):
            t0 = time.monotonic()
            try:
                teks = _panggil(m, body, key, 240 if media or gambar else 110)  # teks saja biasanya < 60 dtk; model yang macet jangan menahan antrean
                STAT.append([m, round(time.monotonic() - t0, 1), "ok" if teks.strip() else "kosong"])
                if STAT[-1][1] > 60:
                    print("[gemini] lambat", STAT[-1], flush=True)
                if teks.strip():
                    return m, teks
                galat.append(f"{m}: jawaban kosong")
                break
            except urllib.error.HTTPError as e:
                STAT.append([m, round(time.monotonic() - t0, 1), f"HTTP {e.code}"])
                galat.append(f"{m}: HTTP {e.code} {e.read()[:300].decode('utf-8', 'replace')}")
                if e.code not in LANJUT:
                    raise RuntimeError("Gemini menolak permintaan: " + "; ".join(galat)) from None
                if e.code >= 500 and coba == 0:
                    time.sleep(8)
                    continue
                break
            except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError) as e:
                STAT.append([m, round(time.monotonic() - t0, 1), type(e).__name__])
                galat.append(f"{m}: {type(e).__name__}"); print("[gemini]", STAT[-1], flush=True)
                if time.monotonic() - t0 > 100:
                    MACET[m] = time.monotonic() + 600
                break
    raise RuntimeError("semua model gagal: " + "; ".join(galat))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    model, teks = tanya(open(a[0]).read(), as_json="--json" in a)
    out = [x for x in a[1:] if not x.startswith("--")]
    if out:
        open(out[0], "w").write(teks)
    else:
        print(teks)
    print("model:", model, file=sys.stderr)
