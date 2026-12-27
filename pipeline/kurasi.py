#!/usr/bin/env python3
"""Kurasi pra-tayang (pemilik 27 Des 2026 18:49: "bukan post terus ada temuan baru diperbaiki setelahnya").

Reel jadi ditonton utuh (video + suara) oleh dua juri Gemini terpisah SEBELUM boleh tayang. Yang tidak lulus direvisi dengan catatannya,
paling banyak MAKS_PERCOBAAN kali, lalu ditahan. Hari tanpa reel lulus = tidak tayang.

Dasar ambang (40 reel teraudit s.d. 27 Des 2026): semua dimensi >= 4 dari 5 = 7 dari 9 reel tembus 1.000 views; sisanya 11 dari 31.
Catatan: audit lama diberi tahu reel mana yang diarsip pemilik, jadi angka itu condong bagus. Juri di sini tidak diberi tahu apa pun.
Tiga reel terbesar (40.767, 20.475, 13.720 views) sama-sama banyak disimpan dan dibagikan, karena itu alasan menyimpan atau mengirim ikut dinilai.
Lulus kurasi memperbesar peluang, bukan jaminan ramai.

python3 pipeline/kurasi.py <id>            nilai draf, tulis data/kurasi.json dan data/kurasi.md
python3 pipeline/kurasi.py --uji id1,id2   kalibrasi pada reel lama, tidak menulis apa pun
"""
import datetime as dt
import json
import os
import statistics as st
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(os.path.dirname(HERE), "data")
sys.path.insert(0, HERE)
F = os.path.join(DATA, "kurasi.json"); F_MD = os.path.join(DATA, "kurasi.md")
DIM = ["hook", "materi", "alur", "kalimat", "tampilan", "suara"]
BIDANG = {"hook": "naskah", "materi": "naskah", "alur": "naskah", "kalimat": "naskah", "tampilan": "visual", "suara": "audio"}
MIN_DIM = 4.0        # rata-rata dua juri, tiap dimensi
MIN_GUNA = 6.5       # nilai tertinggi dari "ingin simpan" dan "ingin kirim" (0-10), rata-rata dua juri
MAKS_PERCOBAAN = 3

PROMPT = """Tonton video Reels ini sampai habis, dengan suaranya. Kamu {peran}
Akun edukasi keuangan Indonesia tanpa wajah. Penontonnya pekerja 23-40 tahun yang sudah punya aplikasi saham. Kamu tidak mengenal pembuatnya dan
tidak perlu menyenangkan siapa pun. Kebanyakan video biasa saja: nilai 3 berarti biasa, 4 bagus, 5 jarang sekali. Sebut hanya yang benar-benar
terlihat atau terdengar, dengan detiknya. Jangan menebak, jangan mengulang catatan umum.

Nilai 1-5:
- hook: 3 detik pertama membuat orang berhenti menggulir dan ingin tahu lanjutannya
- materi: ada satu temuan yang belum diketahui penonton itu, lengkap dengan sebabnya
- alur: tiap bagian menambah rasa ingin tahu, tidak ada pengulangan, akhir menjawab awal
- kalimat: sekali dengar langsung paham, terdengar seperti orang bicara
- tampilan: gambar memperagakan yang diucapkan, teks terbaca, tidak bertumpuk, tidak kosong, tidak monoton
- suara: pengucapan benar, nada hidup, jeda pas, musik dan efek tidak menutupi suara

JSON:
{{"skor": {{"hook": n, "materi": n, "alur": n, "kalimat": n, "tampilan": n, "suara": n}},
 "temuan": "satu kalimat: hal baru yang kamu tahu setelah menonton (kosong bila tidak ada)",
 "simpan": 0-10, "kirim": 0-10, "untuk_siapa": "siapa yang akan menyimpan atau mengirim ini, dan kenapa",
 "berhenti_detik": detik saat penonton biasa paling mungkin pergi, "berhenti_sebab": "...",
 "cacat": [{{"bidang": "naskah|visual|audio", "detik": n, "berat": true/false, "masalah": "yang terlihat/terdengar", "perbaikan": "perintah konkret"}}]}}
"berat" hanya untuk: teks terpotong atau bertumpuk sampai tidak terbaca, layar kosong, gambar bertentangan dengan ucapan, kata salah ucap sampai salah arti,
suara tertutup musik, kalimat terputus, atau fakta yang bertentangan di dalam video sendiri. Maksimal 5 cacat, urut dari yang paling merugikan."""
PERAN = ["penonton yang sedang menggulir di kereta dan gampang bosan.", "sutradara video pendek yang teliti soal gambar, suara, dan naskah."]


