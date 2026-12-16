"""Kirim cuplikan insight reel ke PostHog (permintaan pemilik 16 Des 2026: analisa penurunan views di PostHog).

Tiap cuplikan di data/snapshot.jsonl jadi satu event `reel_snapshot` (distinct_id = id reel), ditambah atribut dari
data/riwayat.jsonl (kategori, pola_hook, hook, jam terbit, hari). Yang sudah terkirim dicatat di data/posthog_terkirim.txt
(cap waktu `diambil` terakhir), jadi run pertama mengirim semua riwayat dan run berikutnya hanya cuplikan baru.

Kunci: POSTHOG_KEY / POSTHOG_API_KEY / POSTHOG_PROJECT_API_KEY (GitHub Secrets). Tanpa itu dipakai project token
proyek valu.id (token proyek PostHog memang publik, hanya bisa mengirim event, tidak bisa membaca data).
Gagal kirim tidak menggagalkan diagnosa.
"""
import datetime as dt
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SNAP = os.path.join(DATA, "snapshot.jsonl")
RIW = os.path.join(DATA, "riwayat.jsonl")
TANDA = os.path.join(DATA, "posthog_terkirim.txt")
TOKEN_PROYEK = "phc_mQozAAX4uB2jhbQrc4kNpLGrRopekShT7keYei3rB7HY"  # proyek PostHog "Default project" (id 822540), token publik
HOST = os.environ.get("POSTHOG_HOST", "https://us.i.posthog.com").rstrip("/")


def _kunci():
    for k in ("POSTHOG_KEY", "POSTHOG_API_KEY", "POSTHOG_PROJECT_API_KEY", "POSTHOG_TOKEN"):
        v = os.environ.get(k, "")
        if v.startswith("phc_"):
            return v
    return TOKEN_PROYEK


def _riwayat():
    out = {}
    for l in open(RIW):
        if l.strip():
            r = json.loads(l); out[r["id"]] = r
    return out


def event(s, r):
    terbit = r.get("terbit")
    p = {k: v for k, v in s.items() if k not in ("diambil",)}
    reach = s.get("reach") or 0; dur = s.get("durasi") or r.get("durasi") or 0
    p.update({
        "kategori": r.get("kategori"), "pola_hook": r.get("pola_hook"), "hook": r.get("hook"), "kode": r.get("kode"),
        "pengisi": bool(r.get("pengisi")), "terbit": terbit,
        "hari": dt.datetime.fromisoformat(terbit).astimezone(dt.timezone(dt.timedelta(hours=7))).strftime("%a") if terbit else None,
        "porsi_ditonton": round(s["avg_watch_ms"] / 1000 / dur, 3) if s.get("avg_watch_ms") and dur else None,
        "simpan_bagikan_per_reach": round(((s.get("saved") or 0) + (s.get("shares") or 0)) / reach, 4) if reach else None,
        "bagikan_per_reach": round((s.get("shares") or 0) / reach, 4) if reach else None,
        "suka_per_reach": round((s.get("likes") or 0) / reach, 4) if reach else None,
        "$process_person_profile": False,
    })
    return {"event": "reel_snapshot", "distinct_id": s["id"], "timestamp": s["diambil"], "properties": p}


def kirim():
    if not os.path.exists(SNAP):
        return 0
    akhir = open(TANDA).read().strip() if os.path.exists(TANDA) else ""
    riw = _riwayat()
    snaps = [json.loads(l) for l in open(SNAP) if l.strip()]
    baru = sorted((s for s in snaps if s.get("diambil", "") > akhir and s.get("id")), key=lambda s: s["diambil"])
    if not baru:
        print("[posthog] tidak ada cuplikan baru"); return 0
    key = _kunci(); n = 0
    for i in range(0, len(baru), 200):
        bag = baru[i:i + 200]
        body = json.dumps({"api_key": key, "batch": [event(s, riw.get(s["id"], {})) for s in bag]}).encode()
        req = urllib.request.Request(HOST + "/batch/", data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status >= 300:
                raise RuntimeError(f"PostHog {resp.status}")
        n += len(bag)
        open(TANDA, "w").write(max(s["diambil"] for s in bag) + "\n")
    print(f"[posthog] terkirim {n} cuplikan")
    return n


if __name__ == "__main__":
    try:
        kirim()
    except Exception as e:  # noqa: BLE001
        print("[posthog] gagal:", str(e)[:200])
