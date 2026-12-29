"""Produksi satu reel dari awal sampai mp4 yang lolos QA.

python3 pipeline/produksi.py [--slot a|b] [--topik NAMA] [--tanggal YYYY-MM-DD] [--keluar out]

Langkah: pilih topik/gaya/suara (bobot belajar), hitung angka (topik.py), naskah (Gemini), suara (Gemini TTS + ASR),
render Remotion, QA. Keluaran di out/<id>/: video.mp4, cover.jpg, caption.txt, meta.json.
"""
import argparse
import datetime as dt
import json
import random
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import belajar  # noqa: E402
import naskah  # noqa: E402
import qa  # noqa: E402
import musik  # noqa: E402
import suara  # noqa: E402
import aturan
import topik  # noqa: E402
import tren as trenmod  # noqa: E402
import rotasi  # noqa: E402
import seri  # noqa: E402
import angka  # noqa: E402

WIB = dt.timezone(dt.timedelta(hours=7))
PILIHAN = {}  # kategori rotasi slot ini, dicatat di meta/riwayat
HARI_WAJAR = {0, 2, 4}  # Senin, Rabu, Jumat: slot a = harga wajar (keputusan pemilik 9 Des 2026)


def peristiwa_tangga(tg):
    """Waktu bunyi kejadian di template tangga (harus sama dengan remotion/src/tangga.tsx): lantai pecah, bola mendarat, anak tangga, jeda."""
    out = []
    for i, b in enumerate((tg or {}).get("babak", [])):
        m, L = b.get("mulai", 0.5), b.get("lama", 1.3)
        if any(x.get("pecah") for x in b.get("lantai", [])):
            out.append((i, m - 0.05, "retak"))
        if b.get("ke") is not None and b.get("gerak") == "jatuh":
            out.append((i, m + L * 0.36, "dum"))
        if b.get("ke") is not None and b.get("gerak") == "tangga" and b.get("anak"):
            dari = b.get("dari")
            if dari is None:
                prev = [x.get("ke") for x in tg["babak"][:i] if x.get("ke") is not None]
                dari = prev[-1] if prev else tg.get("dari", 0)
            n = max(1, round(abs(b["ke"] - dari) / b["anak"][0]["anak"]))
            out += [(i, m + L * (k + 0.2) / n, "tuk") for k in range(n)]  # lompatan langkah k mulai di m + L*k/n
        if b.get("tahan"):
            out.append((i, b["tahan"].get("mulai", 1.6), "dum"))
        pl = b.get("plafon")  # tumpuk: balok menabrak plafon
        if pl and b.get("n", 0) >= pl.get("n", 1e9) and i > 0 and (tg["babak"][i - 1].get("n", 0) != b["n"]):
            out.append((i, b.get("mulai", 0.5) + b.get("lama", 1.8), "dum"))
        if b.get("hentak"):  # lomba: benturan saat kepala jalur berhenti (harus sama dengan dunia.tsx LombaLayer)
            n_ = abs(b.get("sampai", 0) - (tg["babak"][i - 1].get("sampai", 0) if i else 0))
            out.append((i, b.get("mulai", 0.5) + b.get("lama", max(0.9, 0.7 * n_)), "dum"))
        if b.get("bocor"):  # wadah: bocor terdengar seperti retakan kecil
            out.append((i, b.get("mulai", 0.6), "retak"))
    return out


