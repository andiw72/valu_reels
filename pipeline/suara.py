"""Suara: narasi per kalimat dengan Gemini TTS, cek kejelasan dengan ASR (Whisper small ONNX), susun waktu adegan,
lalu mix dengan musik (ducking), SFX halus, dan loudnorm -14 LUFS.

Env: GEMINI_API_KEY, TTS_MODELS (opsional), ASR_DIR (folder sherpa-onnx-whisper-small), MUSIK (mp3 latar).
"""
import base64
import io
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

import numpy as np
import soundfile as sf

import angka

SR = 48000
LEAD, FIRST_LEAD, GAP, TAIL = 0.18, 0.04, 0.34, 0.4
MAKS_WER = 0.12  # galat huruf (CER) maksimal
MAKS_WER_POTONG = 0.18  # potongan dari permintaan per adegan: sedikit lebih longgar, hemat kuota (ASR whisper-small juga punya galat sendiri)
TTS_MODELS = [m.strip() for m in os.environ.get(
    "TTS_MODELS", "gemini-3.8-flash-tts,gemini-3.8-flash-lite-tts,gemini-3.1-flash-tts-preview,gemini-2.5-flash-preview-tts").split(",") if m.strip()]
API = "https://generativelanguage.googleapis.com/v1beta"
GAYA = ("Indonesian male voice-over (Jakarta accent) for a short personal-finance Reel. Energetic, warm and confident, like a friend "
        "sharing a surprising fact. Conversational, natural rhythm, fast pace with no long pauses, smile in the voice. "
        "Pronounce every number clearly.")
SUARA_BAWAAN = "Puck"
TEMPO = 1.08        # laju bicara pasca-TTS; produksi mengisi dari variasi per reel (1,04 / 1,08 / 1,12)
GAYA_EKSTRA = ""    # nada per reel (variasi.GAYA_SUARA), ditambahkan ke instruksi gaya TTS


# ------------------------------------------------------------------ Gemini TTS
def _cari_audio(o):
    """Cari data audio base64 di jawaban JSON (bentuk Interactions API maupun generateContent)."""
    if isinstance(o, dict):
        for k in ("output_audio", "inlineData", "inline_data", "audio"):
            if k in o:
                r = _cari_audio(o[k])
                if r:
                    return r
        d = o.get("data")
        if isinstance(d, str) and len(d) > 1000:
            return d, o.get("mime_type") or o.get("mimeType") or ""
        for v in o.values():
            r = _cari_audio(v)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _cari_audio(v)
            if r:
                return r
    return None


def _post(url, body, extra=None):
    h = {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"], **(extra or {})}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=180) as f:
        return json.load(f)


def _pcm(raw, mime):
    if raw[:4] == b"RIFF":
        y, sr = sf.read(io.BytesIO(raw), dtype="float32")
        return (y if y.ndim == 1 else y.mean(1)), sr
    sr = 24000
    if "rate=" in mime:
        try:
            sr = int(mime.split("rate=")[1].split(";")[0])
        except ValueError:
            pass
    return np.frombuffer(raw, "<i2").astype(np.float32) / 32768, sr


_TERAKHIR = [0.0]
JEDA_TTS = 6.5  # detik antar permintaan: tier gratis sekitar 10 permintaan/menit per model


def tts(teks, suara=SUARA_BAWAAN, gaya=GAYA):
    """Kembalikan (audio float32, sr, model). Mencoba Interactions API lalu generateContent untuk tiap model.
    Permintaan diberi jeda supaya tidak kena batas 429; bila tetap 429, langsung pindah model berikutnya."""
    galat = []
    if MESIN["aktif"] == "eleven":
        try:
            return tts_eleven(teks.replace("\n", "\n\n"))
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"elevenlabs HTTP {e.code} {e.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
            raise RuntimeError(f"elevenlabs {type(e).__name__}")
    if MESIN["aktif"] == "chirp":
        try:
            return tts_chirp(teks, CHIRP_SUARA)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"chirp HTTP {e.code} {e.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
            raise RuntimeError(f"chirp {type(e).__name__}")
    tunggu = JEDA_TTS - (time.time() - _TERAKHIR[0])
    if tunggu > 0:
        time.sleep(tunggu)
    _TERAKHIR[0] = time.time()
    for m in TTS_MODELS:
        tries = [
            (f"{API}/interactions", {"model": m, "input": [{"type": "user_input", "content": [
                {"type": "text", "text": teks, "annotations": [{"type": "speech_metadata", "style": gaya}]}]}],
                "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": suara}]}},
             {"Api-Revision": "2026-05-20"}),
            (f"{API}/models/{m}:generateContent", {"contents": [{"role": "user", "parts": [{"text":
                f"Synthesize speech only. Director's notes: {gaya}\nTRANSCRIPT (Indonesian, read exactly):\n{teks}"}]}],
                "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": suara}}}}},
             None),
        ]
        for url, body, extra in tries:
            for k in range(2):
                try:
                    r = _cari_audio(_post(url, body, extra))
                    if not r:
                        galat.append(f"{m}: tanpa audio")
                        break
                    y, sr = _pcm(base64.b64decode(r[0]), r[1])
                    return y, sr, m
                except urllib.error.HTTPError as e:
                    galat.append(f"{m} {url.rsplit('/', 1)[-1][:20]}: HTTP {e.code} {e.read()[:300]!r}")
                    if e.code in (500, 503) and k == 0:
                        time.sleep(6)
                        continue
                    break
                except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as e:
                    galat.append(f"{m}: {type(e).__name__}")
                    break
    raise RuntimeError("TTS gagal: " + " | ".join(galat[-6:]))


