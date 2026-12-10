"""Diagnosa penurunan views (arahan pemilik 10 Des 2026): bila views reel turun, cari akar masalahnya, catat yang baik dan
buruk, lalu langsung terapkan perbaikan ke produksi berikutnya.

Jalan tiap 3 jam (workflow `diagnosa`, dipicu detak):
1. Ambil insight semua reel yang terbit (data/riwayat.jsonl) dan simpan cuplikan per umur di data/snapshot.jsonl.
2. Bandingkan tiap reel dengan reel lain pada UMUR YANG SAMA (views dan reach diinterpolasi dari cuplikan), supaya reel
   2 jam tidak dibandingkan dengan reel 2 hari.
3. Reel dianggap turun bila views < 60% median pembanding (minimal 2 pembanding, umur >= 3 jam).
4. Akar masalah, urut dari corong penonton:
   - hook      : skip 3 detik pertama lebih tinggi dari median + 8 poin
   - retensi   : rata-rata ditonton (porsi durasi) lebih rendah dari median - 8 poin
   - nilai     : simpan + bagikan per reach < setengah median
   - distribusi: tiga di atas normal tapi reach rendah (topik, judul/cover, jam, atau fluktuasi algoritma)
5. Tindakan otomatis ditulis ke data/diagnosa.json (dibaca naskah.py dan produksi.py) dan data/diagnosa.md (laporan):
   hook  -> kalimat pertama lebih pendek + arahan pembuka; retensi -> kalimat lebih pendek + arahan tempo;
   nilai -> arahan takeaway praktis; distribusi -> topik dijeda 7 hari.
   Arahan kedaluwarsa sendiri setelah 7 hari tanpa kasus baru, jadi tidak menumpuk.

python3 pipeline/diagnosa.py           (butuh IG_TOKEN)
python3 pipeline/diagnosa.py --lokal   (hanya analisa ulang data/snapshot.jsonl, tanpa API)
"""
import datetime as dt
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
DATA = os.path.join(ROOT, "data")
SNAP = os.path.join(DATA, "snapshot.jsonl")
OUT_JSON = os.path.join(DATA, "diagnosa.json")
OUT_MD = os.path.join(DATA, "diagnosa.md")

AMBANG_TURUN = 0.6
UMUR_MIN = 3.0
UMUR_MAKS = 24 * 14


def _now():
    return dt.datetime.now(dt.timezone.utc)


def riwayat_terbit():
    out = []
    for x in open(os.path.join(DATA, "riwayat.jsonl")):
        if x.strip():
            r = json.loads(x)
            if r.get("media_id") and str(r.get("status", "")).startswith("terbit"):
                out.append(r)
    return out


def ambil():
    import ig
    now = _now(); baru = []
    for r in riwayat_terbit():
        try:
            terbit = dt.datetime.fromisoformat(r["terbit"]) if r.get("terbit") else None
        except ValueError:
            terbit = None
        if terbit is None:
            continue
        umur = (now - terbit).total_seconds() / 3600
        if umur > UMUR_MAKS:
            continue
        try:
            ins = ig.insight(r["media_id"])
        except Exception as e:  # noqa: BLE001  (reel dihapus pemilik, dsb.)
            print("lewat", r.get("id"), str(e)[:120]); continue
        if ins.get("views") is None and ins.get("reach") is None:
            continue
        baru.append({"id": r["id"], "media_id": r["media_id"], "topik": r.get("topik_dasar") or r.get("topik"), "visual": r.get("visual"),
                     "gaya": r.get("gaya"), "suara": r.get("suara"), "durasi": r.get("durasi"), "jam": terbit.astimezone(dt.timezone(dt.timedelta(hours=7))).hour,
                     "umur": round(umur, 2), **ins})
    with open(SNAP, "a") as f:
        for s in baru:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
    print(f"cuplikan baru: {len(baru)}")


def _snap():
    rows = [json.loads(x) for x in open(SNAP)] if os.path.exists(SNAP) else []
    per = {}
    for s in rows:
        per.setdefault(s["id"], []).append(s)
    for v in per.values():
        v.sort(key=lambda s: s["umur"])
    return per


