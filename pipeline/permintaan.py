"""Antrean permintaan emiten dari komentar Instagram (keputusan pemilik 11 Des 2026).

Alur:
1. `komentar.py` mendeteksi kode emiten di komentar (mis. "Coba AADI") lewat `deteksi()`, lalu `catat()`:
   - data model lengkap (topik.calon_wajar) -> status "antre"; balasan bot boleh bilang masuk antrean slot harga wajar berikutnya.
   - kode ada di data tapi tidak bisa dihitung (mis. laporan dalam dolar, data belum lengkap) -> status "tidak_bisa"; balasan jujur.
2. `produksi.pilih` untuk slot harga wajar memakai `berikut()` (antrean tertua yang masih valid) sebelum pilihan acak.
3. Caption reel memberi kredit peminta; setelah reel terbit di IG, `terbit.py` memanggil `selesai()` yang membalas komentar
   peminta bahwa hitungannya sudah tayang dan menandai "dibahas".
Balasan tertunda (`balas_tertunda`) dikirim oleh `komentar.py` di run berikutnya (mis. koreksi janji lama).
"""
import datetime as dt
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, "data", "permintaan.jsonl")


def semua():
    if not os.path.exists(FILE):
        return []
    return [json.loads(x) for x in open(FILE) if x.strip()]


def tulis(rows):
    os.makedirs(os.path.dirname(FILE), exist_ok=True)
    with open(FILE, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def deteksi(teks, kode_ada):
    """Kode emiten (4 huruf) yang disebut di komentar dan ada di data model."""
    return [k for k in dict.fromkeys(w.upper() for w in re.findall(r"(?<![A-Za-z$])[A-Za-z]{4}(?![A-Za-z])", teks or "")) if k in kode_ada]


def alasan_tidak_bisa(d):
    if (d.get("cur") or "IDR") != "IDR":
        return "laporan keuangannya dalam mata uang asing, belum bisa dihitung dengan format kami"
    return "data modelnya belum lengkap untuk dihitung"


def catat(kode, username, comment_id, media, valid, db):
    """Tambah ke antrean (atau tandai tidak bisa). Kembalikan dict status untuk konteks balasan bot."""
    rows = semua()
    if any(r["comment_id"] == comment_id and r["kode"] == kode for r in rows):
        r = next(r for r in rows if r["comment_id"] == comment_id and r["kode"] == kode)
    else:
        r = {"kode": kode, "username": username, "comment_id": comment_id, "media": media,
             "waktu": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "status": "antre" if kode in valid else "tidak_bisa"}
        if kode not in valid:
            r["alasan"] = alasan_tidak_bisa(db.get(kode, {}))
        rows.append(r); tulis(rows)
    if r["status"] == "antre":
        return {"kode": kode, "status": "masuk antrean, dihitung di slot harga wajar berikutnya (Senin, Rabu, atau Jumat siang); jangan janji tanggal pasti"}
    if r["status"] == "dibahas":
        return {"kode": kode, "status": "sudah pernah dibahas di reel harga wajar sebelumnya"}
    return {"kode": kode, "status": f"belum bisa dihitung: {r.get('alasan', '')}. Ajak usul emiten lain; jangan bilang masuk antrean"}


def berikut(valid, hindari=()):
    """Kode antrean tertua yang datanya valid dan tidak baru dibahas. None bila kosong."""
    for r in sorted(semua(), key=lambda x: x["waktu"]):
        if r["status"] == "antre" and r["kode"] in valid and r["kode"] not in hindari:
            return r["kode"]
    return None


def peminta(kode):
    return list(dict.fromkeys(r["username"] for r in semua() if r["kode"] == kode and r["status"] == "antre" and r.get("username")))


def selesai(kode, rid, kirim=None):
    """Tandai permintaan kode ini sudah dibahas di reel rid; balas komentar peminta (kirim(comment_id, pesan))."""
    rows = semua(); n = 0
    for r in rows:
        if r["kode"] == kode and r["status"] == "antre":
            r.update(status="dibahas", reel=rid, selesai=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
            if kirim:
                try:
                    r["reply_id"] = kirim(r["comment_id"], f"Hitungan harga wajar {kode} sudah tayang di reel terbaru kami, makasih requestnya! 🙌")
                except Exception as e:  # noqa: BLE001
                    r["balas_gagal"] = str(e)[:200]
            n += 1
    if n:
        tulis(rows)
    return n


def tertunda():
    return [r for r in semua() if r.get("balas_tertunda")]


def tandai_terkirim(comment_id, reply_id):
    rows = semua()
    for r in rows:
        if r["comment_id"] == comment_id and r.get("balas_tertunda"):
            r["balasan_koreksi"] = r.pop("balas_tertunda"); r["reply_koreksi_id"] = reply_id
    tulis(rows)
