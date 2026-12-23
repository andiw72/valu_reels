"""Lapisan klip video di atas dunia yang sudah ada (pemilik 23 Des 2026 20:23: tambah Muse Video dan Seedance, layering, gaya real, cuplikan).

Tiga mesin, satu antarmuka `klip()`:
- muse      Meta Model API, muse-video-2.0 (secret MUSE_API). 4-30 dtk, 720p, US$0,08/dtk. Dok: https://dev.meta.ai/docs/muse-video
- seedance  BytePlus ModelArk (secret SEEDANCE_API). Bayar per token video, taksiran di HARGA_SD. Dok:
            https://docs.byteplus.com/en/docs/modelark/create-video-generation-task-api
- cuplikan  video stok Pexels, cadangan Pixabay (PEXELS_API_KEY, PIXABAY_API; gratis, kredit di caption)

Dipakai di dua tempat:
- lapis: 1 adegan reel 3D diganti klip penuh (variasi `lapis`: hook atau puncak); dunia 3D tetap di adegan lain.
- visual `rekaman`: semua adegan cerita memakai cuplikan nyata, satu di antaranya klip AI bila anggaran ada.

Aturan keras:
- Angka TIDAK PERNAH dibuat di dalam klip: prompt melarang tulisan, angka, logo. Semua angka tetap digambar Remotion dari FAKTA.
- Klip AI tidak dipakai untuk berita, tokoh publik, atau aksi korporasi (peristiwa/orang nyata tidak boleh digambarkan seolah rekaman).
- Reel yang memuat klip AI diberi keterangan di caption (aturan pelabelan konten AI Meta dan TikTok; TikTok sudah is_aigc).
- Anggaran: BATAS_30HARI dan BATAS_REEL dalam US$ (variabel repo VIDEO_AI_BATAS_USD). Lewat batas = pakai cuplikan/dunia 3D, reel tetap jadi.
- Tidak ada kegagalan di sini yang boleh menggagalkan reel.

python3 pipeline/video_ai.py cek            : kunci ada/tidak (nilai tidak dicetak), tanpa biaya
python3 pipeline/video_ai.py uji MESIN      : satu klip 4-5 dtk ke uji-video/
"""
import datetime as dt
import json
import math
import os
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import gemini

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CATATAN = os.path.join(ROOT, "data", "video_ai.jsonl")
BATAS_30HARI = float(os.environ.get("VIDEO_AI_BATAS_USD") or 10)  # US$ per 30 hari berjalan, semua mesin berbayar
BATAS_REEL = 0.75  # US$ per reel
MUSE_USD = 0.08
# (model, US$ per juta token pada 720p, tanpa input video) https://ai.byteplus.com/ark/region:ap-southeast-1/docs/model-pricing (dicek 23 Des 2026)
MODEL_SD = [("dreamina-seedance-2-0-fast-260128", 5.6), ("dreamina-seedance-2-5-flash-261115", 7.0), ("dreamina-seedance-2-6-flash-261215", 7.4)]
SD = "https://ark.ap-southeast.bytepluses.com/api/v3/contents/generations/tasks"
MUSE = "https://api.meta.ai/v1/videos"
TANPA_AI = {"tokoh_publik", "aksi_korporasi", "makro_dampak", "tren_harian", "bedah_tunggal", "bedah_kilat"}
TANPA_KLIP = {"tokoh_publik"}  # orang nyata: cuplikan orang lain bisa disangka orangnya
LARANG = (" No text, no letters, no numbers, no logos, no brand names, no watermark, no currency portraits, no real or famous people, "
          "no dialogue. Vertical 9:16; keep the main subject in the upper half of the frame.")


class Gagal(RuntimeError):
    pass


def _http(url, body=None, key=None, timeout=90, mentah=False):
    h = {"Content-Type": "application/json", "User-Agent": "valu-reels"}
    if key:
        h["Authorization"] = key
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=h,
                                 method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as f:
            d = f.read()
    except urllib.error.HTTPError as e:
        raise Gagal(f"HTTP {e.code} {e.read()[:300].decode('utf-8', 'replace')}") from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise Gagal(f"jaringan: {type(e).__name__}") from None
    return d if mentah else json.loads(d)