def _pada_umur(seri, umur, k="views"):
    """Nilai metrik pada umur tertentu (interpolasi linear antar cuplikan; tidak mengekstrapolasi jauh ke depan)."""
    pts = [(s["umur"], s.get(k)) for s in seri if s.get(k) is not None]
    if not pts or umur > pts[-1][0] * 1.25 or umur < pts[0][0] * 0.5:
        return None
    if umur <= pts[0][0]:
        return pts[0][1] * umur / pts[0][0]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u0 <= umur <= u1:
            return v0 + (v1 - v0) * (umur - u0) / max(1e-6, u1 - u0)
    return pts[-1][1]


def _rasio(s):
    reach = max(1, s.get("reach") or 0)
    skip = s.get("skip_rate")
    skip = None if skip is None else (skip / 100 if skip > 1 else skip)
    watch = (s.get("avg_watch_ms") or 0) / 1000 / max(1, s.get("durasi") or 30)
    simpan = ((s.get("saved") or 0) + (s.get("shares") or 0)) / reach
    return {"skip": skip, "watch": min(1.5, watch), "simpan": simpan}


def _med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def analisa():
    per = _snap()
    akhir = {i: s[-1] for i, s in per.items()}
    hasil = []
    for i, seri in per.items():
        s = akhir[i]
        if s["umur"] < UMUR_MIN:
            continue
        lain = [j for j in per if j != i]
        pemb = [v for v in (_pada_umur(per[j], s["umur"]) for j in lain) if v is not None]
        med_v = _med(pemb)
        r = _rasio(s)
        rl = [_rasio(akhir[j]) for j in lain]
        m = {k: _med([x[k] for x in rl]) for k in ("skip", "watch", "simpan")}
        sebab, baik = [], []
        if r["skip"] is not None and m["skip"] is not None:
            (sebab if r["skip"] > m["skip"] + 0.08 else baik if r["skip"] < m["skip"] - 0.08 else []).append(
                ("hook", f"skip 3 detik {r['skip']:.0%} vs median {m['skip']:.0%}"))
        if m["watch"] is not None:
            (sebab if r["watch"] < m["watch"] - 0.08 else baik if r["watch"] > m["watch"] + 0.08 else []).append(
                ("retensi", f"ditonton {r['watch']:.0%} durasi vs median {m['watch']:.0%}"))
        if m["simpan"]:
            (sebab if r["simpan"] < 0.5 * m["simpan"] else baik if r["simpan"] > 1.5 * m["simpan"] else []).append(
                ("nilai", f"simpan+bagikan {r['simpan']:.1%} reach vs median {m['simpan']:.1%}"))
        turun = bool(med_v and len(pemb) >= 2 and (s.get("views") or 0) < AMBANG_TURUN * med_v)
        if turun and not sebab:
            sebab.append(("distribusi", f"hook, retensi, dan nilai normal tapi views rendah: topik {s.get('topik')}, jam {s.get('jam')}:00, judul/cover"))
        hasil.append({"id": i, "topik": s.get("topik"), "visual": s.get("visual"), "umur": s["umur"], "views": s.get("views"),
                      "reach": s.get("reach"), "median_pembanding": round(med_v) if med_v else None, "n_pembanding": len(pemb), "turun": turun,
                      "sebab": sebab, "baik": baik, **{k: round(v, 3) if v is not None else None for k, v in r.items()}})
    hasil.sort(key=lambda h: h["id"])
    return hasil


ARAHAN = {
    "hook": "Pembuka sering dilewati: kalimat pertama lebih pendek, langsung masalah penonton + angka di detik pertama, tokoh muncul sejak frame pertama, hindari salam atau basa-basi.",
    "retensi": "Penonton pergi di tengah: kalimat lebih pendek dan bertempo, sebut di kalimat 2 apa yang akan terjawab di akhir (open loop), tiap adegan membawa satu hal baru (angka, reaksi tokoh, atau balikan), tanpa pengulangan.",
    "nilai": "Jarang disimpan/dibagikan: akhiri dengan langkah praktis yang bisa langsung dicoba dan rumus singkat yang layak disimpan.",
    "distribusi": "Reach rendah walau isi bertahan: ganti sudut topik dan judul cover yang lebih dekat dengan masalah sehari-hari.",
}