def baca():
    try:
        return json.load(open(F))
    except (OSError, ValueError):
        return {}


def kunci(rid):
    """Draf antrean diproduksi ulang dengan tanggal baru, jadi percobaannya dihitung per nama slot; slot a dihitung per tanggal."""
    s = rid[11:]
    return rid if s in ("a", "b", "c") else s


def lulus(rid):
    return baca().get(rid, {}).get("status") == "lulus"


def batal(rid):
    """Video berubah (produksi atau render ulang): nilai lama tidak berlaku, jumlah percobaan tetap dihitung."""
    K = baca()
    if rid in K:
        K[rid]["status"] = "ulang"; json.dump(K, open(F, "w"), ensure_ascii=False, indent=1)


def _kecilkan(vid):
    """Salinan kecil untuk juri (batas kirim langsung 20 MB)."""
    out = tempfile.mktemp(suffix=".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-vf", "scale=540:-2,fps=15", "-c:v", "libx264", "-preset", "fast", "-b:v", "900k", "-maxrate", "1200k",
                    "-bufsize", "2400k", "-c:a", "aac", "-b:a", "96k", out], check=True)
    b = open(out, "rb").read(); os.unlink(out)
    return b


def _juri(b, peran):
    import gemini
    besar = [m for m in gemini.MODELS if "lite" not in m]  # model kecil terlalu murah hati dan sering mengarang cacat
    for coba in range(3):
        _, t = gemini.tanya(PROMPT.format(peran=peran), as_json=True, temperature=0.2, models=besar, media=[("video/mp4", b)])
        try:
            d = json.loads(t); d = d[0] if isinstance(d, list) else d
            d["skor"] = {k: float(d["skor"][k]) for k in DIM}
            d["simpan"], d["kirim"] = float(d.get("simpan") or 0), float(d.get("kirim") or 0)
            return d
        except (ValueError, KeyError, TypeError, IndexError):
            if coba == 2:
                raise RuntimeError("jawaban juri tidak terbaca")


def nilai(vid, meta):
    b = _kecilkan(vid); J = [_juri(b, p) for p in PERAN]
    skor = {k: round(st.mean(j["skor"][k] for j in J), 1) for k in DIM}
    guna = round(max(st.mean(j["simpan"] for j in J), st.mean(j["kirim"] for j in J)), 1)
    cacat = [c for j in J for c in (j.get("cacat") or []) if isinstance(c, dict) and c.get("masalah")]
    berat = [c for c in cacat if c.get("berat") is True]
    gagal = [f"{k} {v:g}/5" for k, v in skor.items() if v < MIN_DIM]
    gagal += [f"alasan menyimpan atau mengirim {guna:g}/10"] if guna < MIN_GUNA else []
    gagal += ["tidak ada temuan"] if not all(str(j.get("temuan") or "").strip() for j in J) else []
    gagal += [f"cacat berat: {c['masalah']}" for c in berat] if sum(any(c.get("berat") is True for c in (j.get("cacat") or []) if isinstance(c, dict)) for j in J) == 2 else []
    if (meta.get("paham") or {}).get("lulus") is False and (meta.get("paham") or {}).get("dasar") is False:
        gagal.append("penonton uji belum menangkap inti naskah")
    bid = {BIDANG[k] for k, v in skor.items() if v < MIN_DIM} | {c.get("bidang") for c in berat if gagal}
    if guna < MIN_GUNA or any(x.startswith(("tidak ada", "penonton uji")) for x in gagal):
        bid.add("naskah")
    return {"lulus": not gagal, "skor": skor, "guna": guna, "gagal": gagal, "bidang": sorted(x for x in bid if x in ("naskah", "visual", "audio")),
            "temuan": [j.get("temuan") for j in J], "untuk_siapa": [j.get("untuk_siapa") for j in J],
            "berhenti": [f"dtk {j.get('berhenti_detik')}: {j.get('berhenti_sebab')}" for j in J],
            "catatan": [{k: c.get(k) for k in ("bidang", "detik", "berat", "masalah", "perbaikan")} for c in sorted(cacat, key=lambda c: c.get("berat") is not True)]}


