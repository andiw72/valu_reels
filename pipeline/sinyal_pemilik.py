#!/usr/bin/env python3
"""Sinyal kurasi pemilik (pemilik 21 Des 2026 20:02): reel yang diarsip/dihapus dan balasan komentar akun yang dihapus pemilik
artinya "menurut pemilik kurang". Bukan galat: pipeline tidak boleh bingung, mencoba ulang, atau memposting ulang.

- Reel: media_id di riwayat yang tidak lagi ada di daftar media IG (diarsip atau dihapus). Dicek hanya untuk reel yang lebih baru
  dari media tertua yang terbaca, dan baru dianggap hilang setelah 2 pengecekan berturut-turut (cegah salah baca sesaat).
  Efek: aturan._baris memberi views 0 (contoh terburuk untuk belajar gaya, durasi, variasi); audit menandainya; topik + visual
  yang sama tidak diulang dalam 21 hari (topik.buat membaca terlarang()).
- Balasan komentar: reply_id di data/komentar.jsonl (14 hari) yang sudah tidak ada. Efek: contoh balasan yang dihapus masuk prompt
  komentar.minta sebagai "jangan ditiru".
Hasil: data/sinyal_pemilik.json. Dijalankan di workflow komentar sebelum membalas.
"""
import collections, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(os.path.dirname(HERE), "data")
sys.path.insert(0, HERE)
F = os.path.join(DATA, "sinyal_pemilik.json")


def muat():
    try:
        return json.load(open(F))
    except (OSError, ValueError):
        return {"arsip": {}, "curiga": {}, "balasan_dihapus": []}


def arsip():
    """id reel (riwayat) yang diarsip/dihapus pemilik."""
    return set(muat().get("arsip", {}))


def terlarang(hari=21):
    """(topik_dasar, visual) dari reel arsip dalam `hari` hari terakhir: jangan diulang dengan kombinasi yang sama."""
    s = muat(); out = set()
    batas = (dt.date.today() - dt.timedelta(days=hari)).isoformat()
    for rid, v in s.get("arsip", {}).items():
        if str(v.get("tanggal", "")) >= batas:
            out.add((v.get("topik"), v.get("visual")))
    return out


def visual_kurang(hari=14, ambang=2, porsi=0.75):
    """Gaya visual yang berulang diarsip pemilik (riset harian 23 Des 2026: dua reel blueprint diarsip 22 Des).
    Dijeda bila dalam `hari` hari terakhir >= `ambang` reel bergaya itu diarsip DAN arsip >= `porsi` dari reel bergaya itu yang terbit.
    Satu arsip saja tidak cukup (bisa soal topik); kasta diatur lewat kuota rotasi, bukan di sini."""
    s = muat(); batas = (dt.date.today() - dt.timedelta(days=hari)).isoformat()
    ars = collections.Counter(v.get("visual") for v in s.get("arsip", {}).values()
                              if v.get("visual") and str(v.get("tanggal", "")) >= batas)
    per_id = {}  # riwayat bisa memuat baris ganda per reel
    try:
        for l in open(os.path.join(os.path.dirname(F), "riwayat.jsonl")):
            r = json.loads(l)
            if r.get("media_id") and str(r.get("tanggal", "")) >= batas:
                per_id[r["id"]] = (r.get("pembawaan") or {}).get("visual")
    except (OSError, ValueError):
        pass
    terbit = collections.Counter(per_id.values())
    return {v for v, n in ars.items() if v != "kasta" and n >= ambang and n >= porsi * max(n, terbit.get(v, 0))}


def contoh_buruk(n=5):
    return [x.get("balasan") for x in muat().get("balasan_dihapus", [])[-n:] if x.get("balasan")]


def _semua_media(ig):
    uid = ig.akun()["user_id"]; out, url = [], f"{uid}/media"; p = {"fields": "id,timestamp", "limit": 50}
    for _ in range(4):
        d = ig._req("GET", url, p); out += d.get("data", [])
        nxt = (d.get("paging") or {}).get("cursors", {}).get("after")
        if not nxt or not d.get("data"):
            break
        p = {**p, "after": nxt}
    return out


def periksa(dry=False):
    import ig
    s = muat(); s.setdefault("arsip", {}); s.setdefault("curiga", {}); s.setdefault("balasan_dihapus", [])
    media = _semua_media(ig)
    if not media:
        print("[sinyal] daftar media kosong, lewati"); return s
    ada = {m["id"] for m in media}; tertua = min(m["timestamp"] for m in media).replace("+0000", "+00:00")
    riw = [json.loads(x) for x in open(os.path.join(DATA, "riwayat.jsonl")) if x.strip()]
    for r in riw:
        mid = r.get("media_id")
        if not mid or not str(r.get("status", "")).startswith("terbit") or r["id"] in s["arsip"] or not r.get("terbit"):
            continue
        if r["terbit"] < tertua:
            continue
        if mid in ada:
            s["curiga"].pop(r["id"], None); continue
        s["curiga"][r["id"]] = s["curiga"].get(r["id"], 0) + 1
        if s["curiga"][r["id"]] >= 2:
            s["arsip"][r["id"]] = {"tanggal": dt.date.today().isoformat(), "topik": r.get("topik_dasar") or r.get("topik"),
                                   "visual": (r.get("pembawaan") or {}).get("visual"), "kategori": r.get("kategori"), "media_id": mid}
            s["curiga"].pop(r["id"], None)
            print("[sinyal] reel diarsip/dihapus pemilik:", r["id"], r.get("topik"))
    # balasan akun yang dihapus pemilik
    log = os.path.join(DATA, "komentar.jsonl"); sudah = {x.get("reply_id") for x in s["balasan_dihapus"]}
    batas = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=14)).isoformat()
    if os.path.exists(log):
        for x in open(log):
            if not x.strip():
                continue
            r = json.loads(x)
            rid = r.get("reply_id")
            if not rid or rid in sudah or str(r.get("waktu", "")) < batas:
                continue
            try:
                ig._req("GET", rid, {"fields": "id"})
            except RuntimeError as e:
                if "HTTP 400" in str(e) or "HTTP 404" in str(e):  # objek tidak ada lagi
                    s["balasan_dihapus"].append({"reply_id": rid, "komentar": r.get("komentar"), "balasan": r.get("balasan"),
                                                 "media": r.get("media"), "tanggal": dt.date.today().isoformat()})
                    print("[sinyal] balasan dihapus pemilik:", (r.get("balasan") or "")[:80])
    s["balasan_dihapus"] = s["balasan_dihapus"][-50:]
    if not dry:
        json.dump(s, open(F, "w"), ensure_ascii=False, indent=1)
    return s


if __name__ == "__main__":
    periksa(dry="--dry" in sys.argv)