def tindakan(hasil):
    lama = json.load(open(OUT_JSON)) if os.path.exists(OUT_JSON) else {}
    now = _now(); kasus = lama.get("kasus", {})
    for h in hasil:
        if h["turun"] or len(h["sebab"]) >= 2:  # turun views, atau dua akar masalah sekaligus walau views belum turun
            for k, _ in h["sebab"]:
                kasus.setdefault(k, {})
                kasus[k][h["id"]] = now.isoformat(timespec="seconds")
    # kasus kedaluwarsa setelah 7 hari
    batas = now - dt.timedelta(days=7)
    kasus = {k: {i: t for i, t in v.items() if dt.datetime.fromisoformat(t) >= batas} for k, v in kasus.items()}
    kasus = {k: v for k, v in kasus.items() if v}
    hindari = sorted({h["topik"] for h in hasil if h["turun"] and any(k == "distribusi" for k, _ in h["sebab"]) and h["topik"]
                      and h["topik"] != "harga_wajar"})  # harga wajar tetap jadwal pemilik (Sen/Rab/Jum)
    tj = {
        "diperbarui": now.isoformat(timespec="seconds"),
        "kasus": kasus,
        "kalimat1_maks_kata": 6 if "hook" in kasus else 8,
        "kalimat_maks_kata": 10 if "retensi" in kasus else 12,
        "arahan": [ARAHAN[k] for k in ("hook", "retensi", "nilai", "distribusi") if k in kasus],
        "hindari_topik": {t: (now + dt.timedelta(days=7)).date().isoformat() for t in hindari} | {
            t: d for t, d in lama.get("hindari_topik", {}).items() if d >= now.date().isoformat() and t not in hindari},
    }
    json.dump(tj, open(OUT_JSON, "w"), ensure_ascii=False, indent=1)
    return tj


def laporan(hasil, tj):
    L = [f"# Diagnosa views ({dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y-%m-%d %H:%M')} WIB)", "",
         "Pembanding = reel lain pada umur yang sama. Turun = views < 60% median pembanding.", "",
         "| Reel | Topik | Umur (jam) | Views | Median pembanding | Skip 3 dtk | Ditonton | Simpan+bagikan | Status |", "|---|---|---|---|---|---|---|---|---|"]
    for h in hasil:
        st = "TURUN" if h["turun"] else "normal"
        L.append(f"| {h['id']} | {h['topik']} | {h['umur']:.0f} | {h['views']} | {h['median_pembanding'] or '-'} ({h['n_pembanding']}) | "
                 f"{'-' if h['skip'] is None else f'{h['skip']:.0%}'} | {h['watch']:.0%} | {h['simpan']:.1%} | {st} |")
    L += ["", "## Akar masalah dan hal baik per reel"]
    for h in hasil:
        if h["sebab"] or h["baik"]:
            L.append(f"- {h['id']} ({h['topik']}): " + "; ".join([f"BURUK {k}: {t}" for k, t in h["sebab"]] + [f"BAIK {k}: {t}" for k, t in h["baik"]]))
    L += ["", "## Tindakan aktif (otomatis, kedaluwarsa 7 hari)",
          f"- Kalimat pertama maks {tj['kalimat1_maks_kata']} kata; kalimat lain maks {tj['kalimat_maks_kata']} kata."]
    L += [f"- {a}" for a in tj["arahan"]]
    if tj["hindari_topik"]:
        L.append("- Topik dijeda: " + ", ".join(f"{t} (sampai {d})" for t, d in tj["hindari_topik"].items()))
    open(OUT_MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    if "--lokal" not in sys.argv:
        ambil()
    h = analisa()
    laporan(h, tindakan(h))


if __name__ == "__main__":
    main()