def pilih(tgl, slot, paksa=None):
    riw = belajar.riwayat()
    mm = trenmod.momen(tgl); kw = {}
    if paksa:
        nama = paksa
        PILIHAN.update(kategori=rotasi.kategori_dari({"topik_dasar": paksa}))
    elif tgl.weekday() in HARI_WAJAR and slot == "a":
        nama = "harga_wajar"
        PILIHAN.update(kategori="harga_wajar")
    elif rotasi.aktif(tgl) and seri.berikutnya(riw, tgl):  # seri bersambung: bagian berikutnya 1-3 hari setelah bagian sebelumnya (20 Des 2026)
        nama = seri.berikutnya(riw, tgl)
        PILIHAN.update(kategori=rotasi.kategori_dari({"topik_dasar": nama}), seri=True)
        print(f"[seri] lanjut {nama}", flush=True)
    elif rotasi.aktif(tgl):  # rotasi mingguan 14 slot (pipeline/rotasi.py), mulai 14 Des 2026
        gg = rotasi.gugur(riw, tgl); st = rotasi.status(riw, tgl)
        t = trenmod.pilih_tren() if st["tren"]["sisa"] > 0 else None
        kat, sk, pengisi = rotasi.pilih_kategori(tgl, slot, riw, ada_tren=bool(t))
        PILIHAN.update(kategori=kat, skor_rotasi=sk, pengisi=pengisi)
        print(f"[rotasi] kategori {kat} skor {sk}{' (pengisi)' if pengisi else ''}", flush=True)
        kilat = []
        if pengisi:  # antrean request menumpuk: bedah kilat 3 emiten di slot pengisi (pemilik 11 Des 2026)
            try:
                import permintaan
                db = topik.emiten_db(); kilat = permintaan.kilat(set(topik.calon_wajar(db)), gg["kode"] | set(permintaan.sudah_tayang(riw, tgl)))
            except Exception as e:  # noqa: BLE001
                print("[permintaan] kilat lewati:", str(e)[:150], flush=True)
        if kilat:
            nama, kw = "bedah_kilat", {"db": db, "kode": kilat}
            PILIHAN.update(kategori="bedah_kilat", dari_permintaan=True)
            print("[permintaan] bedah kilat:", kilat, flush=True)
        elif kat == "harga_wajar":  # slot harga wajar ke-4 (bebas), antrean permintaan didahulukan di bawah
            nama = "harga_wajar"
        elif kat == "tren":
            nama, kw = "tren", {"data": t}
        else:
            daftar = rotasi.pembuat().get(kat) or rotasi.pembuat()["simulasi"]
            jeda = {}
            try:
                jeda = {} if __import__("mode").boom() else json.load(open(os.path.join(ROOT, "data", "diagnosa.json"))).get("hindari_topik", {})
            except (OSError, ValueError):
                pass
            # topik yang tayang 10 hari terakhir tidak diulang (diagnosa 16 Des 2026: rapikan_2027, rupiah_2027, simpanan_timpang,
            # wapres_lhkpn tayang ulang 2 hari setelah versi pertama dan semuanya TURUN, skip 3 detik 69-75%)
            batas10 = (tgl - dt.timedelta(days=10)).isoformat()
            ulang = {r.get("topik_dasar") for r in riw if str(r.get("status", "")).startswith("terbit") and str(r.get("tanggal", "")) >= batas10}
            calon = [x for x in daftar if x not in gg["topik"] and x not in ulang and jeda.get(x, "") < tgl.isoformat()] or \
                [x for x in daftar if x not in gg["topik"] and jeda.get(x, "") < tgl.isoformat()]
            if mm and kat == "simulasi":
                calon = [x for x in mm["topik"] if x in calon] or calon
            nama = belajar.pilih("topik", calon or daftar)
            if nama.startswith("berita_"):  # berita yang sudah dibahas 30 hari terakhir tidak dipakai lagi
                batas = (tgl - dt.timedelta(days=30)).isoformat()
                kw = {"hindari": {r["berita_link"] for r in riw if r.get("berita_link") and r.get("tanggal", "") >= batas}}
            if nama == "checklist" and mm and mm["nama"].startswith(("Harbolnas", "promo")):
                kw = {"pilih": "checkout_promo"}
    else:
        baru = [r["topik_dasar"] for r in riw[-4:]]
        t = trenmod.pilih_tren() if slot == "b" and not any(r.get("topik_dasar") == "tren" and r.get("tanggal") == tgl.isoformat() for r in riw) else None
        if t:  # slot malam: ikut tren hari ini bila ada yang relevan (skor >= 7)
            nama, kw = "tren", {"data": t}
        elif mm:  # momen kalender (Harbolnas, gajian, dll.): topik yang cocok dengan momen
            nama = belajar.pilih("topik", [x for x in mm["topik"] if x not in baru] or mm["topik"])
            if nama == "checklist" and mm["nama"].startswith(("Harbolnas", "promo")):
                kw = {"pilih": "checkout_promo"}
        else:
            jeda = {}  # topik yang dijeda diagnosa views (distribusi rendah), lihat pipeline/diagnosa.py
            try:
                jeda = {} if __import__("mode").boom() else json.load(open(os.path.join(ROOT, "data", "diagnosa.json"))).get("hindari_topik", {})
            except (OSError, ValueError):
                pass
            calon = [t for t in topik.TOPIK if t not in ("harga_wajar", "tren") and t not in baru and jeda.get(t, "") < tgl.isoformat()]
            nama = belajar.pilih("topik", calon or [t for t in topik.TOPIK if t not in ("harga_wajar", "tren")])
    # harga wajar: hook angka/tanya saja ("banyak orang salah soal harga X" terdengar seperti menilai saham)
    gaya = belajar.pilih("gaya", ["angka", "tanya"] if nama in ("harga_wajar", "bedah_kilat") else
                         [g for g in naskah.GAYA_HOOK if g != "salah"] if nama.startswith(("berita_", "inst_")) else list(naskah.GAYA_HOOK))
    sv = "Orus"  # suara tetap Gemini Orus; cadangan Chirp Fenrir saat kuota habis (pemilik 11 Des 2026 22:35)
    # cerita (tokoh di latar hangat) jadi bawaan; angka gelap hanya eksplorasi 15% (masukan pemilik 10 Des 2026: slot tanpa tokoh terasa turun)
    # sejak 10 Des 2026 malam selalu cerita (pemilik: porsi animasi lebih banyak, slot tanpa tokoh turun kualitasnya)
    kw["visual"] = "cerita"
    hindari = {r.get("kode") for r in riw[-12:] if r.get("kode")} | set(__import__("permintaan").sudah_tayang(riw, tgl)) | rotasi.gugur(riw, tgl)["kode"]  # gugur setelah tayang minggu ini
    if nama == "harga_wajar":
        kw = {"hindari": hindari, "visual": kw.get("visual", "cerita")}
        urut = None
        if not os.environ.get("KODE"):  # urutan bedah dari pemilik (topik.BEDAH_URUTAN) didahulukan sampai habis
            sudah = {tuple(r.get("kode_list") or [r.get("kode")]) for r in riw if str(r.get("status", "")).startswith("terbit")
                     and str(r.get("tanggal", "")) >= "2026-12-13"}
            urut = next((x for x in topik.BEDAH_URUTAN if (tuple(x) if isinstance(x, tuple) else (x,)) not in sudah), None)
        if os.environ.get("KODE"):  # emiten dipaksa (posting ulang atas permintaan pemilik)
            kw.update(db=topik.emiten_db(), kode=os.environ["KODE"].upper()); PILIHAN["dari_permintaan"] = True
        elif urut:
            kw.update(db=topik.emiten_db(), kode=urut); print("[bedah] urutan pemilik:", urut, flush=True)
        else:
            try:  # permintaan penonton dari komentar didahulukan (pipeline/permintaan.py)
                import permintaan
                db = topik.emiten_db(); kode = permintaan.berikut(set(topik.calon_wajar(db)), hindari)
                if kode and permintaan.terpakai_minggu_ini(riw, tgl) >= permintaan.JATAH:
                    print(f"[permintaan] jatah {permintaan.JATAH} slot antrean minggu ini habis; slot ini pilihan sistem", flush=True)
                elif kode:
                    kw.update(db=db, kode=kode); PILIHAN["dari_permintaan"] = True
                    print("[permintaan] harga wajar dari antrean:", kode, flush=True)
            except Exception as e:  # noqa: BLE001
                print("[permintaan] lewati:", str(e)[:150], flush=True)
    return nama, gaya, sv, kw, mm