# ------------------------------------------------------------------ Google Cloud TTS Chirp 3 HD (uji pemilik 11 Des 2026)
# Gratis 1 juta karakter/bulan (butuh billing aktif di project Google Cloud). Nama suara sama dengan suara Gemini (Puck, Charon, ...).
# Kunci: GCP_TTS_KEY (API key dibatasi ke Text-to-Speech API) atau GCP_SA_JSON (isi JSON service account).
CHIRP_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"


# Keputusan pemilik 11 Des 2026 22:35: suara utama Gemini Orus; kuota Gemini habis -> seluruh reel diulang dengan Chirp Fenrir
# (satu reel tidak pernah mencampur dua suara). TTS_MESIN=chirp memaksa Chirp dari awal (uji).
CHIRP_SUARA = os.environ.get("CHIRP_SUARA", "Umbriel")  # pemilik 12 Des 2026 18:09: Umbriel (uji 16 suara, cara per adegan)
MESIN = {"aktif": os.environ.get("TTS_MESIN") if os.environ.get("TTS_MESIN") in ("chirp", "eleven") else "gemini"}


def chirp_ada():
    # pemilik 12 Des 2026 20:09: semua reel HANYA suara Gemini Orus; kuota habis = tunggu kuota (detak mengulang tiap 60 menit).
    # Cadangan Chirp Umbriel hanya bila IZINKAN_CHIRP=1 diset manual.
    return os.environ.get("IZINKAN_CHIRP", "0") == "1" and bool(os.environ.get("GCP_TTS_KEY") or os.environ.get("GCP_SA_JSON"))


# Cadangan ElevenLabs (pemilik 13 Des 2026 17:02: fallback TTS bila kuota Gemini Orus habis). Kunci: ELEVENLABS_API.
# Paket gratis ElevenLabs: tanpa lisensi komersial dan wajib atribusi; aktif hanya bila ELEVENLABS_AKTIF=1 (keputusan pemilik).
# Satu reel tetap satu suara: kuota Orus habis di tengah jalan = seluruh reel disusun ulang dengan ElevenLabs.
ELEVEN_URL = "https://api.elevenlabs.io/v1"
# 13 Des 2026 (evaluasi pemilik: lebih enerjik, bercerita, bernada): Liam + eleven_v3, variasi nada 5,5 semitone (Brian 3,0), ASR WER 0,068
ELEVEN_MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_v3")
ELEVEN_BAWAAN = ("TX3LPaxmHKxFdv7VOQHJ", "Liam")
ELEVEN_PILIH = ["Brian", "Adam", "Daniel", "George", "Bill", "Liam"]  # suara pria bawaan, dipilih yang tersedia di akun
_ELEVEN = {}


