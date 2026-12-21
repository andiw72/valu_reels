#!/usr/bin/env python3
"""Audit ideal reel yang sudah tayang (pemilik 20 Des 2026 23:12).

Bukan audit risiko, tapi audit IDEAL dari sisi penonton: apa yang membuat orang berhenti menggulir, paham, menonton sampai habis,
dan membagikan. Tiap reel terbit (berumur >= 12 jam) diaudit sekali lalu keputusannya langsung dipasang.

Tujuh dimensi (skor 1-5, temuan konkret, saran):
  1. pembawaan  kecocokan suara, musik, efek suara, dan visual dengan isi dan nada
  2. materi     daging (fakta berlawanan intuisi + mekanisme), akurat terhadap FAKTA, bukan normatif
  3. variasi    (deterministik, lintas reel) nilai yang terlalu sering dipakai / berulang berturut-turut
  4. tampilan   cacat visual: teks tumpang tindih/terpotong, kontras rendah, keluar area aman, frame kosong
  5. kalimat    kalimat membingungkan, terlalu padat, istilah tanpa penjelasan, rujukan kabur
  6. alur       hook-taruhan, belokan, puncak, penutup menjawab hook; narasi mengikuti layar; tidak acak
  7. qc         (deterministik) apakah ambang QC (loudness, kejelasan ASR, durasi) berhubungan dengan hasil penonton
  + hook       3 detik pertama sanggup menghentikan jempol

Keputusan otomatis (data/audit_keputusan.json, dibaca pipeline):
  - pelajaran: aturan naskah yang muncul dari temuan >= 2 reel -> masuk prompt naskah (produksi, lewat pelajaran()).
  - larang: nilai variasi yang dipakai > 45% di 14 reel terakhir, atau gaya visual dengan cacat tampilan berat di >= 2 reel
            -> dijeda dari pilihan (variasi._larang) sampai audit berikutnya.
  - prioritas: dimensi dengan skor rata-rata terendah dan yang paling berkorelasi dengan views -> backlog riset harian (data/audit.md).
Perubahan kode/template (mis. memperbaiki cacat tampilan) dikerjakan riset harian dari data/audit.md.

python3 pipeline/audit.py [--maks N] [--ulang]
"""
import collections, json, os, re, statistics, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(os.path.dirname(HERE), "data")
sys.path.insert(0, HERE)
REPO = os.environ.get("GITHUB_REPOSITORY", "andiw72/valu_reels")
F_HASIL = os.path.join(DATA, "audit_reel.jsonl"); F_KEP = os.path.join(DATA, "audit_keputusan.json"); F_MD = os.path.join(DATA, "audit.md")
DIM = ["hook", "pembawaan", "materi", "tampilan", "kalimat", "alur"]
DIM_VAR = ["struktur", "pemicu", "pembuka", "penutup", "nada", "tempo", "musik", "aksen", "belokan", "caption"]

RUBRIK = """Kamu auditor kreatif Reels keuangan @valu.id (faceless, bahasa Indonesia, penonton sudah paham dasar investasi).
Audit IDEAL dari sisi penonton: apa yang membuat orang berhenti menggulir, paham dalam sekali tonton, menonton sampai habis, dan
membagikan. Jangan audit risiko/kepatuhan. Nilai 1-5 tiap dimensi (5 = ideal), temuan harus konkret dan merujuk kalimat/adegan nyata.

Dimensi:
- hook: 3 detik pertama (kalimat 1 + frame pertama) menghentikan jempol? ada taruhan/rasa penasaran yang jelas?
- pembawaan: suara (nada, tempo), musik, efek suara, dan gaya visual cocok dengan isi dan nada? ada yang bertabrakan?
- materi: ada fakta berlawanan intuisi + mekanismenya? akurat terhadap FAKTA? bukan nasihat normatif?
- tampilan: dari lembar frame: teks tumpang tindih/terpotong, kontras rendah, elemen keluar area aman, frame kosong/membosankan, terlalu ramai?
- kalimat: kalimat yang membingungkan, terlalu padat angka, istilah tanpa penjelasan, rujukan kabur ("ini", "itu" tanpa jelas).
- alur: hook -> taruhan -> belokan -> puncak -> penutup yang menjawab hook; narasi mengikuti layar; tidak lompat/acak.

Kembalikan JSON:
{"skor": {"hook": n, "pembawaan": n, "materi": n, "tampilan": n, "kalimat": n, "alur": n},
 "temuan": {"<dimensi>": ["..."]},           // maks 2 per dimensi, hanya bila skor < 5
 "cacat_tampilan_berat": true/false,          // teks terpotong/tumpang tindih yang mengganggu baca
 "kalimat_bermasalah": ["kalimat asli", ...], // maks 3
 "aturan": [{"bidang": "naskah|visual|audio", "teks": "aturan umum singkat untuk reel berikutnya"}]  // maks 2, berlaku umum
}
Bila data pembawaan/efek suara kosong (reel lama), jangan menilai rendah karena datanya kosong; nilai dari yang terlihat saja."""