# ------------------------------------------------------------------ anggaran
def terpakai(hari=30):
    batas = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=hari)).isoformat(); n = 0.0
    try:
        for x in open(CATATAN):
            if x.strip():
                r = json.loads(x)
                if r.get("waktu", "") >= batas:
                    n += r.get("usd", 0)
    except OSError:
        pass
    return round(n, 3)


def _catat(mesin, model, detik, usd, status, reel):
    with open(CATATAN, "a") as f:
        f.write(json.dumps({"waktu": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "reel": reel, "mesin": mesin, "model": model,
                            "detik": detik, "usd": round(usd, 3), "status": status}, ensure_ascii=False) + "\n")


def taksir(mesin, detik):
    if mesin == "muse":
        return MUSE_USD * detik
    if mesin == "seedance":
        return max(x[1] for x in MODEL_SD) * 720 * 1280 * 24 * detik / 1024 / 1e6
    return 0.0


def pola_kunci(k):
    """Golongan bentuk kunci Seedance (bukan isinya): membantu tahu kunci itu dari penyedia mana tanpa mencetak rahasia."""
    k = k.strip()
    if k != k.strip("\"' ") or k.lower().startswith("bearer"):
        return "ada tanda kutip atau kata Bearer yang ikut tersalin"
    if re.fullmatch(r"[0-9a-f-]{36}:[0-9a-f]+", k, re.I):
        return "pola fal.ai"
    if re.fullmatch(r"[0-9a-f-]{36}", k, re.I) or k.startswith("ark-"):
        return "pola BytePlus ModelArk"
    if k.startswith(("AKLT", "AKAP")):
        return "pola Access Key Volcengine/BytePlus (bukan API key ModelArk)"
    if k.startswith("r8_"):
        return "pola Replicate"
    if k.startswith("sk-"):
        return "pola sk- (perantara pihak ketiga)"
    return "pola tidak dikenal"


def tersedia():
    out = []
    if (os.environ.get("MUSE_API") or "").strip():
        out.append("muse")
    if (os.environ.get("SEEDANCE_API") or "").strip():
        out.append("seedance")
    return out


# ------------------------------------------------------------------ mesin
def _tunggu(baca, selesai, gagal, menit=12):
    akhir = time.monotonic() + menit * 60
    while time.monotonic() < akhir:
        time.sleep(12)
        try:
            v = baca()
        except Gagal as e:
            if "HTTP 4" in str(e) and "429" not in str(e):
                raise
            continue
        if v.get("status") in selesai:
            return v
        if v.get("status") in gagal:
            raise Gagal(json.dumps(v.get("error") or v.get("status"))[:300])
    raise Gagal("terlalu lama")


def _muse(prompt, detik, mentah, reel):
    k = "Bearer " + os.environ["MUSE_API"].strip()
    v = _http(MUSE, {"model": "muse-video-2.0", "prompt": prompt, "duration": detik, "ratio": "9:16", "resolution": "720p"}, k)
    usd = MUSE_USD * detik
    try:
        _tunggu(lambda: _http(f"{MUSE}/{v['id']}", key=k), {"completed"}, {"failed"})
    except Gagal:
        _catat("muse", "muse-video-2.0", detik, usd, "gagal", reel); raise  # dihitung penuh: lebih aman daripada kurang hitung
    _catat("muse", "muse-video-2.0", detik, usd, "ok", reel)
    open(mentah, "wb").write(_http(f"{MUSE}/{v['id']}/content", key=k, timeout=300, mentah=True))
    return "muse:muse-video-2.0"


def _seedance(prompt, detik, mentah, reel):
    k = "Bearer " + os.environ["SEEDANCE_API"].strip(); galat = []
    for model, harga in MODEL_SD:
        try:
            v = _http(SD, {"model": model, "content": [{"type": "text", "text": prompt}], "resolution": "720p", "ratio": "9:16",
                           "duration": detik, "generate_audio": False, "watermark": False}, k)
        except Gagal as e:  # model belum diaktifkan di akun: coba model berikutnya
            galat.append(f"{model}: {str(e)[:160]}")
            if "HTTP 401" in str(e):
                break
            continue
        usd = harga * 720 * 1280 * 24 * detik / 1024 / 1e6
        try:
            r = _tunggu(lambda: _http(f"{SD}/{v['id']}", key=k), {"succeeded"}, {"failed", "cancelled", "expired"})
        except Gagal:
            _catat("seedance", model, detik, usd, "gagal", reel); raise
        tok = (r.get("usage") or {}).get("total_tokens") or (r.get("usage") or {}).get("completion_tokens")
        _catat("seedance", model, detik, harga * tok / 1e6 if tok else usd, "ok", reel)
        open(mentah, "wb").write(_http(r["content"]["video_url"], timeout=300, mentah=True))
        return "seedance:" + model
    raise Gagal(" | ".join(galat))


