"""Belajar dari hasil: riwayat posting, bobot pilihan (topik, gaya hook, suara), dan skor dari insight Instagram.

python3 pipeline/belajar.py insight   : tarik insight reel yang sudah >= 48 jam, hitung skor, perbarui data/bobot.json + laporan
Pilihan: 70% eksploitasi (sampel Thompson dari skor rata-rata), 30% eksplorasi acak, supaya gaya baru tetap dicoba.

Skor satu reel (0-100, makin tinggi makin baik):
  35 x (1 - skip 3 detik) + 30 x min(1, rata-rata tonton / durasi) + 20 x min(1, (shares + saves) / reach x 20)
  + 15 x min(1, reach / median reach semua reel)
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
RIWAYAT = os.path.join(DATA, "riwayat.jsonl")
BOBOT = os.path.join(DATA, "bobot.json")
PLAYBOOK = os.path.join(DATA, "playbook.md")
EKSPLORASI = 0.3


def riwayat():
    if not os.path.exists(RIWAYAT):
        return []
    return [json.loads(x) for x in open(RIWAYAT) if x.strip()]


def tulis_riwayat(rows):
    os.makedirs(DATA, exist_ok=True)
    with open(RIWAYAT, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def tambah_riwayat(r):
    rows = [x for x in riwayat() if x["id"] != r["id"]] + [r]
    tulis_riwayat(rows)


def bobot():
    return json.load(open(BOBOT)) if os.path.exists(BOBOT) else {}


def pilih(dimensi, calon, rng=random):
    """Pilih satu calon. Belum ada data: acak. Ada data: Thompson (normal) dengan prior skor 50."""
    calon = list(calon)
    if not calon:
        raise ValueError("calon kosong: " + dimensi)
    import mode
    b = {} if mode.boom() else bobot().get(dimensi, {})  # aturan boom: pilihan tidak condong ke performa reel sendiri
    if rng.random() < EKSPLORASI or not b:
        return rng.choice(calon)

    def sampel(c):
        s = b.get(c, {}); n = s.get("n", 0); m = s.get("rata", 50.0)
        return rng.gauss((m * n + 50 * 2) / (n + 2), 25 / (n + 2) ** 0.5)
    return max(calon, key=sampel)


def playbook():
    import mode
    if mode.boom():  # patokan hanya dari akun lain (pemilik 27 Des 2026 19:09), bukan dari performa reel sendiri
        import patokan
        pola = os.path.join(DATA, "pola.md")
        return patokan.teks() + ("\n" + open(pola).read().strip()[:1200] if os.path.exists(pola) else "")
    out = open(PLAYBOOK).read().strip()[:1500] if os.path.exists(PLAYBOOK) else ""
    pj = os.path.join(DATA, "peers.json")
    dg = os.path.join(DATA, "diagnosa.json")
    if os.path.exists(dg):  # arahan aktif dari diagnosa penurunan views (otomatis, kedaluwarsa 7 hari)
        ar = json.load(open(dg)).get("arahan") or []
        if ar:
            out += "\nPerbaikan aktif dari diagnosa views terbaru (wajib diikuti):\n" + "\n".join(f"- {a}" for a in ar)
    pola = os.path.join(DATA, "pola.md")
    if os.path.exists(pola):  # pola viral dari bedah referensi (manual, tetap)
        out += "\n" + open(pola).read().strip()[:1200]
    au = os.path.join(DATA, "audit.json")
    if os.path.exists(au):  # skill ig-audit: reel valu.id sendiri yang meledak/sepi dibanding median akun
        a = json.load(open(au))
        if a.get("meledak"):
            out += "\nReel valu.id sendiri yang meledak (>= 3x median akun; ulangi polanya dengan topik baru):\n" + \
                "\n".join(f"- {r['kali']}x {r['topik']}: {r.get('hook') or ''}" for r in a["meledak"][:4])
        if a.get("sepi"):
            out += "\nReel valu.id yang sepi (<= 0,5x median; hindari pola pembukanya):\n" + \
                "\n".join(f"- {r['kali']}x {r['topik']}: {r.get('hook') or ''}" for r in a["sepi"][:3])
    if os.path.exists(pj):  # hook reel outlier (meledak dibanding median akunnya): tiru polanya, jangan salin
        top = json.load(open(pj)).get("reel", [])[:8]
        if top:
            out += "\nHook reel yang meledak jauh di atas rata-rata akunnya (tiru pola, jangan salin kata-katanya):\n" + \
                "\n".join(f"- {r['hook'][:100]}" for r in top)
    return out


def skor(ins, durasi, median_reach):
    reach = max(1, ins.get("reach") or 0)
    skip = ins.get("skip_rate")
    skip = 0.5 if skip is None else (skip / 100 if skip > 1 else skip)
    tonton = (ins.get("avg_watch_ms") or 0) / 1000
    simpan = ((ins.get("shares") or 0) + (ins.get("saved") or 0)) / reach
    return round(35 * (1 - skip) + 30 * min(1, tonton / max(1, durasi)) + 20 * min(1, simpan * 20)
                 + 15 * min(1, reach / max(1, median_reach)), 1)


def hitung_bobot(rows):
    nilai = [r for r in rows if r.get("skor") is not None]
    out = {}
    for dim, kunci in (("topik", "topik_dasar"), ("gaya", "gaya"), ("suara", "suara"), ("visual", "visual")):
        g = {}
        for r in nilai:
            g.setdefault(r.get(kunci), []).append(r["skor"])
        out[dim] = {k: {"n": len(v), "rata": round(statistics.mean(v), 1)} for k, v in g.items() if k}
    import rotasi  # kategori rotasi mingguan (skor performa per kategori ikut menentukan pilihan slot)
    g = {}
    for r in nilai:
        g.setdefault(rotasi.kategori_dari(r), []).append(r["skor"])
    out["kategori"] = {k: {"n": len(v), "rata": round(statistics.mean(v), 1)} for k, v in g.items()}
    return out


def laporan(rows, b):
    nilai = [r for r in rows if r.get("skor") is not None]
    L = ["# Laporan belajar valu_reels", "", f"Reel dinilai: {len(nilai)} dari {len(rows)} terbit.", ""]
    for dim in ("topik", "gaya", "suara", "visual"):
        L.append(f"## {dim}")
        for k, s in sorted(b.get(dim, {}).items(), key=lambda x: -x[1]["rata"]):
            L.append(f"- {k}: skor rata-rata {s['rata']} (n {s['n']})")
        L.append("")
    if nilai:
        L.append("## 5 reel terbaik")
        for r in sorted(nilai, key=lambda r: -r["skor"])[:5]:
            i = r.get("insight", {})
            L.append(f"- {r['id']} {r['topik']} ({r['gaya']}, {r['suara']}): skor {r['skor']}, reach {i.get('reach')}, "
                     f"skip {i.get('skip_rate')}, tonton {round((i.get('avg_watch_ms') or 0) / 1000, 1)} dtk")
        L.append("")
        L.append("## 5 reel terlemah")
        for r in sorted(nilai, key=lambda r: r["skor"])[:5]:
            L.append(f"- {r['id']} {r['topik']} ({r['gaya']}): skor {r['skor']}; kalimat pertama: {r.get('hook', '')}")
    return "\n".join(L) + "\n"


def playbook_baru(rows, b):
    """Catatan pendek untuk penulis naskah: hook terbaik dan terlemah (dipakai naskah.py sebagai konteks)."""
    nilai = sorted([r for r in rows if r.get("skor") is not None], key=lambda r: -r["skor"])
    if len(nilai) < 4:
        return ""
    top = [f"- \"{r.get('hook')}\" (skor {r['skor']})" for r in nilai[:3]]
    low = [f"- \"{r.get('hook')}\" (skor {r['skor']})" for r in nilai[-3:]]
    g = sorted(b.get("gaya", {}).items(), key=lambda x: -x[1]["rata"])
    return ("Kalimat pembuka yang paling berhasil (tiru polanya, jangan salin):\n" + "\n".join(top) +
            "\nKalimat pembuka yang paling lemah (hindari polanya):\n" + "\n".join(low) +
            (f"\nGaya hook terbaik sejauh ini: {g[0][0]}." if g else ""))


def insight():
    import ig
    rows = riwayat()
    sudah = [r for r in rows if r.get("media_id")]
    for r in sudah:
        if ig.umur_jam(r) >= 48 and (r.get("skor") is None or ig.umur_jam(r) <= 24 * 8):
            try:
                r["insight"] = ig.insight(r["media_id"])
            except Exception as e:  # noqa: BLE001
                print("insight gagal", r["id"], e)
    reach = [r["insight"]["reach"] for r in sudah if r.get("insight", {}).get("reach")]
    med = statistics.median(reach) if reach else 1
    for r in sudah:
        if r.get("insight"):
            r["skor"] = skor(r["insight"], r.get("durasi") or 30, med)
    tulis_riwayat(rows)
    b = hitung_bobot(rows)
    json.dump(b, open(BOBOT, "w"), ensure_ascii=False, indent=1)
    open(os.path.join(DATA, "laporan.md"), "w").write(laporan(rows, b))
    pb = playbook_baru(rows, b)
    if pb:
        open(PLAYBOOK, "w").write(pb + "\n")
    print(laporan(rows, b))


if __name__ == "__main__":
    if sys.argv[1:] == ["insight"]:
        insight()
    else:
        sys.exit(__doc__)