def _gh(path, raw=False):
    a = ["gh", "api", path] + (["-H", "Accept: application/octet-stream"] if raw else [])
    return subprocess.run(a, check=True, capture_output=True).stdout


def _rilis(rid):
    """meta.json dan video.mp4 dari GitHub Release reel."""
    rel = json.loads(_gh(f"repos/{REPO}/releases/tags/reel-{rid}"))
    aset = {a["name"]: a["id"] for a in rel.get("assets", [])}
    meta = json.loads(_gh(f"repos/{REPO}/releases/assets/{aset['meta.json']}", raw=True)) if "meta.json" in aset else {}
    vid = None
    if "video.mp4" in aset:
        vid = tempfile.mktemp(suffix=".mp4"); open(vid, "wb").write(_gh(f"repos/{REPO}/releases/assets/{aset['video.mp4']}", raw=True))
    return meta, vid


def lembar(vid, dur, n=9):
    """Lembar kontak 3x3 (frame merata, termasuk detik 0,5) untuk audit tampilan."""
    out = tempfile.mktemp(suffix=".jpg"); d = tempfile.mkdtemp()
    ts = [0.5] + [dur * (k + 1) / n for k in range(n - 1)]
    for k, t in enumerate(ts):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{min(t, dur - 0.2):.2f}", "-i", vid, "-frames:v", "1",
                        "-vf", "scale=360:-1", f"{d}/{k}.jpg"], check=True)
    ins = sum([["-i", f"{d}/{k}.jpg"] for k in range(n)], [])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex",
                    "[0][1][2]hstack=3[a];[3][4][5]hstack=3[b];[6][7][8]hstack=3[c];[a][b][c]vstack=3", out], check=True)
    return open(out, "rb").read()


def _kalimat(meta):
    n = meta.get("naskah") or []
    return [x for a in n for x in (a if isinstance(a, list) else [a])]


def cek_kalimat(kal):
    """Heuristik tanpa LLM: kalimat terlalu panjang, terlalu banyak angka, awalan berulang."""
    out = []
    for k in kal:
        w = len(k.split()); a = len(re.findall(r"\d[\d.,]*", k))
        if w > 16:
            out.append(f"terlalu panjang ({w} kata): {k}")
        if a > 2:
            out.append(f"terlalu padat angka ({a}): {k}")
    awal = [k.split()[0].lower() for k in kal if k.split()]
    for i in range(len(awal) - 2):
        if awal[i] == awal[i + 1] == awal[i + 2]:
            out.append(f"3 kalimat berawalan '{awal[i]}'")
    return out


def audit_reel(r):
    import gemini
    meta, vid = _rilis(r["id"])
    kal = _kalimat(meta)
    info = {"topik": r.get("topik"), "kategori": r.get("kategori"), "durasi": meta.get("durasi"),
            "pembawaan": meta.get("pembawaan") or r.get("pembawaan"), "variasi": meta.get("variasi") or r.get("variasi"),
            "efek_suara": [x.get("q") or x.get("peran") for x in (meta.get("sfx") or [])][:8],
            "naskah_per_adegan": meta.get("naskah"), "fakta": (meta.get("spec") or {}).get("fakta") or meta.get("fakta"),
            "caption": (meta.get("caption") or "")[:400]}
    try:
        import sinyal_pemilik
        if r["id"] in sinyal_pemilik.arsip():
            info["catatan_pemilik"] = "Reel ini DIARSIP pemilik karena menurutnya kurang. Cari apa yang membuatnya kurang."
    except Exception:  # noqa: BLE001
        pass
    gb = [lembar(vid, float(meta.get("durasi") or 30))] if vid else []
    p = (RUBRIK + "\n\nDATA REEL:\n" + json.dumps(info, ensure_ascii=False, default=str)[:12000]
         + ("\n\nGambar: lembar 9 frame berurutan (kiri-kanan, atas-bawah)." if gb else ""))
    for coba in range(3):  # JSON model kadang rusak: ulangi
        _, teks = gemini.tanya(p, as_json=True, gambar=gb)
        try:
            h = json.loads(teks); break
        except ValueError:
            if coba == 2:
                raise
    h.update(id=r["id"], topik=r.get("topik"), kategori=r.get("kategori"), heuristik=cek_kalimat(kal),
             visual=(r.get("pembawaan") or {}).get("visual"), qa=meta.get("qa"))
    if vid:
        os.unlink(vid)
    return h