def render_voxel(spec, rid, out_mp4, props):
    """Render voxel lewat urutan JPEG: Chrome kadang menggambar frame berulang (tile) saat render video langsung (10 Des 2026).
    Frame rusak dideteksi lalu dirender ulang satu per satu, kemudian diencode bersama audio."""
    import cv2
    import numpy as np
    rem = os.path.join(ROOT, "remotion"); seq = os.path.join("/tmp", f"{rid}-seq"); shutil.rmtree(seq, ignore_errors=True)
    ext = []
    if os.environ.get("CHROME"):
        ext += [f"--browser-executable={os.environ['CHROME']}"]
    ext += [f"--gl={os.environ.get('GL', 'swangle')}"]
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "Reel", seq, "--sequence", "--image-format=jpeg", "--jpeg-quality=95",
                    f"--props={props}", "--concurrency=" + os.environ.get("CONC", str(max(2, os.cpu_count() or 2))), "--log=error"] + ext, cwd=rem, check=True)
    fs = sorted(os.listdir(seq))

    def rusak(f):
        g = cv2.cvtColor(cv2.resize(cv2.imread(os.path.join(seq, f)), (216, 384)), cv2.COLOR_BGR2GRAY).astype(float)
        return np.mean(np.abs(g[0:76] - g[76:152])) < 3.0 and g.std() > 5
    for putaran in range(2):
        bad = [f for f in fs if rusak(f)]
        print(f"[render] frame rusak putaran {putaran}: {len(bad)}", flush=True)
        for f in bad:
            fr = int(f.split("-")[-1].split(".")[0])
            subprocess.run(["npx", "remotion", "still", "src/index.ts", "Reel", os.path.join(seq, f), f"--frame={fr}", "--image-format=jpeg",
                            "--jpeg-quality=95", f"--props={props}", "--log=error"] + ext, cwd=rem, check=True)
        if not bad:
            break
    pola = os.path.join(seq, fs[0].rsplit("-", 1)[0] + "-%0" + str(len(fs[0].rsplit("-", 1)[1].split(".")[0])) + "d.jpeg")
    wav = os.path.join(rem, "public", spec["audio"]); dur = len(fs) / spec["fps"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(spec["fps"]), "-i", pola, "-i", wav, "-t", f"{dur:.3f}", "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out_mp4], check=True)
    shutil.rmtree(seq, ignore_errors=True)


def render(spec, rid, out_mp4):
    rem = os.path.join(ROOT, "remotion")
    props = os.path.join("/tmp", f"{rid}-props.json")
    json.dump({"spec": spec}, open(props, "w"), ensure_ascii=False)
    if spec.get("voxel"):
        return render_voxel(spec, rid, out_mp4, props)
    cmd = ["npx", "remotion", "render", "src/index.ts", "Reel", out_mp4, f"--props={props}", "--concurrency=" + os.environ.get("CONC", str(max(2, os.cpu_count() or 2))),
           "--log=error", "--crf=18", "--audio-codec=aac", "--audio-bitrate=192k"]
    if os.environ.get("CHROME"):
        cmd += [f"--browser-executable={os.environ['CHROME']}"]
    if os.environ.get("GL") or spec.get("clay") or spec.get("tier"):  # clay = WebGL: swangle (CPU) di runner tanpa GPU
        cmd += [f"--gl={os.environ.get('GL', 'swangle')}"]
    subprocess.run(cmd, cwd=rem, check=True)


WAKTU = {}  # detik per tahap (skill benchmark, 20 Des 2026): dicatat di meta.waktu agar diagnosa melihat tahap paling lambat
_T = [None]


def tahap(nama):
    import time
    now = time.monotonic()
    if _T[0] is not None:
        WAKTU[nama] = round(now - _T[0], 1)
        print(f"[waktu] {nama} {WAKTU[nama]} dtk", flush=True)
    _T[0] = now


def main():
    tahap("mulai")
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", default=None); ap.add_argument("--topik"); ap.add_argument("--tanggal"); ap.add_argument("--keluar", default="out")
    a = ap.parse_args()
    now = dt.datetime.now(WIB)
    tgl = dt.date.fromisoformat(a.tanggal) if a.tanggal else now.date()
    slot = a.slot or ("a" if now.hour < 15 else "b")
    rid = f"{tgl.isoformat()}-{slot}"
    nama, gaya, sv, kw, mm = pilih(tgl, slot, a.topik)
    tahap("pilih")
    seed = int(tgl.strftime("%Y%m%d")) * 10 + (1 if slot == "a" else 2)
    import adu
    import kurasi
    import mode
    boom = mode.boom()
    rev = boom and kurasi.catatan_revisi(os.environ.get("REVISI") or "")  # belum lulus kurasi: naskah lama + catatan juri (27 Des 2026)
    if rev:
        seed += 7 * rev["percobaan"]; print("[revisi]", os.environ["REVISI"], json.dumps(rev["catatan"], ensure_ascii=False)[:600], flush=True)
        try:  # topik dan emiten yang sama, bukan undian baru
            lama = next(r for r in belajar.riwayat() if r["id"] == os.environ["REVISI"])
            if not a.topik and lama.get("topik_dasar") != nama and lama.get("topik_dasar") in topik.TOPIK:
                nama = lama["topik_dasar"]; kw = {"visual": "cerita"}
            if nama == "harga_wajar" and lama.get("kode"):
                kw.pop("hindari", None); kw.update(db=kw.get("db") or topik.emiten_db(), kode=lama["kode"])
        except StopIteration:
            pass
    if nama == "tren" and "data" not in kw:
        kw = {"data": trenmod.pilih_tren(), "visual": kw.get("visual", "cerita")}
        if not kw["data"]:
            sys.exit("tidak ada tren relevan hari ini")
    try:
        bahan = topik.buat(nama, seed, **kw)
    except Exception as e:  # noqa: BLE001
        if PILIHAN.get("kategori") in (None, "simulasi", "harga_wajar") or a.topik:
            raise
        # data kategori baru gagal diambil (sumber publik down): slot tetap jalan dengan cerita
        print(f"[rotasi] {nama} gagal ({str(e)[:150]}); ganti cerita pengisi", flush=True)
        gg = rotasi.gugur(belajar.riwayat(), tgl)
        nama = belajar.pilih("topik", [x for x in rotasi.pembuat()["simulasi"] if x not in gg["topik"]] or rotasi.pembuat()["simulasi"])
        PILIHAN.update(kategori="simulasi", pengisi=True); kw = {"visual": "cerita"}
        bahan = topik.buat(nama, seed, **kw)
    if boom and not a.topik and not rev and nama not in ("harga_wajar", "bedah_kilat"):  # ide diadu dulu: tanpa temuan yang layak disimpan atau dikirim = ganti topik
        n0, r0 = adu.ide(bahan)
        if n0 is not None and n0 < adu.MIN_IDE:
            ada = rotasi.pembuat(); gg = rotasi.gugur(belajar.riwayat(), tgl)["topik"]; b60 = (tgl - dt.timedelta(days=60)).isoformat()
            lewat = {r.get("topik_dasar") for r in belajar.riwayat() if str(r.get("tanggal", "")) >= b60} | gg | {nama}
            L = [x for k in ("simulasi", "aturan_main", "data_publik") for x in ada.get(k, []) if x not in lewat]
            random.Random(seed).shuffle(L); terbaik = (n0, nama, bahan, r0)
            for x in L[:4]:
                try:
                    bx = topik.buat(x, seed, visual="cerita"); nx, rx = adu.ide(bx)
                except Exception as e:  # noqa: BLE001
                    print("[adu] lewati", x, str(e)[:100], flush=True); continue
                if nx is not None and nx > terbaik[0]:
                    terbaik = (nx, x, bx, rx)
            n0, nama, bahan, r0 = terbaik; PILIHAN.update(kategori=rotasi.kategori_dari({"topik_dasar": nama}))
        print("[adu] ide", nama, n0, json.dumps(r0, ensure_ascii=False)[:300], flush=True)
        if n0 is not None and n0 < adu.MIN_IDE - 1.5:
            sys.exit(f"tidak ada ide yang layak (terbaik {nama} {n0}/10)")
    tahap("bahan")
    angka.bulatkan_bahan(bahan)  # angka tampilan dan narasi dibulatkan (pemilik 12 Des 2026)
    for k in ("instrumen", "berita_link"):
        if bahan.get(k):
            PILIHAN[k] = bahan[k]
    if mm and nama in topik.TOPIK and nama not in ("harga_wajar", "tren") and not bahan.get("penjelasan"):  # kaitkan pembuka dengan momen (Harbolnas, gajian, ...)
        bahan["adegan"][0]["arah"] = f"Kaitkan pembuka dengan momen {mm['nama']} ({mm['sudut']}). " + bahan["adegan"][0]["arah"]
        bahan["fakta"]["momen"] = mm["nama"]
    print(f"[{rid}] topik {bahan['topik']} | gaya {gaya} | suara {sv}", flush=True)

    label_papan = [(a.get("data") or {}).get("kicker") for a in bahan["adegan"]]  # dicatat sebelum sinema mengganti template
    sub_papan = [(a.get("data") or {}).get("sub") for a in bahan["adegan"]]
    big_papan = [(a.get("data") or {}).get("big") for a in bahan["adegan"]]
    pemb = bahan.get("pembawaan") or {}
    if os.environ.get("SINEMA", "1") == "1" and not bahan.get("tier") and not bahan.get("tangga") and not bahan.get("dunia") and pemb.get("visual") not in aturan.VISUAL_2D | aturan.VISUAL_TANPA_3D:  # standar sinematik semua reel (pemilik 12 Des 2026 20:09), pipeline/sinema.py
        import sinema as sinemamod
        bahan = sinemamod.rencana(bahan)
        print("[sinema] rencana", json.dumps({"ticker": bahan["sinema"].get("ticker"), "tpl": [x["tpl"] for x in bahan["adegan"]]}, ensure_ascii=False), flush=True)
    tahap("rencana")
    import audit  # pelajaran audit ideal reel tayang (20 Des 2026)
    if boom:  # naskah dibereskan di sini, sebelum suara dan render; tidak lulus = tidak diproduksi
        import meja
        nk = meja.pilih(bahan, gaya, belajar.playbook(), seed, rev)
    else:  # 2 reel per hari: juri menilai dan meminta revisi, tetapi slot tidak pernah dikosongkan (pemilik 29 Des 2026 12:49)
        import meja
        cat = "\n".join(x for x in (belajar.playbook(), audit.pelajaran()) if x)
        try:
            nk = meja.pilih(bahan, gaya, cat, seed, wajib=True)
        except Exception as e:  # noqa: BLE001  juri tidak tersedia (kuota atau model sibuk): penulis biasa dengan pemeriksaan bakunya
            print("[meja] lewati juri:", str(e)[:200], flush=True)
            nk = naskah.tulis(bahan, gaya, cat)
    tahap("naskah")
    if nama in ("harga_wajar", "bedah_kilat"):  # penutup 3-5 dtk ke aplikasi/web (pemilik 12 Des 2026 21:08); kalimat tetap, bukan Gemini
        nk["adegan"].append(["Mau cek harga wajar saham lain **sendiri**? Buka **valu.id**, link ada di komentar."])
        bahan["adegan"].append({"tpl": "outro_app", "data": {}, "n": 1, "warna": "hijau", "arah": ""})
    print("[naskah]", json.dumps(nk["adegan"], ensure_ascii=False), flush=True)

    pg = None
    if pemb.get("visual") in aturan.VISUAL_TANPA_3D and not bahan.get("tier") and not bahan.get("tangga") and not bahan.get("dunia"):
        import sinema3d  # ruang sinematik, bendanya data naskah itu sendiri (pemilik 24 Des 2026 10:55)
        pg = sinema3d.rencana(bahan, nk["adegan"], seed, belajar.riwayat())
    tahap("sinema3d")

    pub = os.path.join(ROOT, "remotion", "public"); os.makedirs(pub, exist_ok=True)
    vr = bahan.get("variasi") or {}
    suara.TEMPO = vr.get("tempo", 1.08)  # variasi laju bicara (bicara lebih cepat berkaitan dengan lebih banyak share, Xiao dkk. 2024)
    import variasi as _vr
    suara.GAYA_EKSTRA = _vr.GAYA_SUARA.get(vr.get("nada"), "")
    if rev and rev["audio"]:
        suara.GAYA_EKSTRA = (suara.GAYA_EKSTRA + " Perbaiki dari rekaman sebelumnya: " + "; ".join(rev["audio"]))[:420]
    vo, timing, log = suara.susun(nk["adegan"], sv)
    mus = os.environ.get("MUSIK")
    if not mus:  # musik latar buatan sendiri (bebas lisensi), variasi per reel
        import soundfile as sf
        mus = f"/tmp/{rid}-musik.wav"; sf.write(mus, musik.buat(len(vo) / suara.SR + 2, seed, (bahan.get("variasi") or {}).get("musik")), musik.SR)
    import sfx
    tekan = sfx.titik_tekan(timing)  # zoom penekanan: sama untuk gambar (spec.tekan) dan bunyi
    suara.mix(vo, timing, os.path.join(pub, f"{rid}.wav"), musik=mus, tekan=tekan, seed=seed,
              vokal=(bahan.get("pembawaan") or {}).get("suara") != "musik", peristiwa=sinema3d.peristiwa(pg, bahan, timing) if pg else peristiwa_tangga(bahan.get("tangga") or bahan.get("dunia")))  # aturan segmen: tanpa suara
    print("[suara]", json.dumps([(x["wer"], x["dur"]) for x in log]), flush=True)
    tahap("suara")
    import video_ai  # klip Muse/Seedance/cuplikan nyata (pemilik 23 Des 2026): lapisan tambahan, gagal = reel tetap jadi tanpa klip
    klip = video_ai.pasang(bahan, nk["adegan"], timing, pub, rid, seed) if (bahan.get("sinema") or pemb.get("visual") in aturan.VISUAL_TANPA_3D) and not bahan.get("tier") and not bahan.get("dunia") and not bahan.get("tangga") else None
    if klip:
        bahan["pembawaan"]["klip"] = sorted({a["sumber"].split(":")[0] for a in klip["adegan"]})
        if bahan.get("variasi") and not {"muse", "seedance"} & set(bahan["pembawaan"]["klip"]):
            bahan["variasi"]["lapis"] = "cuplikan"
    elif bahan.get("variasi"):  # belajar() hanya menilai lapisan yang benar-benar tayang
        bahan["variasi"]["lapis"] = "tanpa"
    if pemb.get("visual") == "rekaman" and not klip:  # tidak ada cuplikan yang cocok
        pemb["visual"] = "sinema3d"
    tahap("klip")
    sinema = None; foto_pexels = []
    clay = None
    for ad in bahan["adegan"]:  # label teks pada benda dihapus untuk semua gaya (pemilik 16 Des 2026 23:13: seperti watermark)
        if ad.get("tpl") == "sinema" and isinstance(ad.get("data"), dict):
            ad["data"]["label"] = []
    if bahan.get("sinema") and os.environ.get("CLAY", "1") == "1" and not bahan.get("tier"):  # dunia 3D clay = standar (pemilik 16 Des 2026 23:13): tanpa gambar AI
        import sinema as _sn
        clay = {"adegan": [{"set": x.get("set3d") or _sn.SET3D[i % len(_sn.SET3D)], "gerak": x.get("gerak", "masuk"),
                            "waktu": x.get("waktu", "sore"), "seed": seed % 97 + i,
                            # harga wajar/bedah kilat tetap tanpa tokoh (pemilik 10 Des 2026: profesional, grafik)
                            # tokoh hanya bila aturan segmen memakai tokoh (aturan.PEMBAWAAN; bedah saham tanpa tokoh, pemilik 10 Des 2026)
                            "tokoh": [] if not (bahan.get("pembawaan") or {}).get("tokoh", nama not in ("harga_wajar", "bedah_kilat")) else (x.get("tokoh") or
                                      ([{"aksi": "lambai", "baju": "biru", "jilbab": False}] if i == 0 else []))}
                           for i, x in enumerate(bahan["sinema"]["adegan"])],
                "ticker": bahan["sinema"].get("ticker"),
                "gaya": pemb.get("visual") if pemb.get("visual") in ("kertas", "blueprint", "lowpoly", "nyata") else "clay",
                "ragam": {k: (bahan.get("variasi") or {}).get(k) for k in ("fov", "tinggi", "potong")}}
    if bahan.get("sinema") and not clay:  # gaya sinematik: gambar dibuat setelah suara jadi (kuota suara habis = tidak membuang kuota gambar)
        import gambar
        sd = os.path.join(pub, "sinema", rid); os.makedirs(sd, exist_ok=True); ad_s = []
        for i, x in enumerate(bahan["sinema"]["adegan"]):
            try:
                m = gambar.buat(x["prompt"], os.path.join(sd, f"a{i}.jpg"), cari=x.get("cari", ""))
            except RuntimeError as e:  # semua sumber gambar habis: pakai ulang gambar adegan sebelumnya (gerak kamera berbeda)
                ok = [a for a in ad_s if not a.get("ulang")]
                if len(ok) < 3:
                    raise
                src = ok[i % len(ok)]["img"]; shutil.copy(os.path.join(sd, src), os.path.join(sd, f"a{i}.jpg"))
                m = f"ulang:{src}"; print("gambar gagal, pakai ulang", src, str(e)[:120], flush=True)
            print(f"[sinema] gambar {i} {m}", flush=True)
            if str(m).startswith(("pexels:", "pixabay:", "openverse:")):
                foto_pexels.append(m)
            ad_s.append({"img": f"a{i}.jpg", "gerak": x.get("gerak", "masuk"), **({"ulang": True} if str(m).startswith("ulang:") else {})})
        sinema = {"dir": f"sinema/{rid}", "adegan": ad_s, "ticker": bahan["sinema"].get("ticker")}

    scenes = [{"tpl": ad["tpl"], "data": ad["data"], "warna": ad.get("warna", "hijau"), **tm} for ad, tm in zip(bahan["adegan"], timing)]
    spec = {"id": rid, "fps": 30, "audio": f"{rid}.wav", "disclaimer": bahan["disclaimer"], "scenes": scenes,
            "glow": "#10B981" if scenes[0]["warna"] == "hijau" else "#F59E0B", "latar": bahan.get("latar"), "tekan": tekan}
    # animasi voxel = standar sejak 10 Des 2026 malam (keputusan pemilik), kecuali harga wajar emiten (gaya grafik profesional)
    if nama not in ("harga_wajar", "bedah_kilat") and os.environ.get("VOXEL", "0") == "1" and not bahan.get("sinema"):
        import voxel_aset
        import voxel_rencana
        vs, nama_tokoh = voxel_rencana.bangun(scenes, bahan.get("latar"))
        voxel_aset.pustaka(os.path.join(pub, "voxel", "pustaka"), nama_tokoh)
        spec["voxel"] = vs; spec.pop("latar", None)
        print("[voxel]", json.dumps([[a["bg"]] + [t["pose"] for t in a["tokoh"]] for a in vs["adegan"]], ensure_ascii=False), flush=True)
    if sinema:
        spec["sinema"] = sinema; spec.pop("latar", None)
    if clay:
        spec["clay"] = clay; spec.pop("latar", None); spec.pop("sinema", None)
    if klip:
        spec["klip"] = klip
        for kl in klip["adegan"]:  # benda 3D di balik gambar nyata tidak terlihat: jangan dirender atau dihitung di riwayat bentuk
            if pg and kl["i"] < len(pg["adegan"]):
                pg["adegan"][kl["i"]]["bentuk"] = "panel"
    if pemb.get("visual") in aturan.VISUAL_TANPA_3D:  # cahaya latar ikut aksen variasi supaya antar reel tidak seragam
        spec.pop("latar", None); spec["glow"] = (bahan.get("variasi") or {}).get("aksen") or spec["glow"]
        if pg:
            spec["data3d"] = pg
    if (bahan.get("variasi") or {}).get("papan"):  # papan angka per babak (variasi, 20 Des 2026)
        spec["papan"] = {"warna": bahan["variasi"].get("aksen"), "label": label_papan, "sub": sub_papan, "big": big_papan}
    if (bahan.get("variasi") or {}).get("tebak"):  # jeda tebak sebelum angka inti (variasi, riset harian 27 Des 2026)
        spec["tebak"] = {"warna": bahan["variasi"].get("aksen")}
    if pemb.get("visual") in aturan.VISUAL_2D:  # gaya non-3D (20 Des 2026): ponsel/terminal, isi tetap template data
        vr = bahan.get("variasi") or {}
        spec["gaya2d"] = {"jenis": pemb["visual"], "judul": aturan.JUDUL_2D.get(pemb.get("subjenis")), "warna": vr.get("aksen"),
                          "tata": vr.get("tata", 0), "pola": vr.get("pola", 0), "kartu": vr.get("kartu", 0)}; spec.pop("latar", None)
    if bahan.get("dunia"):  # dunia gerak lain (remotion/src/dunia.tsx: wadah, tumpuk, ...), 20 Des 2026
        spec["dunia"] = {**bahan["dunia"]}; spec["dunia"].setdefault("aksen", (bahan.get("variasi") or {}).get("aksen"))
        for k in ("latar", "clay", "sinema", "gaya2d", "papan"):
            spec.pop(k, None)
    if bahan.get("tangga"):  # dunia gerak tangga harga (remotion/src/tangga.tsx, 20 Des 2026): satu animasi utuh, aksen dari variasi
        spec["tangga"] = {**bahan["tangga"]}; spec["tangga"].setdefault("aksen", (bahan.get("variasi") or {}).get("aksen"))
        for k in ("latar", "clay", "sinema", "gaya2d", "papan"):
            spec.pop(k, None)
    if bahan.get("tier"):  # selingan kasta: satu simulasi utuh (remotion/src/tier.tsx), seed ikut reel
        spec["tier"] = {**bahan["tier"], "seed": seed % 997 + 1}; spec.pop("latar", None)
    od = os.path.join(ROOT, a.keluar, rid); shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    mp4 = os.path.join(od, "video.mp4")
    tahap("siap_render")
    render(spec, rid, mp4)
    tahap("render")
    hasil_qa = qa.periksa(mp4)
    tahap("qa")
    print("[qa]", json.dumps(hasil_qa), flush=True)
    seri = {"harga_wajar": "harga wajar", "bedah_kilat": "bedah kilat", "tren": "lagi rame", "checklist": "checklist", "mitos_fakta": "mitos vs fakta",
            "harga_waktu": "harga waktu", "gaji_habis": "relate", "untung_jualan": "bongkar usaha", "andai_nabung": "gimana kalau",
            "berita_makro": "makro", "berita_tokoh": "tokoh", "berita_prabowo": "pidato", "berita_insider": "insider",
            "berita_kongres": "saham AS", "kasta_emiten": "kasta", "kasta_instrumen": "kasta"}.get(nama, "instrumen" if nama.startswith("inst_") else "hitung-hitungan")
    try:  # cover tipografi seragam untuk grid profil
        import base64
        cp = os.path.join("/tmp", f"{rid}-cover.json"); fj = os.path.join("/tmp", f"{rid}-frame.jpg")
        t_fr = max(0.6, min(timing[0]["dur"] * 0.6, timing[0]["dur"] - 0.3))  # potongan adegan pembuka (tokoh + kartu angka)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t_fr:.2f}", "-i", mp4, "-frames:v", "1", "-vf", "crop=1080:1060:0:0,scale=720:-2", "-q:v", "4", fj], check=True)
        gambar = "data:image/jpeg;base64," + base64.b64encode(open(fj, "rb").read()).decode()
        json.dump({"judul": nk.get("judul_cover") or bahan["judul"], "seri": seri, "warna": scenes[0]["warna"], "gambar": gambar,
                   "no": bahan.get("kode") or ("kilat" if bahan.get("kode_list") else "edukasi")}, open(cp, "w"), ensure_ascii=False)
        cmd = ["npx", "remotion", "still", "src/index.ts", "Cover", os.path.join(od, "cover.png"), f"--props={cp}", "--log=error"]
        if os.environ.get("CHROME"):
            cmd += [f"--browser-executable={os.environ['CHROME']}"]
        subprocess.run(cmd, cwd=os.path.join(ROOT, "remotion"), check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(od, "cover.png"), "-q:v", "2", os.path.join(od, "cover.jpg")], check=True)
        os.remove(os.path.join(od, "cover.png"))
    except Exception as e:  # noqa: BLE001
        print("cover gagal, pakai frame video:", str(e)[:200])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", mp4, "-frames:v", "1", "-q:v", "3", os.path.join(od, "cover.jpg")], check=True)
    if nama in ("harga_wajar", "bedah_kilat") and (bahan.get("kode") or bahan.get("kode_list")):  # kredit penonton yang meminta emiten ini
        import permintaan
        orang = list(dict.fromkeys(u for k in (bahan.get("kode_list") or [bahan["kode"]]) for u in permintaan.peminta(k)))[:3]
        if orang:
            kredit = f"Request dari {', '.join('@' + u for u in orang)}, makasih! 🙌"
            cap = nk["caption"].strip(); dis = bahan.get("disclaimer", "")
            nk["caption"] = cap.replace(dis, kredit + "\n" + dis, 1) if dis and dis in cap else cap + "\n\n" + kredit
    # Caption tanpa sumber data, foto, audio, visual (pemilik 25 Des 2026 17:09). Sumber disimpan di meta.json. Aset yang lisensinya mewajibkan
    # atribusi (CC BY, Pexels API, ElevenLabs gratis) tidak dipakai lagi, jadi tidak ada kredit wajib yang hilang.
    import igskill
    import sfx as _sfx
    nk["caption"] = igskill.tanpa_sumber(nk["caption"])
    asal = {"data": bahan.get("sumber"), "foto": sorted(set(foto_pexels or [])), "klip": [a["sumber"] for a in (klip or {}).get("adegan", [])]}
    open(os.path.join(od, "caption.txt"), "w").write(nk["caption"].strip() + "\n")
    meta = {"id": rid, "tanggal": tgl.isoformat(), "slot": slot, "topik": bahan["topik"], "topik_dasar": nama, "kode": bahan.get("kode"), "kode_list": bahan.get("kode_list"), **PILIHAN,
            "gaya": gaya, "suara": suara.suara_dipakai(sv), "visual": kw.get("visual"), "durasi": hasil_qa["durasi"], "naskah": nk["adegan"], "model_naskah": nk.get("model"), "paham": nk.get("paham"), "adu_hook": nk.get("adu_hook"), "meja": nk.get("meja"), "revisi_dari": os.environ.get("REVISI") or None, "sinema3d": sinema3d.ringkas(pg) if pg else None, "pola_hook": nk.get("pola_hook"), "pembawaan": bahan.get("pembawaan"), "variasi": bahan.get("variasi"), "seri": bahan.get("seri"), "sfx": list(_sfx.PILIH), "waktu": dict(WAKTU), "hook_skor": nk.get("hook_skor"), "gemini": __import__("gemini").STAT[-40:],  # pilihan SFX dan waktu tahap (20 Des 2026)
            "suara_log": log, "qa": hasil_qa, "caption": nk["caption"], "sumber": asal, "judul_cover": nk.get("judul_cover"), "spec": spec}
    json.dump(meta, open(os.path.join(od, "meta.json"), "w"), ensure_ascii=False, indent=1)
    # Keputusan pemilik 9 Des 2026: posting tidak perlu terlalu ketat. Yang memblokir hanya cacat berat
    # (spek salah, durasi di luar batas, flicker > 2 frame, klik > 5); cacat ringan dicatat di meta.
    berat = [x for x in hasil_qa["salah"] if x.startswith(("spek", "durasi")) or
             (x.startswith("flicker") and hasil_qa["flicker"] > 2) or (x.startswith("klik") and hasil_qa["klik"] > 5)]
    if berat:
        sys.exit("QA gagal: " + "; ".join(berat))
    print(f"[selesai] {od}", flush=True)
    if os.environ.get("GITHUB_OUTPUT"):
        open(os.environ["GITHUB_OUTPUT"], "a").write(f"id={rid}\ndir={od}\n")


if __name__ == "__main__":
    main()