def laporan(K):
    L = ["# Kurasi pra-tayang (pipeline/kurasi.py)", "", f"Syarat lulus: semua sisi >= {MIN_DIM:g}/5, alasan simpan/kirim >= {MIN_GUNA:g}/10, ada temuan, tanpa cacat berat.", ""]
    for i in sorted(K, key=lambda x: K[x].get("waktu", ""), reverse=True)[:15]:
        k = K[i]
        L += [f"## {i} {k.get('topik')}: {k['status']} (percobaan {k['percobaan']})", "- skor: " + ", ".join(f"{a} {b:g}" for a, b in k["skor"].items()) + f", simpan/kirim {k['guna']:g}",
              *[f"- gagal: {x}" for x in k["gagal"]], *[f"- temuan: {x}" for x in k["temuan"]], *[f"- penonton pergi: {x}" for x in k["berhenti"]],
              *[f"- {c['bidang']} dtk {c['detik']}: {c['masalah']} | {c['perbaikan']}" for c in k["catatan"][:6]], ""]
    open(F_MD, "w").write("\n".join(L) + "\n")


def catatan_revisi(rid):
    """{naskah, naskah_catatan, audio, percobaan} untuk produksi ulang, atau None."""
    k = baca().get(rid)
    if not k:
        return None
    amb = lambda b: [f"{c['masalah']} -> {c['perbaikan']}" for c in k["catatan"] if c.get("bidang") == b][:4]
    return {"naskah": k.get("naskah"), "catatan": [f"belum lulus kurasi: {x}" for x in k["gagal"] if "cacat berat" not in x] + amb("naskah")
            + [f"penonton pergi di {x}" for x in k["berhenti"]], "audio": amb("audio"), "percobaan": k["percobaan"]}


def main():
    import audit
    if sys.argv[1] == "--uji":
        for rid in sys.argv[2].split(","):
            try:
                meta, vid = audit._rilis(rid); h = nilai(vid, meta)
                print("[uji]", rid, meta.get("topik"), "LULUS" if h["lulus"] else "gagal", json.dumps({k: h[k] for k in ("skor", "guna", "gagal", "temuan", "catatan")}, ensure_ascii=False)[:1500], flush=True)
            except Exception as e:  # noqa: BLE001
                print("[uji]", rid, "tidak bisa dinilai:", str(e)[:200], flush=True)
        return
    rid = sys.argv[1]; meta, vid = audit._rilis(rid)
    if not vid:
        sys.exit("video tidak ada di rilis")
    h = nilai(vid, meta); K = baca(); q = kunci(rid)
    n = 1 + max((k["percobaan"] for i, k in K.items() if kunci(i) == q), default=0)
    K[rid] = {"status": "lulus" if h.pop("lulus") else "ditahan" if n >= MAKS_PERCOBAAN else "revisi", "percobaan": n, "topik": meta.get("topik"),
              "waktu": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "naskah": meta.get("naskah"), "sinema3d": bool(meta.get("sinema3d")), **h}
    json.dump(K, open(F, "w"), ensure_ascii=False, indent=1); laporan(K)
    print("[kurasi]", rid, K[rid]["status"], json.dumps({k: K[rid][k] for k in ("percobaan", "skor", "guna", "gagal", "bidang")}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
