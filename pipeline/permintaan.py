"""Antrean permintaan emiten dari komentar Instagram (keputusan pemilik 11 Des 2026).

Alur:
1. `komentar.py` mendeteksi kode emiten di komentar (mis. "Coba AADI") lewat `deteksi()`, lalu `catat()`:
   - data model lengkap (topik.calon_wajar) -> status "antre"; balasan bot boleh bilang masuk antrean slot harga wajar berikutnya.
   - kode ada di data tapi tidak bisa dihitung (mis. laporan dalam dolar, data belum lengkap) -> status "tidak_bisa"; balasan jujur.
2. `produksi.pilih` untuk slot harga wajar memakai `berikut()` (skor tertinggi: jumlah peminta + like komentar + umur antrean),
   maksimal JATAH slot harga wajar per minggu dari antrean (sisanya pilihan sistem). Antrean valid > KILAT kode: slot pengisi rotasi
   dipakai "bedah kilat" 3 emiten sekaligus (`kilat()`, topik.bedah_kilat). Keputusan pemilik 11 Des 2026 malam.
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
    # laporan dolar AS kini bisa dihitung (model valu.id sudah dikonversi ke rupiah, 13 Des 2026)
    try:
        rn = float(d.get("rn") or 0)
    except (TypeError, ValueError):
        rn = 0
    if 0 < rn <= 3:
        return "kemampuan laba normalnya terlalu kecil, hitungan model tidak bermakna untuk saat ini"
    return "data modelnya belum lengkap untuk dihitung"


ULANG_HARI = 90  # emiten yang sudah tayang tidak dibahas lagi selama ini (28 Des 2026: AADI hampir terulang setelah 2 minggu)


def sudah_tayang(riw=None, tgl=None, hari=ULANG_HARI):
    """{kode: id reel} emiten yang tayang dalam `hari` terakhir, termasuk bedah berpasangan dan kilat."""
    if riw is None:
        with open(os.path.join(ROOT, "data", "riwayat.jsonl")) as f:
            riw = [json.loads(x) for x in f if x.strip()]
    batas = ((tgl or dt.date.today()) - dt.timedelta(days=hari)).isoformat(); out = {}
    for r in riw:
        if str(r.get("status", "")).startswith("terbit") and str(r.get("tanggal") or r.get("id", ""))[:10] >= batas:
            for k in [r.get("kode")] + list(r.get("kode_list") or []):
                if k:
                    out[k] = r["id"]
    return out


JATAH = 2   # maks slot harga wajar per minggu dari antrean
KILAT = 6   # antrean valid lebih dari ini: bedah kilat 3 emiten di slot pengisi


def catat(kode, username, comment_id, media, valid, db, suka=0):
    """Tambah ke antrean (atau tandai tidak bisa). Kembalikan dict status untuk konteks balasan bot."""
    rows = semua()
    if any(r["comment_id"] == comment_id and r["kode"] == kode for r in rows):
        r = next(r for r in rows if r["comment_id"] == comment_id and r["kode"] == kode)
    else:
        r = {"kode": kode, "username": username, "comment_id": comment_id, "media": media,
             "waktu": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "status": "antre" if kode in valid else "tidak_bisa", "suka": int(suka or 0)}
        reel = sudah_tayang().get(kode)
        if reel and kode in valid:  # sudah ada reelnya: jangan dijanjikan masuk antrean lagi
            r.update(status="dibahas", reel=reel)
        if kode not in valid:
            r["alasan"] = alasan_tidak_bisa(db.get(kode, {}))
        rows.append(r); tulis(rows)
    if r["status"] == "antre":
        return {"kode": kode, "status": "masuk antrean, dihitung di salah satu slot harga wajar berikutnya (urutan antrean ditentukan jumlah peminta); jangan janji tanggal pasti"}
    if r["status"] == "dibahas":
        return {"kode": kode, "status": "sudah pernah dibahas di reel harga wajar sebelumnya"}
    return {"kode": kode, "status": f"belum bisa dihitung: {r.get('alasan', '')}. Ajak usul emiten lain; jangan bilang masuk antrean"}


def peringkat(valid, hindari=(), now=None):
    """[(skor, kode)] antrean valid, skor tertinggi dulu. Skor = peminta unik x 10 + like komentar x 2 + umur antrean 1/hari (maks 20)."""
    now = now or dt.datetime.now(dt.timezone.utc); g = {}
    for r in semua():
        if r["status"] != "antre" or r["kode"] not in valid or r["kode"] in hindari:
            continue
        x = g.setdefault(r["kode"], {"orang": set(), "suka": 0, "awal": r["waktu"]})
        x["orang"].add(r.get("username") or r["comment_id"]); x["suka"] += int(r.get("suka") or 0); x["awal"] = min(x["awal"], r["waktu"])
    out = []
    for k, x in g.items():
        umur = (now - dt.datetime.fromisoformat(x["awal"])).total_seconds() / 86400
        out.append((round(len(x["orang"]) * 10 + x["suka"] * 2 + min(20.0, umur), 1), k))
    return sorted(out, key=lambda t: (-t[0], t[1]))


def berikut(valid, hindari=()):
    """Kode antrean dengan skor tertinggi yang datanya valid dan tidak baru dibahas. None bila kosong."""
    p = peringkat(valid, hindari)
    return p[0][1] if p else None


def kilat(valid, hindari=(), n=3):
    """n kode teratas untuk bedah kilat bila antrean valid lebih dari KILAT; selain itu []."""
    p = peringkat(valid, hindari)
    return [k for _, k in p[:n]] if len(p) > KILAT else []


def terpakai_minggu_ini(riw, tgl):
    """Jumlah reel harga wajar minggu ini yang berasal dari antrean."""
    a = tgl - dt.timedelta(days=tgl.weekday())
    return sum(1 for r in riw if r.get("dari_permintaan") and r.get("topik_dasar") == "harga_wajar" and r.get("tanggal")
               and a <= dt.date.fromisoformat(r["tanggal"]) < a + dt.timedelta(days=7))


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