def _eleven_key():
    return (os.environ.get("ELEVENLABS_API") or os.environ.get("ELEVENLABS_API_KEY") or "").strip()


def eleven_ada():
    return False  # 25 Des 2026: paket gratis wajib atribusi, sedangkan caption tanpa sumber (pemilik). Kuota Orus habis = reel menunggu


def eleven_suara():
    if "id" not in _ELEVEN:
        vid = os.environ.get("ELEVENLABS_SUARA", "").strip() or ELEVEN_BAWAAN[0]
        nama = vid if vid != ELEVEN_BAWAAN[0] else ELEVEN_BAWAAN[1]
        if not vid:
            req = urllib.request.Request(f"{ELEVEN_URL}/voices", headers={"xi-api-key": _eleven_key()})
            try:
                with urllib.request.urlopen(req, timeout=60) as f:
                    vs = json.load(f).get("voices", [])
            except urllib.error.HTTPError as e:  # kunci tanpa izin baca suara: pakai suara bawaan Brian
                print("elevenlabs /voices:", e.code, e.read()[:200], flush=True)
                vs = [{"voice_id": "nPczCjzI2devNBz1zQrb", "name": "Brian"}]
            by = {v.get("name", "").split(" ")[0]: v for v in vs}
            v = next((by[n] for n in ELEVEN_PILIH if n in by), vs[0] if vs else None)
            if not v:
                raise RuntimeError("elevenlabs: tidak ada suara di akun")
            vid, nama = v["voice_id"], v.get("name", "")
        _ELEVEN.update(id=vid, nama=nama)
    return _ELEVEN["id"], _ELEVEN["nama"]


def tts_eleven(teks):
    vid, _ = eleven_suara()
    vs = {"stability": 0.5, "similarity_boost": 0.8} if ELEVEN_MODEL == "eleven_v3" else \
        {"stability": 0.35, "similarity_boost": 0.8, "style": 0.55, "use_speaker_boost": True}  # lebih ekspresif (pemilik 13 Des 2026)
    body = {"text": teks, "model_id": ELEVEN_MODEL, "voice_settings": vs}
    req = urllib.request.Request(f"{ELEVEN_URL}/text-to-speech/{vid}?output_format=pcm_24000", data=json.dumps(body).encode(),
                                 headers={"xi-api-key": _eleven_key(), "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as f:
        raw = f.read()
    y, sr = _pcm(raw, "audio/L16;rate=24000")
    return y, sr, "elevenlabs:" + ELEVEN_MODEL


def cadangan_ada():
    return eleven_ada() or chirp_ada()


class KuotaHabis(RuntimeError):
    pass


def _gcp_token():
    from google.auth.transport.requests import Request
    from google.oauth2 import service_account
    cr = service_account.Credentials.from_service_account_info(json.loads(os.environ["GCP_SA_JSON"]),
                                                               scopes=["https://www.googleapis.com/auth/cloud-platform"])
    cr.refresh(Request())
    return cr.token


def tts_chirp(teks, suara=SUARA_BAWAAN, laju=None, markup=None):
    """markup: teks dengan tag jeda Chirp 3 HD ([pause short], [pause], [pause long]); dipakai untuk satu adegan sekaligus
    supaya intonasi mengalir antar kalimat (12 Des 2026: Chirp per kalimat terdengar datar seperti dibacakan)."""
    body = {"input": {"markup": markup} if markup else {"text": teks}, "voice": {"languageCode": "id-ID", "name": f"id-ID-Chirp3-HD-{suara}"},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000,
                            "speakingRate": float(laju or os.environ.get("CHIRP_LAJU", "0.95"))}}
    h = {"Content-Type": "application/json"}; url = CHIRP_URL
    if os.environ.get("GCP_TTS_KEY"):
        url += "?key=" + os.environ["GCP_TTS_KEY"]
    else:
        h["Authorization"] = "Bearer " + _gcp_token()
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=120) as f:
        raw = base64.b64decode(json.load(f)["audioContent"])
    y, sr = _pcm(raw, "")
    return y, sr, "chirp3-hd"