_PAKAI = set()


def _cuplikan(cari, detik, mentah, seed=0):
    k = (os.environ.get("PEXELS_API_KEY") or "").strip()
    if not k:
        raise Gagal("PEXELS_API_KEY tidak ada")
    q = urllib.parse.urlencode({"query": cari, "orientation": "portrait", "per_page": 20})
    vs = [v for v in _http("https://api.pexels.com/videos/search?" + q, key=k).get("videos", []) if v.get("duration", 0) >= min(detik, 5) and v["id"] not in _PAKAI]
    if not vs:
        raise Gagal(f"tidak ada cuplikan untuk {cari!r}")
    v = vs[random.Random(seed).randrange(min(5, len(vs)))]
    fs = [f for f in v["video_files"] if f.get("width") and f.get("height") and f["height"] > f["width"] and f["width"] >= 720 and f.get("file_type") == "video/mp4"]
    if not fs:
        raise Gagal("cuplikan tanpa berkas potret >= 720")
    f = min(fs, key=lambda x: abs(x["width"] - 1080))
    open(mentah, "wb").write(_http(f["link"], timeout=300, mentah=True)); _PAKAI.add(v["id"])
    return f"pexels:{v['id']}:{(v.get('user') or {}).get('name', '')}"


def _pixabay(cari, detik, mentah, seed=0):
    """Cadangan cuplikan: video Pixabay (lisensi Pixabay, diunduh lalu disimpan sendiri). Potret didahulukan; lanskap dipotong tengah."""
    k = (os.environ.get("PIXABAY_API") or "").strip()
    if not k:
        raise Gagal("PIXABAY_API tidak ada")
    for q_ in (cari, " ".join(cari.split()[:2])):
        q = urllib.parse.urlencode({"key": k, "q": q_[:100], "safesearch": "true", "per_page": 30})
        hs = [h for h in _http("https://pixabay.com/api/videos/?" + q).get("hits", []) if h.get("duration", 0) >= min(detik, 5) and h["id"] not in _PAKAI]
        calon = []
        for h in hs:
            fs = [f for f in h["videos"].values() if f.get("url") and f.get("height", 0) >= 1080]
            if fs:
                f = min(fs, key=lambda x: abs(x["height"] - 1920)); calon.append((f["height"] <= f["width"], h, f))
        calon.sort(key=lambda x: x[0])  # potret dulu, sisanya urutan relevansi
        if calon:
            pot = [c for c in calon if not c[0]] or calon
            _, h, f = pot[random.Random(seed).randrange(min(3, len(pot)))]
            open(mentah, "wb").write(_http(f["url"], timeout=300, mentah=True)); _PAKAI.add(h["id"])
            return f"pixabay:{h['id']}:{h.get('user', '')}"
    raise Gagal(f"pixabay: tidak ada cuplikan untuk {cari!r}")


def _stok(cari, detik, mentah, seed=0):
    try:
        return _cuplikan(cari, detik, mentah, seed)
    except Gagal as e:
        try:
            return _pixabay(cari, detik, mentah, seed)
        except Gagal as e2:
            raise Gagal(f"{e}; {e2}") from None


def _siapkan(mentah, keluar, lama):
    """Samakan ke 1080x1920, 30 fps, tanpa suara, tepat `lama` detik: melambat maksimal 1,35x, sisanya tahan frame akhir."""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mentah], capture_output=True, text=True, check=True).stdout)
    s = min(1.35, max(1.0, lama / d))
    vf = (f"setpts={s:.4f}*PTS,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,"
          f"tpad=stop_mode=clone:stop_duration={max(0.2, lama - d * s + 0.2):.2f},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mentah, "-an", "-vf", vf, "-t", f"{lama:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                    "-g", "15", "-movflags", "+faststart", keluar], check=True)