def _riwayat():
    return [json.loads(x) for x in open(os.path.join(DATA, "riwayat.jsonl")) if x.strip()]


def _views():
    v = {}
    try:
        for x in open(os.path.join(DATA, "snapshot.jsonl")):
            s = json.loads(x); v[s["media_id"]] = s
    except OSError:
        pass
    return v


def audit_variasi(riw, n=14):
    """Nilai yang terlalu dominan (> 45%) atau berulang 3x berturut-turut di n reel terbit terakhir."""
    ter = [r for r in riw if str(r.get("status", "")).startswith("terbit")][-n:]
    temuan, larang = [], collections.defaultdict(list)
    for d in DIM_VAR + ["visual", "kategori"]:
        xs = [(r.get("pembawaan") or {}).get("visual") if d == "visual" else r.get("kategori") if d == "kategori"
              else (r.get("variasi") or {}).get(d) for r in ter]
        xs = [x for x in xs if x is not None]
        if len(xs) < 6:
            continue
        top, c = collections.Counter(xs).most_common(1)[0]
        if c / len(xs) > 0.45:
            temuan.append(f"{d}: '{top}' dipakai {c}/{len(xs)} reel terakhir")
            if d != "kategori":
                larang[d].append(top)
        if len(xs) >= 3 and xs[-1] == xs[-2] == xs[-3]:
            temuan.append(f"{d}: '{xs[-1]}' 3 reel berturut-turut")
    return temuan, dict(larang)


def audit_qc(hasil, riw, views):
    """Apakah metrik QC berhubungan dengan views (kelipatan median)? Spearman sederhana per metrik."""
    med = statistics.median([s["views"] for s in views.values()] or [1]) or 1
    byid = {r["id"]: r for r in riw}
    rows = []
    for h in hasil:
        r = byid.get(h["id"], {}); s = views.get(r.get("media_id"))
        qa = h.get("qa") or {}
        if s and isinstance(qa, dict):
            rows.append({"kali": s["views"] / med, "lufs": qa.get("lufs"), "asr": qa.get("galat_asr") or qa.get("cer"),
                         "durasi": r.get("durasi"), "avg_watch": s.get("avg_watch_ms"), **{d: (h.get("skor") or {}).get(d) for d in DIM}})
    def rho(k):
        p = [(x[k], x["kali"]) for x in rows if isinstance(x.get(k), (int, float))]
        if len(p) < 6:
            return None
        def rk(v):
            o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
            for i, j in enumerate(o):
                r[j] = i
            return r
        a, b = rk([x[0] for x in p]), rk([x[1] for x in p]); n = len(p)
        return round(1 - 6 * sum((x - y) ** 2 for x, y in zip(a, b)) / (n * (n * n - 1)), 2)
    return {k: rho(k) for k in ["lufs", "asr", "durasi", "avg_watch"] + DIM}, len(rows)


def pelajaran():
    """Teks untuk prompt naskah (dipakai produksi)."""
    try:
        p = json.load(open(F_KEP)).get("pelajaran", [])
    except (OSError, ValueError):
        return ""
    return ("PELAJARAN AUDIT REEL SEBELUMNYA (wajib diterapkan):\n" + "\n".join(f"- {x}" for x in p)) if p else ""


def _sama(a, b):
    w = lambda s: set(re.findall(r"[a-z]{4,}", s.lower()))
    A, B = w(a), w(b)
    return len(A & B) / max(1, min(len(A), len(B))) >= 0.5