# ------------------------------------------------------------------ pemrosesan audio
def _ff(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def poles(y, sr):
    """Resample 48 kHz, potong hening tepi, EQ ruang bicara + kompresor ringan."""
    sf.write("/tmp/v_in.wav", y, sr)
    _ff(["-i", "/tmp/v_in.wav", "-ar", str(SR), "-ac", "1", "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
         f"atempo={TEMPO},adeclick=window=55:overlap=75,highpass=f=70,lowpass=f=15500,equalizer=f=160:t=q:w=0.9:g=1.5,equalizer=f=400:t=q:w=1.3:g=-1.5,equalizer=f=3500:t=q:w=1:g=1.5,"
         "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120:makeup=2", "/tmp/v_out.wav"])
    z = sf.read("/tmp/v_out.wav", dtype="float32")[0]
    n = int(0.006 * SR)
    if len(z) > 2 * n:
        z[:n] *= np.linspace(0, 1, n); z[-n:] *= np.linspace(1, 0, n)
    return z


def kalimat(show, suara, log):
    """Satu kalimat subtitle -> audio terbaik (galat ASR terendah). 3 take dengan suara utama, lalu 2 take cadangan
    (suara lain). Galat <= MAKS_WER lolos; sampai 0,3 tetap dipakai dan dicatat (keputusan pemilik: posting tidak terlalu ketat);
    di atas 0,3 video dibatalkan."""
    if os.environ.get("SUARA_UJI") == "1":  # uji jalur tanpa kuota TTS (workflow uji-reel): nada lembut sepanjang ~2,6 kata/detik
        n = int(SR * max(0.8, len(show.replace("**", "").split()) / 2.6)); q = np.arange(n) / SR
        log.append({"show": show, "wer": 0.0, "dur": round(n / SR, 2), "uji": True})
        return (0.08 * np.sin(2 * np.pi * 220 * q) * np.minimum(1, np.minimum(q, n / SR - q) / 0.05)).astype(np.float32)
    import asr
    say = angka.ucap(show); best = None
    calon = [suara, suara, suara]  # satu suara per reel (pemilik 11 Des 2026)
    # semua model kena batas per menit (429): tunggu lalu ulang, maksimal 4 putaran (reel panjang = banyak kalimat)
    for k, sv in enumerate(calon + [suara] * 4):
        if k >= len(calon) and best is not None:
            break
        try:
            y, sr, m = tts(say, sv)
        except RuntimeError as e:
            msg = str(e)
            print("tts gagal:", msg[-420:] if "429" in msg else msg[:200])
            if "429" in msg and MESIN["aktif"] == "gemini" and cadangan_ada():
                MESIN["n429"] = MESIN.get("n429", 0) + 1
                if "PerDay" in msg or MESIN["n429"] >= 2:  # kuota harian (atau 429 berulang): pindah ke Chirp Fenrir untuk seluruh reel
                    raise KuotaHabis(msg[-200:])
            if "429" in msg:
                time.sleep(35 if k < len(calon) else 65)
            continue
        p = poles(y, sr)
        h = asr.transkrip(p, SR); w = asr.wer(say, h)
        if best is None or w < best[0]:
            best = (w, p, h, m)
        if best[0] <= MAKS_WER:  # cukup jelas: hemat kuota TTS
            break
    if best is None:
        raise RuntimeError(f"TTS gagal total: {say!r}")
    log.append({"show": show, "say": say, "asr": best[2], "wer": round(best[0], 3), "model": best[3], "dur": round(len(best[1]) / SR, 2)})
    if best[0] > 0.3:
        raise RuntimeError(f"suara tidak jelas (WER {best[0]:.2f}): {say!r} -> {best[2]!r}")
    if best[0] > MAKS_WER:
        print(f"peringatan: suara kurang jelas (WER {best[0]:.2f}): {say!r} -> {best[2]!r}")
    return best[1]


# ------------------------------------------------------------------ hemat kuota (pemilik 12 Des 2026): satu permintaan TTS per adegan
# Semua kalimat satu adegan dibacakan sekali (jeda jelas antar kalimat), dipotong di jeda hening terpanjang, tiap potongan dicek ASR.
# Potongan yang kurang jelas dibuat ulang per kalimat (jalur lama). Pemotongan gagal (jumlah jeda tidak cocok): seluruh adegan jalur lama.
HEMAT = os.environ.get("TTS_HEMAT", "1") == "1"
GAYA_ADEGAN = GAYA + (" Read each line as its own sentence and leave a clear pause of about half a second between lines. "
                      "Do not read line breaks or punctuation names aloud.")


def _potong(y, sr, n):
    """Bagi audio jadi n potongan di n-1 jeda hening terpanjang (>= 0,18 dtk). None bila jeda kurang."""
    f = int(sr * 0.01); m = len(y) // f
    if m < 10:
        return None
    e = np.sqrt(np.mean(y[: m * f].reshape(m, f) ** 2, axis=1)); ambang = max(1e-4, np.percentile(e, 95) * 0.06)
    diam = e < ambang; jeda = []; i = 0
    while i < m:
        if diam[i]:
            j = i
            while j < m and diam[j]:
                j += 1
            if i > 5 and j < m - 5 and (j - i) >= 18:
                jeda.append((j - i, (i + j) // 2))
            i = j
        else:
            i += 1
    if len(jeda) < n - 1:
        return None
    titik = sorted(c for _, c in sorted(jeda, reverse=True)[: n - 1])
    batas = [0] + [c * f for c in titik] + [len(y)]
    return [y[a:b] for a, b in zip(batas, batas[1:])]


def adegan_hemat(ks, suara, log):
    """Audio per kalimat untuk satu adegan dengan satu permintaan TTS. None = pakai jalur per kalimat."""
    import asr
    if len(ks) < 2:
        return None
    says = [angka.ucap(k) for k in ks]
    if MESIN["aktif"] == "chirp":  # satu adegan sekaligus dengan tag jeda: intonasi mengalir, tidak mulai datar tiap kalimat
        try:
            y, sr, mdl = tts_chirp("", CHIRP_SUARA, markup=" [pause long] ".join(says))
        except urllib.error.HTTPError as e:
            print("chirp markup gagal:", e.code, e.read()[:200], flush=True)
            try:
                y, sr, mdl = tts_chirp(" ... ".join(says), CHIRP_SUARA)
            except Exception as e2:  # noqa: BLE001
                print("chirp adegan gagal:", str(e2)[:200], flush=True); return None
        except Exception as e:  # noqa: BLE001
            print("chirp adegan gagal:", str(e)[:200], flush=True); return None
    for k in range(0 if MESIN["aktif"] == "chirp" else 3):
        try:
            y, sr, mdl = tts("\n".join(says), suara, GAYA_ADEGAN + (" " + GAYA_EKSTRA if GAYA_EKSTRA else ""))
            break
        except RuntimeError as e:
            msg = str(e); print("tts adegan gagal:", msg[-300:] if "429" in msg else msg[:200], flush=True)
            if "429" not in msg or k == 2:
                return None
            time.sleep(40)
    pot = _potong(y, sr, len(ks))
    if not pot:
        print(f"[hemat] jeda tidak cocok ({len(ks)} kalimat): jalur per kalimat", flush=True)
        return None
    out = []
    for show, say, seg in zip(ks, says, pot):
        pl = poles(seg, sr); h = asr.transkrip(pl, SR); w = asr.wer(say, h)
        if w > MAKS_WER_POTONG:
            print(f"[hemat] ulang per kalimat (WER {w:.2f}): {say!r} -> {h!r}", flush=True)
            out.append(kalimat(show, suara, log)); continue
        log.append({"show": show, "say": say, "asr": h, "wer": round(w, 3), "model": mdl + ":adegan", "dur": round(len(pl) / SR, 2)})
        out.append(pl)
    return out


def susun(adegan_kalimat, suara):
    """adegan_kalimat: [[show, ...], ...]. Kembalikan (vo float32, timing [{dur, caps}], log).
    Kuota Gemini habis di tengah jalan: seluruh reel disusun ulang dengan Chirp (suara konsisten)."""
    try:
        return _susun(adegan_kalimat, suara)
    except KuotaHabis as e:
        if eleven_ada():
            print(f"[suara] kuota Gemini habis ({str(e)[:120]}); seluruh reel pakai ElevenLabs", flush=True)
            MESIN["aktif"] = "eleven"
            return _susun(adegan_kalimat, "eleven")
        print(f"[suara] kuota Gemini habis ({str(e)[:120]}); seluruh reel pakai Chirp {CHIRP_SUARA}", flush=True)
        MESIN["aktif"] = "chirp"
        return _susun(adegan_kalimat, CHIRP_SUARA)


def suara_dipakai(suara):
    if MESIN["aktif"] == "eleven":
        return "elevenlabs:" + (_ELEVEN.get("nama") or "")
    return f"chirp:{CHIRP_SUARA}" if MESIN["aktif"] == "chirp" else suara


def _susun(adegan_kalimat, suara):
    timing, klip, t0, log = [], [], 0.0, []
    for i, ks in enumerate(adegan_kalimat):
        t = FIRST_LEAD if i == 0 else LEAD; caps = []
        siap = adegan_hemat(ks, suara, log) if HEMAT and os.environ.get("SUARA_UJI") != "1" else None
        for j, show in enumerate(ks):
            a = siap[j] if siap else kalimat(show, suara, log); d = len(a) / SR
            caps.append({"at": round(t, 3), "sp": round(d, 3), "show": show}); klip.append((t0 + t, a)); t += d + GAP
        dur = t - GAP + TAIL
        for j, c in enumerate(caps):
            c["dur"] = round((caps[j + 1]["at"] if j + 1 < len(caps) else dur) - c["at"], 3)
        timing.append({"dur": round(dur, 3), "caps": caps}); t0 += round(dur, 3)
    N = int(t0 * SR) + 1; vo = np.zeros(N, np.float32)
    for s, a in klip:
        i = int(s * SR); vo[i:i + len(a)] += a[:N - i]
    return vo, timing, log


def _sfx(kind, rng):
    if kind == "whoosh":
        n = int(0.5 * SR); k = np.linspace(0, 1, n)
        x = np.convolve(rng.standard_normal(n), np.ones(40) / 40, "same"); x = np.convolve(x, np.ones(12) / 12, "same")
        return (x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * k ** 0.7) ** 3 * 0.22).astype(np.float32)
    n = int(0.16 * SR); q = np.arange(n) / SR
    return (np.sin(2 * np.pi * 660 * q * (1 + 0.2 * np.exp(-q * 30))) * np.exp(-q * 22) * np.minimum(1, q / 0.004) * 0.1).astype(np.float32)


def _benturan(jenis, rng):
    """Bunyi kejadian fisik template tangga (20 Des 2026, arahan suara: tiap gerak besar berbunyi). Sintetis, serangan 4 ms (tanpa klik)."""
    n = int(SR * (0.5 if jenis in ("dum", "retak") else 0.12)); t = np.arange(n) / SR
    serang = np.minimum(1, t / 0.004)
    if jenis == "dum":      # bola mendarat / layar membeku: dentum rendah
        x = np.sin(2 * np.pi * (70 - 30 * t) * t) * np.exp(-t * 9) + 0.15 * rng.standard_normal(n) * np.exp(-t * 40)
    elif jenis == "retak":  # lantai pecah: derak bernada turun + desis
        x = 0.6 * rng.standard_normal(n) * np.exp(-t * 7) * (1 + np.sin(2 * np.pi * 23 * t)) / 2 + 0.5 * np.sin(2 * np.pi * (180 - 120 * t) * t) * np.exp(-t * 6)
    else:                   # anak tangga: ketukan kayu pendek
        x = np.sin(2 * np.pi * 900 * t) * np.exp(-t * 60) + 0.3 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90)
    return (x * serang / (np.abs(x).max() + 1e-9)).astype(np.float32)


def mix(vo, timing, out, musik=None, vol_musik=0.14, tekan=None, seed=11, vokal=True, peristiwa=None):
    """vokal=False: reel tanpa suara (aturan segmen `musik`): narasi tetap jadi patokan waktu teks, tapi yang terdengar musik + SFX."""
    N = len(vo); tot = N / SR
    rng = np.random.default_rng(11); fx = np.zeros(N, np.float32); t0 = 0.0
    import sfx as _s
    bk = _s.bank(seed, SR)  # earshot (16 Des 2026): bunyi bervariasi per reel; kosong = bunyi sintetis lama

    def taruh(x, t, gain):
        j = int(max(0, t) * SR)
        if j < N:
            fx[j:j + len(x)] += (x[:N - j] * gain).astype(np.float32)
    for i, sc in enumerate(timing):
        if i > 0:
            if "transisi" in bk:  # puncak whoosh tepat di potongan adegan
                taruh(bk["transisi"], t0 - _s.puncak(bk["transisi"], SR), 0.2)
            else:
                taruh(_sfx("whoosh", rng), t0 - 0.55, 1.0)
        for c in sc["caps"][1:]:
            if "kata" in bk:
                taruh(bk["kata"], t0 + c["at"] - 0.04 - _s.puncak(bk["kata"], SR), 0.06)
            else:
                taruh(_sfx("pop", rng), t0 + c["at"] - 0.22, 1.0)
        t0 += sc["dur"]
    if peristiwa:  # [(indeks adegan, detik relatif, jenis)] dari template tangga
        mulai = np.cumsum([0.0] + [sc["dur"] for sc in timing])
        for i, d, j in peristiwa:
            if i < len(timing):
                taruh(_benturan(j, rng), float(mulai[i]) + d, {"dum": 0.5, "retak": 0.42, "tuk": 0.22}.get(j, 0.3))
    for z in tekan or []:  # zoom penekanan: puncak bunyi saat kamera mencapai zoom (0,14 dtk setelah titik)
        if "zoom" in bk:
            taruh(bk["zoom"], z["at"] + 0.1 - _s.puncak(bk["zoom"], SR), 0.18)
    m = np.zeros(N, np.float32)
    musik = musik or os.environ.get("MUSIK")
    if musik and os.path.exists(musik):
        _ff(["-stream_loop", "-1", "-i", musik, "-t", str(tot + 1), "-af", "equalizer=f=2500:t=q:w=1.2:g=-7,equalizer=f=1200:t=q:w=1:g=-3",
             "-ac", "1", "-ar", str(SR), "/tmp/m.wav"])
        m = sf.read("/tmp/m.wav", dtype="float32")[0]; m = np.pad(m, (0, max(0, N - len(m))))[:N]; m /= np.abs(m).max() + 1e-9
    look = int(0.3 * SR); lvl = np.abs(np.concatenate([vo[look:], np.zeros(look, np.float32)]))
    env = np.zeros(N, np.float32); e = 0.0; ga, gr = np.exp(-64 / (0.15 * SR)), np.exp(-64 / (0.9 * SR))
    for i in range(0, N, 64):
        v = float(lvl[i:i + 64].max()); e = ga * e + (1 - ga) * v if v > e else gr * e + (1 - gr) * v; env[i:i + 64] = e
    duck = 1 - 0.75 * np.clip(env / 0.05, 0, 1)
    fade = np.minimum(1, np.arange(N) / (0.25 * SR)) * np.clip((N - np.arange(N)) / (1.2 * SR), 0, 1)
    # Satu momen hening (arahan suara, referensi 20 Des 2026: "tiap gerak besar dapat bunyi, satu momen dapat hening"): musik dan SFX
    # turun ke nol ~0,5 dtk tepat sebelum titik tekan yang paling dekat 55% durasi, lalu bunyi zoom lebih keras di titik itu.
    if tekan:
        hz = min(tekan, key=lambda z: abs(z["at"] - 0.55 * tot))["at"]
        tt = np.arange(N) / SR
        hen = np.clip(np.maximum((hz - 0.45 - tt) / 0.1, (tt - hz - 0.05) / 0.3), 0, 1).astype(np.float32)
        m = m * hen; fx = fx * hen
        if "zoom" in bk:
            taruh(bk["zoom"], hz + 0.1 - _s.puncak(bk["zoom"], SR), 0.32)
    if not vokal:  # musik penuh tanpa ducking, SFX sedikit lebih terdengar
        y = m * 0.8 * fade + fx * 0.8
    else:
        y = vo / (np.abs(vo).max() + 1e-9) * 0.9 + m * vol_musik * duck * fade + fx * 0.6
    sf.write("/tmp/mix.wav", (y / max(1, np.abs(y).max())).astype(np.float32), SR)
    _ff(["-i", "/tmp/mix.wav", "-af", "adeclick=window=55:overlap=75,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), out])
