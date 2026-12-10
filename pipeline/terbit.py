"""Terbitkan hasil produksi: simpan di GitHub Release (arsip, bisa diunduh), lalu posting ke Instagram bila IG_TOKEN ada.
Posting tanpa persetujuan manual (keputusan pemilik 9 Des 2026). Catat ke data/riwayat.jsonl.

python3 pipeline/terbit.py out/<id>
Video untuk Instagram diambil dari branch `media` (satu commit, ditimpa tiap posting) lewat raw.githubusercontent.com,
karena Meta mengambil file lewat URL publik langsung.
"""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import belajar  # noqa: E402
import ig  # noqa: E402

REPO = os.environ.get("GITHUB_REPOSITORY", "andiw72/valu_reels")


def sh(*a, **kw):
    return subprocess.run(a, check=True, text=True, capture_output=True, **kw).stdout.strip()


def rilis(od, meta):
    tag = "reel-" + meta["id"]
    subprocess.run(["gh", "release", "delete", tag, "-y", "--cleanup-tag", "-R", REPO], capture_output=True)
    sh("gh", "release", "create", tag, "-R", REPO, "--title", f"{meta['id']} {meta['topik']}", "--notes-file", os.path.join(od, "caption.txt"),
       os.path.join(od, "video.mp4"), os.path.join(od, "cover.jpg"), os.path.join(od, "caption.txt"), os.path.join(od, "meta.json"))
    return f"https://github.com/{REPO}/releases/tag/{tag}"


def url_media(od, meta):
    """Taruh video di branch media (orphan, force) dan kembalikan URL raw langsung (tanpa redirect)."""
    nama = f"{meta['id']}.mp4"; d = tempfile.mkdtemp()
    shutil.copy(os.path.join(od, "video.mp4"), os.path.join(d, nama))
    sh("git", "init", "-q", "-b", "media", cwd=d)
    sh("git", "add", nama, cwd=d)
    sh("git", "-c", "user.name=valu-reels-bot", "-c", "user.email=actions@users.noreply.github.com", "commit", "-q", "-m", "media " + nama, cwd=d)
    remote = sh("git", "remote", "get-url", "origin", cwd=ROOT)
    # kredensial checkout Actions ada di config repo utama (extraheader), bukan di repo sementara
    hdr = subprocess.run(["git", "config", "--get", "http.https://github.com/.extraheader"], cwd=ROOT, text=True,
                         capture_output=True).stdout.strip()
    sh("git", *(["-c", f"http.https://github.com/.extraheader={hdr}"] if hdr else []), "push", "-q", "-f", remote, "media:media", cwd=d)
    return f"https://raw.githubusercontent.com/{REPO}/media/{nama}"


def main(od):
    meta = json.load(open(os.path.join(od, "meta.json")))
    rec = {k: meta.get(k) for k in ("id", "tanggal", "slot", "topik", "topik_dasar", "kode", "gaya", "suara", "visual", "durasi")}
    rec["hook"] = meta["naskah"][0][0].replace("**", "")
    rec["rilis"] = rilis(od, meta)
    print("rilis:", rec["rilis"])
    if ig.aktif():
        url = url_media(od, meta)
        mid, link = ig.posting_reel(url, open(os.path.join(od, "caption.txt")).read().strip())
        rec.update(media_id=mid, permalink=link, terbit=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), status="terbit")
        print("terbit di Instagram:", link)
    else:
        rec["status"] = "draft (IG_TOKEN belum ada)"
        print("IG_TOKEN belum ada: video disimpan di Release saja")
    belajar.tambah_riwayat(rec)


if __name__ == "__main__":
    main(sys.argv[1])