def klip(mesin, prompt, cari, lama, keluar, reel="", seed=0):
    """Buat satu klip `lama` detik. Kembalikan sumber ("muse:...", "seedance:...", "pexels:id:nama"). Gagal -> Gagal."""
    detik = min(8, max(4, math.ceil(lama / 1.35))); mentah = keluar + ".src.mp4"
    if mesin in ("muse", "seedance"):
        u = taksir(mesin, detik); n = terpakai()
        if n + u > BATAS_30HARI:
            raise Gagal(f"anggaran habis (terpakai ~US${n} dari US${BATAS_30HARI} per 30 hari)")
        if u > BATAS_REEL:
            detik = max(4, int(detik * BATAS_REEL / u))
    src = {"muse": lambda: _muse(prompt, detik, mentah, reel), "seedance": lambda: _seedance(prompt, detik, mentah, reel),
           "cuplikan": lambda: _stok(cari, lama, mentah, seed)}[mesin]()
    try:
        _siapkan(mentah, keluar, lama)
    except (subprocess.CalledProcessError, ValueError) as e:
        raise Gagal(f"berkas klip rusak: {type(e).__name__}") from None
    finally:
        if os.path.exists(mentah):
            os.remove(mentah)
    return src


# ------------------------------------------------------------------ arahan sutradara
def sutradara(bahan, narasi, nomor):
    """Prompt video per adegan dari narasi FINAL. Tujuh lapisan (bentuk, bahan, cahaya, warna, pelaku, udara, kamera) dan gerak yang
    diarahkan: antisipasi, percepatan, mengendap; satu sorot cahaya; satu kejadian yang memperagakan mekanisme kalimatnya."""
    p = f"""You direct one-shot vertical clips for an Indonesian finance reel. Topic: {bahan.get('judul')}
Narration per scene (Indonesian): {json.dumps({str(i): narasi[i] for i in nomor}, ensure_ascii=False)}
For EACH scene number write:
"prompt": 60-110 English words describing ONE continuous shot where a single physical event ACTS OUT the mechanism in the narration
(a visual metaphor people get with the sound off, not a person sitting at a desk). Cover in order: shapes and place, tactile materials, one motivated
key light with the rest darker, color, who or what moves (anticipation, acceleration, then settling), air (dust, steam, rain), and one camera move
with a reason. The strongest moment happens in the first second. Indonesian everyday setting when it fits. Fictional people only.
Never ask for text, numbers, charts with labels, logos or real people.
"cari": 2-3 English stock-footage keywords for the same idea.
JSON: {{"adegan": {{"<number>": {{"prompt": "...", "cari": "..."}}}}}}"""
    _, t = gemini.tanya(p, as_json=True, temperature=0.8)
    d = json.loads(t).get("adegan") or {}; out = {}
    for i in nomor:
        x = d.get(str(i)) or {}
        isi = re.sub(r"\s+", " ", str(x.get("prompt", ""))).strip()[:900]
        if isi:
            out[i] = {"prompt": isi + LARANG, "cari": str(x.get("cari") or "city street night")[:50]}
    return out


