"""Cek kejelasan suara: transkripsi Whisper-small (ONNX, sherpa-onnx) lalu WER terhadap teks narasi.
Env ASR_DIR: folder model sherpa-onnx-whisper-small (rilis GitHub k2-fsa/sherpa-onnx)."""
import os, re, sys
import numpy as np, soundfile as sf, librosa, sherpa_onnx

D = os.environ.get("ASR_DIR", "/root/asr/sherpa-onnx-whisper-small")
_rec = None
def rec():
    global _rec
    if _rec is None:
        _rec = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=f"{D}/small-encoder.int8.onnx", decoder=f"{D}/small-decoder.int8.onnx",
            tokens=f"{D}/small-tokens.txt", language="id", task="transcribe", num_threads=2)
    return _rec

def transkrip(y, sr):
    if sr != 16000: y = librosa.resample(y, orig_sr=sr, target_sr=16000)
    s = rec().create_stream(); s.accept_waveform(16000, y.astype(np.float32)); rec().decode_stream(s)
    return s.result.text.strip()

from num2words import num2words
def _num(m):
    a = m.group(0).replace(".", "")
    if "," in a:
        i, f = a.split(",", 1)
        return num2words(int(i), lang="id") + " koma " + " ".join(num2words(int(c), lang="id") for c in f if c.isdigit())
    return num2words(int(a), lang="id")
def norm(t):
    t = t.lower().replace("rp", " ").replace("-", " ").replace("%", " persen")
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)  # ASR gaya Inggris: 9,125 / 16,815 = ribuan (13 Des 2026), bukan desimal
    t = re.sub(r"(\d+)\.(\d{1,2})(?!\d)", r"\1,\2", t)  # 0.5 / 6.5 = desimal (ribuan selalu 3 digit)
    t = re.sub(r"\d[\d.]*(,\d+)?", _num, t)
    t = t.replace("seratus", "seratus").replace("se ratus", "seratus")
    t = re.sub(r"[^a-z ]", " ", t)
    EQ = {"dapat": "dapet", "comment": "komen", "k enam": "keenam", "ngga": "nggak", "enggak": "nggak", "nggak": "nggak", "ke empat": "keempat", "ke lima": "kelima", "ke enam": "keenam",
          "ke tujuh": "ketujuh", "ke 4": "keempat", "ha pe": "hp", "hape": "hp", "tiap": "tiap", "sudah": "udah", "instrument": "instrumen", "kedua": "ke dua", "ketiga": "ke tiga", "kesepuluh": "ke sepuluh",
          "kesatu": "ke satu", "investasi mu": "investasimu", "di komen": "dikomen", "juta an": "juta"}
    t = " " + " ".join(t.split()) + " "
    for a, b in EQ.items(): t = t.replace(" " + a + " ", " " + b + " ")
    t = re.sub(r" ke (\d)", r" ke \1", t)
    return t.split()

def wer(ref, hyp):
    """Galat tingkat huruf setelah normalisasi, spasi diabaikan ("di cicil" = "dicicil"). Dinamai wer untuk kompatibilitas."""
    r, h = "".join(norm(ref)), "".join(norm(hyp))
    if not r:
        return 0.0
    prev = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        cur = [i] + [0] * len(h)
        for j in range(1, len(h) + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r[i - 1] != h[j - 1]))
        prev = cur
    return prev[-1] / len(r)


if __name__ == "__main__":
    y, sr = sf.read(sys.argv[1], dtype="float32"); y = y if y.ndim == 1 else y.mean(1)
    h = transkrip(y, sr); print(h); print("WER", round(wer(sys.argv[2], h), 3))
