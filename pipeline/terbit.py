"""Terbitkan hasil produksi: simpan di GitHub Release (arsip, bisa diunduh), lalu posting ke Instagram bila IG_TOKEN ada
dan ke TikTok bila TIKTOK_CLIENT_KEY/SECRET ada (jadwal sama dengan Instagram, keputusan pemilik 10 Des 2026).
Posting tanpa persetujuan manual (keputusan pemilik 9 Des 2026). Catat ke data/riwayat.jsonl.
Gagal TikTok tidak menggagalkan posting Instagram; statusnya dicatat di riwayat (tiktok_status).

python3 pipeline/terbit.py out/<id>
python3 pipeline/terbit.py out/<id> --tiktok-saja   posting reel yang sudah ada ke TikTok saja (tanpa Release/IG baru)
Video untuk Instagram diambil dari branch `media` (satu commit, ditimpa tiap posting) lewat raw.githubusercontent.com,
karena Meta mengambil file lewat URL publik langsung.
"""
import datetime as dt
import json, re
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import belajar  # noqa: E402
import ig  # noqa: E402
import tiktok  # noqa: E402

REPO = os.environ.get("GITHUB_REPOSITORY", "andiw72/valu_reels")


def sh(*a, **kw):
    return subprocess.run(a, check=True, text=True, capture_output=True, **kw).stdout.strip()


def rilis(od, meta):
    tag = "reel-" + meta["id"]
    for coba in range(4):  # 31 Des 2026: satu kegagalan unggah membuang render 20 menit
        subprocess.run(["gh", "release", "delete", tag, "-y", "--cleanup-tag", "-R", REPO], capture_output=True)
        try:
            sh("gh", "release", "create", tag, "-R", REPO, "--title", f"{meta['id']} {meta['topik']}", "--notes-file", os.path.join(od, "caption.txt"),
               os.path.join(od, "video.mp4"), os.path.join(od, "cover.jpg"), os.path.join(od, "caption.txt"), os.path.join(od, "meta.json"))
            break
        except subprocess.CalledProcessError as e:
            print(f"rilis gagal ({coba + 1}):", (e.stderr or "")[:300], flush=True)
            if coba == 3:
                raise
            time.sleep(15 * (coba + 1))
    return f"https://github.com/{REPO}/releases/tag/{tag}"


def url_media(od, meta):
    """Taruh video dan cover di branch media (orphan, force); kembalikan URL raw langsung (tanpa redirect)."""
    nama = f"{meta['id']}.mp4"; cov = f"{meta['id']}.jpg"; d = tempfile.mkdtemp()
    shutil.copy(os.path.join(od, "video.mp4"), os.path.join(d, nama))
    shutil.copy(os.path.join(od, "cover.jpg"), os.path.join(d, cov))
    sh("git", "init", "-q", "-b", "media", cwd=d)
    sh("git", "add", nama, cov, cwd=d)
    sh("git", "-c", "user.name=valu-reels-bot", "-c", "user.email=actions@users.noreply.github.com", "commit", "-q", "-m", "media " + nama, cwd=d)
    remote = sh("git", "remote", "get-url", "origin", cwd=ROOT)
    # kredensial checkout Actions ada di config repo utama (extraheader), bukan di repo sementara
    hdr = subprocess.run(["git", "config", "--get", "http.https://github.com/.extraheader"], cwd=ROOT, text=True,
                         capture_output=True).stdout.strip()
    sh("git", *(["-c", f"http.https://github.com/.extraheader={hdr}"] if hdr else []), "push", "-q", "-f", remote, "media:media", cwd=d)
    return f"https://raw.githubusercontent.com/{REPO}/media/{nama}", f"https://raw.githubusercontent.com/{REPO}/media/{cov}"