def putuskan(hasil, riw, views):
    var_temuan, larang = audit_variasi(riw)
    # gaya visual dengan cacat tampilan berat di >= 2 dari 6 audit terakhirnya -> jeda
    per_vis = collections.defaultdict(list)
    for h in hasil:
        per_vis[h.get("visual")].append(bool(h.get("cacat_tampilan_berat")))
    for vis, xs in per_vis.items():
        if vis and sum(xs[-6:]) >= 2:
            larang.setdefault("visual", []).append(vis)
    # aturan yang muncul di >= 2 reel (mirip) -> pelajaran naskah
    def _teks(a, bidang):
        if isinstance(a, dict):
            return a.get("teks") if a.get("bidang") == bidang else None
        return a if bidang == "naskah" and not re.search(r"area aman|safe zone|teks|kotak|layar|frame|visual", a, re.I) else None
    semua = [t for h in hasil[-30:] for a in (h.get("aturan") or []) if (t := _teks(a, "naskah"))]
    backlog = [t for h in hasil[-30:] for a in (h.get("aturan") or []) for b in ("visual", "audio") if (t := _teks(a, b))]
    pel = []
    for a in semua:
        if sum(_sama(a, b) for b in semua) >= 2 and not any(_sama(a, p) for p in pel):
            pel.append(a)
    rho, n = audit_qc(hasil, riw, views)
    rata = {d: round(statistics.mean([h["skor"][d] for h in hasil[-20:] if (h.get("skor") or {}).get(d)]), 2)
            for d in DIM if any((h.get("skor") or {}).get(d) for h in hasil[-20:])}
    prior = sorted(rata, key=lambda d: rata[d] - 0.5 * max(0, rho.get(d) or 0))[:3]
    bl = []
    for a in backlog:
        if not any(_sama(a, x) for x in bl):
            bl.append(a)
    kep = {"pelajaran": pel[:6], "backlog_visual_audio": bl[:10], "larang": larang, "prioritas": prior, "skor_rata": rata, "korelasi_views": rho, "n_korelasi": n,
           "variasi": var_temuan}
    json.dump(kep, open(F_KEP, "w"), ensure_ascii=False, indent=1)
    return kep


def laporan(hasil, kep):
    L = ["# Audit ideal reel (pipeline/audit.py)", "",
         f"Reel teraudit: {len(hasil)}. Skor rata-rata 20 terakhir (1-5): " + ", ".join(f"{d} {v}" for d, v in kep["skor_rata"].items()),
         f"Prioritas perbaikan: {', '.join(kep['prioritas'])}", "",
         "## Keputusan yang dipasang otomatis",
         "- Pelajaran naskah (masuk prompt): " + ("; ".join(kep["pelajaran"]) or "-"),
         "- Dijeda dari pilihan: " + (json.dumps(kep["larang"], ensure_ascii=False) if kep["larang"] else "-"),
         "", "## Backlog visual/audio (dikerjakan riset harian)", *[f"- {x}" for x in kep.get("backlog_visual_audio") or ["-"]],
         "", "## Variasi", *[f"- {x}" for x in kep["variasi"] or ["tidak ada yang dominan"]],
         "", f"## QC dan skor vs views (Spearman, n={kep['n_korelasi']})",
         *[f"- {k}: {v}" for k, v in kep["korelasi_views"].items() if v is not None],
         "", "## Temuan per reel (terbaru dulu)"]
    for h in reversed(hasil[-15:]):
        s = h.get("skor") or {}
        L.append(f"### {h['id']} {h.get('topik')} [{h.get('visual')}] " + " ".join(f"{d}:{s.get(d)}" for d in DIM))
        for d, xs in (h.get("temuan") or {}).items():
            L += [f"- {d}: {x}" for x in xs]
        L += [f"- kalimat: {x}" for x in (h.get("kalimat_bermasalah") or [])] + [f"- heuristik: {x}" for x in h.get("heuristik") or []]
        if h.get("cacat_tampilan_berat"):
            L.append("- CACAT TAMPILAN BERAT")
    open(F_MD, "w").write("\n".join(L) + "\n")


def main():
    a = sys.argv[1:]
    maks = int(a[a.index("--maks") + 1]) if "--maks" in a else 6
    hasil = [json.loads(x) for x in open(F_HASIL)] if os.path.exists(F_HASIL) and "--ulang" not in a else []
    sudah = {h["id"] for h in hasil}
    import datetime as dt
    now = dt.datetime.now(dt.timezone.utc); riw = _riwayat()
    calon = [r for r in riw if str(r.get("status", "")).startswith("terbit") and r.get("rilis") and r["id"] not in sudah
             and r.get("terbit") and now - dt.datetime.fromisoformat(r["terbit"]) >= dt.timedelta(hours=12)]
    for r in calon[-maks:]:
        try:
            h = audit_reel(r); hasil.append(h)
            open(F_HASIL, "a").write(json.dumps(h, ensure_ascii=False, default=str) + "\n")
            print("[audit]", r["id"], h.get("skor"), flush=True)
        except Exception as e:  # satu reel gagal (kuota, rilis hilang) tidak menghentikan audit
            print("[audit] gagal", r["id"], type(e).__name__, str(e)[:200], flush=True)
    if hasil:
        kep = putuskan(hasil, riw, _views()); laporan(hasil, kep)
        print("[audit] keputusan", json.dumps(kep, ensure_ascii=False)[:800])


if __name__ == "__main__":
    main()