def pasang(bahan, narasi, timing, pub, rid, seed, jeda=0.25):
    """Pilih adegan, buat klip, kembalikan {"dir","adegan":[{"i","vid","sumber"}]} atau None. Tidak pernah melempar galat."""
    try:
        pb = bahan.get("pembawaan") or {}; v = bahan.get("variasi") or {}
        cerita = [i for i, a in enumerate(bahan["adegan"]) if a["tpl"] == "sinema" and i < len(timing)]
        rekaman = pb.get("visual") == "rekaman"; mode = os.environ.get("LAPIS") or v.get("lapis", "tanpa")
        if pb.get("subjenis") in TANPA_KLIP:
            return None
        if not cerita or (mode == "tanpa" and not rekaman):
            return None
        ai = [] if pb.get("subjenis") in TANPA_AI or bahan.get("berita_link") else tersedia()
        if os.environ.get("VIDEO_MESIN"):
            ai = [m for m in ai if m == os.environ["VIDEO_MESIN"]]
        elif ai and seed % 2:
            ai = ai[::-1]  # bergilir supaya belajar() punya pembanding antar mesin
        utama = cerita[0] if mode != "puncak" or len(cerita) < 2 else cerita[len(cerita) // 2]
        nomor = cerita if rekaman else [utama]
        teks = [" ".join(re.sub(r"\*\*", "", k) for k in a) for a in narasi]
        arah = sutradara(bahan, teks, nomor)
        sd = os.path.join(pub, "klip", rid); os.makedirs(sd, exist_ok=True); out = []
        for i in nomor:
            if i not in arah:
                continue
            urut = (ai if i == utama and mode != "cuplikan" else []) + ["cuplikan"]
            for m in urut:
                try:
                    s = klip(m, arah[i]["prompt"], arah[i]["cari"], timing[i]["dur"] + jeda, os.path.join(sd, f"k{i}.mp4"), rid, seed + i)
                    out.append({"i": i, "vid": f"k{i}.mp4", "sumber": s}); print(f"[klip] adegan {i} {s}", flush=True); break
                except (Gagal, KeyError, ValueError, OSError) as e:
                    print(f"[klip] adegan {i} {m} gagal: {str(e)[:260]}", flush=True)
        return {"dir": f"klip/{rid}", "adegan": out} if out else None
    except Exception as e:  # noqa: BLE001  lapisan tambahan: reel tetap jadi tanpa klip
        print("[klip] dilewati:", type(e).__name__, str(e)[:200], flush=True)
        return None


def kredit(k):
    """Baris caption untuk klip yang dipakai."""
    s = [a["sumber"] for a in (k or {}).get("adegan", [])]; out = []
    if any(x.startswith(("muse", "seedance")) for x in s):
        out.append("Sebagian visual dibuat dengan AI.")
    for situs in ("pexels", "pixabay"):
        p = list(dict.fromkeys(x.split(":", 2)[2] for x in s if x.startswith(situs + ":") and x.split(":", 2)[2]))
        if any(x.startswith(situs + ":") for x in s):
            out.append(f"Video: {situs.capitalize()}" + (f" ({', '.join(p)})" if p else "") + ".")
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["cek"]:
        print("MUSE_API:", "ada" if "muse" in tersedia() else "TIDAK ADA"); print("SEEDANCE_API:", "ada" if "seedance" in tersedia() else "TIDAK ADA")
        print("PEXELS_API_KEY:", "ada" if os.environ.get("PEXELS_API_KEY") else "TIDAK ADA", "| PIXABAY_API:", "ada" if os.environ.get("PIXABAY_API") else "TIDAK ADA"); print("terpakai 30 hari US$", terpakai(), "dari", BATAS_30HARI)
        if "muse" in tersedia():
            try:
                print("muse daftar video:", str(_http(MUSE, key="Bearer " + os.environ["MUSE_API"].strip()))[:160])
            except Gagal as e:
                print("muse daftar gagal:", str(e)[:240])
        if "seedance" in tersedia():
            print("bentuk kunci seedance:", pola_kunci(os.environ["SEEDANCE_API"]))
            try:
                print("seedance daftar tugas:", str(_http(SD + "?page_num=1&page_size=1", key="Bearer " + os.environ["SEEDANCE_API"].strip()))[:160])
            except Gagal as e:
                print("seedance daftar gagal:", str(e)[:240])
    elif a[:1] == ["uji"] and len(a) == 2:
        os.makedirs("uji-video", exist_ok=True)
        pr = ("A heavy glass jar full of golden coins stands on a wet wooden market table at dusk. A hairline crack snaps open in the first second and coins "
              "start leaking out in a thin stream, slow at first, then faster, then the last coin wobbles and settles. Real glass, worn brass, one warm "
              "lantern as key light, deep teal shadows, drifting steam. Slow push-in toward the crack." + LARANG)
        try:
            print("hasil:", klip(a[1], pr, "coins falling", 4.0, f"uji-video/{a[1]}.mp4", "uji"))
        except Gagal as e:
            sys.exit(f"{a[1]} gagal: {e}")
    else:
        sys.exit(__doc__)