def kirim_tiktok(od, rec):
    """Posting ke TikTok; hasil atau galat dicatat di rec. Tidak melempar galat."""
    if not tiktok.aktif():
        return
    try:
        cap = open(os.path.join(od, "caption.txt")).read().strip()
        h = tiktok.posting_video(os.path.join(od, "video.mp4"), cap, os.path.join(od, "cover.jpg"))
        rec.update(tiktok_id=h["post_id"], tiktok_url=h["url"], tiktok_privasi=h["privasi"], tiktok_status=h["status"],
                   tiktok_terbit=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
        print("TikTok:", h["status"], h["privasi"], h["url"] or h["publish_id"])
    except Exception as e:  # noqa: BLE001
        rec["tiktok_status"] = "gagal: " + str(e)[:200]
        print("TikTok gagal:", e, file=sys.stderr)


def tiktok_saja(od):
    meta = json.load(open(os.path.join(od, "meta.json")))
    rec = next((r for r in belajar.riwayat() if r["id"] == meta["id"]), None)
    if rec is None:
        sys.exit(f"{meta['id']} belum ada di riwayat")
    if rec.get("tiktok_id") or str(rec.get("tiktok_status", "")).startswith(("PUBLISH", "SEND_TO_USER_INBOX")):
        print(meta["id"], "sudah di TikTok:", rec.get("tiktok_url")); return
    if not tiktok.aktif():
        sys.exit("TIKTOK_CLIENT_KEY/SECRET tidak ada")
    kirim_tiktok(od, rec)
    belajar.tambah_riwayat(rec)
    if str(rec.get("tiktok_status", "")).startswith("gagal"):
        sys.exit(1)


def main(od):
    meta = json.load(open(os.path.join(od, "meta.json")))
    if str(meta.get("suara", "")).startswith("chirp") and os.environ.get("IZINKAN_CHIRP", "0") != "1":
        print(f"{meta.get('id')}: suara Chirp, tidak diterbitkan (pemilik 12 Des 2026 20:09: hanya suara Orus)")
        sys.exit(0)
    import kurasi
    import mode  # gerbang pra-tayang (pemilik 27 Des 2026 18:49)
    tayang = ig.aktif()
    if mode.boom() and tayang and os.environ.get("PAKSA") != "1" and not kurasi.lulus(meta["id"]):
        if any(r["id"] == meta["id"] for r in belajar.riwayat()):
            sys.exit(f"{meta['id']} belum lulus kurasi, tidak diterbitkan")
        print(meta["id"], "belum dikurasi: disimpan sebagai draf"); tayang = False
    if not tayang:
        kurasi.batal(meta["id"])
    rec = {k: meta.get(k) for k in ("id", "tanggal", "slot", "topik", "topik_dasar", "kode", "gaya", "suara", "visual", "durasi", "pembawaan", "pola_hook", "sfx", "variasi", "seri", "waktu", "hook_skor", "sinema3d")}
    if meta.get("naskah"):  # kalimat pembuka untuk audit outlier (skill ig-audit)
        rec["hook"] = re.sub(r"\*\*", "", str((meta["naskah"][0] or [""])[0]))[:140]
    rec.update({k: meta[k] for k in ("kategori", "skor_rotasi", "pengisi", "instrumen", "kode_list", "dari_permintaan", "berita_link") if meta.get(k) is not None})  # rotasi mingguan
    if meta.get("topik_dasar") in ("harga_wajar", "bedah_kilat") and meta.get("naskah"):  # bahan variasi naskah bedah berikutnya (13 Des 2026)
        rec["naskah"] = [k for a in meta["naskah"] for k in a][:40]
    rec["hook"] = meta["naskah"][0][0].replace("**", "")
    import igskill  # draf lama ikut dibersihkan sebelum rilis, Instagram, dan TikTok
    fc = os.path.join(od, "caption.txt"); bersih = igskill.tanpa_sumber(open(fc).read())
    ubah = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "ubah_caption", meta["id"] + ".txt")
    if os.path.exists(ubah):  # caption draf yang ditulis ulang (25 Des 2026)
        bersih = igskill.tanpa_sumber(open(ubah).read()); meta["caption"] = bersih
    open(fc, "w").write(bersih + "\n")
    rec["rilis"] = rilis(od, meta)
    print("rilis:", rec["rilis"])
    if tayang:
        url, cover = url_media(od, meta)
        cap = open(os.path.join(od, "caption.txt")).read().strip(); ada = ig.sudah_tayang(cap)
        mid, link = ada[:2] if ada else ig.posting_reel(url, cap, cover_url=cover)
        rec.update(media_id=mid, permalink=link, terbit=ada[2] if ada else dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), status="terbit")
        print("terbit di Instagram:", link)
        try:  # komentar arahan cek mandiri (pemilik 12 Des 2026 21:08); link hanya di komentar, bukan caption
            saham = meta.get("topik_dasar") in ("harga_wajar", "bedah_kilat") or meta.get("kode") or meta.get("kode_list")
            teks = ("Mau cek harga wajar saham lain sendiri? Buka bit.ly/valuid-app 📲" if saham else
                    "Mau cek harga wajar saham dan pantau instrumen lain sendiri? Buka bit.ly/valuid-app 📲")
            rec["komentar_arahan"] = ig.komentari(mid, teks)
            print("komentar arahan:", rec["komentar_arahan"])
        except Exception as e:  # noqa: BLE001
            print("komentar arahan gagal:", str(e)[:150])
        for kd in (meta.get("kode_list") or ([meta["kode"]] if meta.get("kode") else [])):  # permintaan: tandai dibahas + balas peminta
            try:
                import permintaan
                n = permintaan.selesai(kd, meta["id"], lambda cid, msg: ig._req("POST", f"{cid}/replies", {"message": msg}).get("id"))
                if n:
                    print(f"permintaan {kd} dibahas: {n} peminta dibalas")
            except Exception as e:  # noqa: BLE001
                print("permintaan gagal ditandai:", str(e)[:150])
    else:
        rec["status"] = "draft (menunggu kurasi)"
        print("Draf: video disimpan di Release, menunggu kurasi")
    if tayang:  # TikTok ikut gerbang posting yang sama dengan Instagram
        kirim_tiktok(od, rec)
    belajar.tambah_riwayat(rec)


if __name__ == "__main__":
    if "--tiktok-saja" in sys.argv:
        tiktok_saja(sys.argv[1])
    else:
        main(sys.argv[1])
