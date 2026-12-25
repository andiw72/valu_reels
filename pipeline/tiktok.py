"""TikTok Content Posting API (Direct Post): posting video @valu.id dari pipeline, tanpa Metricool (paket gratis tanpa API).

Env (GitHub Secrets): TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, ARSIP_TOKEN.
Token: refresh token TikTok berganti tiap refresh (rotasi) dan berlaku 180 hari; token akses 2 jam.
Refresh token terbaru disimpan di Supabase IHSG (koleksi pribadi, id tiktok), tidak di repo dan tidak dicetak ke log (repo publik).

Audit: aplikasi yang belum lolos audit TikTok hanya boleh Direct Post ke AKUN privat (`unaudited_client_can_only_post_to_private_accounts`;
uji 10 Des 2026, juga untuk SELF_ONLY). @valu.id akun publik, jadi modul ini turun ke Upload API (inbox): video dikirim ke inbox
TikTok pemilik dan pemilik menyelesaikan posting di aplikasi TikTok. Setelah audit lolos, Direct Post publik berjalan otomatis.

python3 pipeline/tiktok.py url <redirect_uri>          cetak URL izin (sekali, dibuka pemilik akun)
python3 pipeline/tiktok.py tukar <kode> <redirect_uri> tukar kode izin jadi token, simpan di Supabase
python3 pipeline/tiktok.py cek                         refresh token + info kreator (uji koneksi)
python3 pipeline/tiktok.py posting out/<id>            posting video.mp4 + caption.txt
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://open.tiktokapis.com/v2"
AUTH = "https://www.tiktok.com/v2/auth/authorize/"
SCOPE = "user.info.basic,video.publish,video.upload"
USERNAME = "valu.id"
SUPA = "https://ombpfrcphvcfkmytgrih.supabase.co"
SUPA_KEY = "sb_publishable_NO1kvExavFNtoIx70hYeEg_ERCnrLxp"
MB = 1024 * 1024


JEDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "tiktok_jeda")


def aktif():
    """Posting TikTok jalan bila kunci ada dan file data/tiktok_jeda tidak ada (jeda atas permintaan pemilik)."""
    if os.path.exists(JEDA):
        print("TikTok dijeda (data/tiktok_jeda): lewati")
        return False
    return bool(os.environ.get("TIKTOK_CLIENT_KEY", "").strip() and os.environ.get("TIKTOK_CLIENT_SECRET", "").strip())


def _rpc(fn, body):
    r = urllib.request.Request(f"{SUPA}/rest/v1/rpc/{fn}", data=json.dumps(body).encode(), method="POST",
                               headers={"apikey": SUPA_KEY, "Authorization": "Bearer " + SUPA_KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.load(f)


def _baca_simpan():
    return _rpc("baca_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "tiktok"}) or {}


def _simpan(tok):
    _rpc("tulis_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "tiktok", "p_merge": False,
                       "p_data": {"refresh_token": tok["refresh_token"], "open_id": tok.get("open_id"),
                                  "scope": tok.get("scope"), "refresh_kedaluwarsa_detik": tok.get("refresh_expires_in"),
                                  "kunci": os.environ["TIKTOK_CLIENT_KEY"].strip()[-6:],
                                  "upd": dt.datetime.now(dt.timezone.utc).isoformat()}})


def _token_req(data):
    data = {"client_key": os.environ["TIKTOK_CLIENT_KEY"].strip(), "client_secret": os.environ["TIKTOK_CLIENT_SECRET"].strip(), **data}
    r = urllib.request.Request(f"{API}/oauth/token/", data=urllib.parse.urlencode(data).encode(), method="POST",
                               headers={"Content-Type": "application/x-www-form-urlencoded", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            d = json.load(f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"TikTok oauth: HTTP {e.code} {e.read()[:300]!r}") from None
    if "access_token" not in d:
        raise RuntimeError(f"TikTok oauth gagal: {d.get('error')} {d.get('error_description')}")
    return d


def url_izin(redirect_uri):
    q = {"client_key": os.environ["TIKTOK_CLIENT_KEY"].strip(), "scope": SCOPE, "response_type": "code",
         "redirect_uri": redirect_uri, "state": "valu" + str(int(time.time()))}
    return AUTH + "?" + urllib.parse.urlencode(q)


def tukar(kode, redirect_uri):
    tok = _token_req({"code": urllib.parse.unquote(kode), "grant_type": "authorization_code", "redirect_uri": redirect_uri})
    _simpan(tok)
    print("izin TikTok tersimpan di Supabase; scope:", tok.get("scope"), "; refresh berlaku", tok.get("refresh_expires_in"), "detik")


_AKSES = None


def akses():
    """Token akses baru dari refresh token tersimpan; refresh token pengganti langsung disimpan (rotasi)."""
    global _AKSES
    if _AKSES:
        return _AKSES
    s = _baca_simpan()
    if not s.get("refresh_token"):
        raise RuntimeError("belum ada izin TikTok: jalankan workflow tiktok-izin")
    if s.get("kunci") and s["kunci"] != os.environ["TIKTOK_CLIENT_KEY"].strip()[-6:]:
        raise RuntimeError("izin TikTok tersimpan milik client key lain (mis. sandbox): jalankan ulang workflow tiktok-izin")
    tok = _token_req({"grant_type": "refresh_token", "refresh_token": s["refresh_token"]})
    _simpan(tok)
    _AKSES = tok["access_token"]
    return _AKSES


def _api(path, body):
    r = urllib.request.Request(f"{API}/{path}", data=json.dumps(body).encode(), method="POST",
                               headers={"Authorization": "Bearer " + akses(), "Content-Type": "application/json; charset=UTF-8"})
    try:
        with urllib.request.urlopen(r, timeout=120) as f:
            d = json.load(f)
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read())
        except Exception:  # noqa: BLE001
            raise RuntimeError(f"TikTok {path}: HTTP {e.code}") from None
    err = d.get("error") or {}
    if err.get("code") not in (None, "", "ok"):
        raise TikTokError(err.get("code"), f"TikTok {path}: {err.get('code')} {err.get('message')}")
    return d.get("data") or {}


class TikTokError(RuntimeError):
    def __init__(self, kode, pesan):
        super().__init__(pesan)
        self.kode = kode


def kreator():
    return _api("post/publish/creator_info/query/", {})


def _rencana_potong(ukuran):
    """Aturan Media Transfer TikTok: potongan 5-64 MB, potongan terakhir boleh sampai 128 MB; file < 64 MB dikirim utuh."""
    if ukuran <= 64 * MB:
        return ukuran, 1
    c = 10 * MB
    return c, ukuran // c  # sisa ikut potongan terakhir


def _init_inbox(ukuran, potong, jumlah):
    return _api("post/publish/inbox/video/init/", {"source_info": {
        "source": "FILE_UPLOAD", "video_size": ukuran, "chunk_size": potong, "total_chunk_count": jumlah}})


def _init(caption, privasi, ukuran, potong, jumlah, info, cover_ms=1200):
    pi = {"title": caption[:2200], "privacy_level": privasi, "disable_comment": bool(info.get("comment_disabled")),
          "disable_duet": bool(info.get("duet_disabled")), "disable_stitch": bool(info.get("stitch_disabled")),
          "video_cover_timestamp_ms": cover_ms, "is_aigc": True}
    return _api("post/publish/video/init/", {"post_info": pi, "source_info": {
        "source": "FILE_UPLOAD", "video_size": ukuran, "chunk_size": potong, "total_chunk_count": jumlah}})


def _unggah(url, path, ukuran, potong, jumlah):
    with open(path, "rb") as f:
        for i in range(jumlah):
            a = i * potong
            b = ukuran - 1 if i == jumlah - 1 else a + potong - 1
            f.seek(a); isi = f.read(b - a + 1)
            r = urllib.request.Request(url, data=isi, method="PUT", headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(isi)), "Content-Range": f"bytes {a}-{b}/{ukuran}"})
            try:
                urllib.request.urlopen(r, timeout=300).read()
            except urllib.error.HTTPError as e:
                raise RuntimeError(f"TikTok unggah potongan {i + 1}/{jumlah}: HTTP {e.code} {e.read()[:200]!r}") from None


def video_bercover(path, cover, keluar=None):
    """Sisipkan gambar cover (sama dengan cover Instagram) sebagai frame pertama (1 frame) supaya cover TikTok = cover IG.
    API TikTok tidak menerima gambar cover terpisah; cover dipilih dari frame (video_cover_timestamp_ms=0)."""
    import subprocess
    keluar = keluar or os.path.splitext(path)[0] + "_tiktok.mp4"
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip() or "30/1"
    import re
    m = re.search(r"(\d+)\s*/\s*(\d+)", fps) or re.search(r"(\d+)()", fps)
    n, d = int(m.group(1)), int(m.group(2) or 1); fps = f"{n}/{d}"; dur = d / n
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", fps, "-t", f"{dur:.4f}", "-i", cover, "-i", path,
                    "-f", "lavfi", "-t", f"{dur:.4f}", "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p[c];"
                    "[1:v]scale=1080:1920,setsar=1,format=yuv420p[v];[1:a]aresample=48000,aformat=channel_layouts=stereo[a];"
                    "[c][2:a][v][a]concat=n=2:v=1:a=1[ov][oa]",
                    "-map", "[ov]", "-map", "[oa]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "4500k", "-bufsize", "4500k", "-r", fps,
                    # 26 Des 2026: draf inbox terpotong dan rusak di tengah pada reel berat (WIFI, BMRI, reksa dana) padahal berkasnya utuh. Dugaan: editor
                    # aplikasi TikTok tersendat pada keyframe jarang (8,3 dtk). Keyframe tiap 1 detik, tanpa B-frame, laju dibatasi.
                    "-g", str(round(n / d)), "-keyint_min", str(round(n / d)), "-sc_threshold", "0", "-bf", "0",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", keluar], check=True)
    return keluar


def posting_video(path, caption, cover=None):
    """Posting video. Kembalikan dict: publish_id, privasi, status, post_id, url.
    cover: gambar cover Instagram; disisipkan sebagai frame pertama dan dipakai sebagai cover TikTok."""
    cover_ms = 1200
    if cover and os.path.exists(cover):
        path = video_bercover(path, cover); cover_ms = 0
    info = kreator()
    pilihan = info.get("privacy_level_options") or []
    ukuran = os.path.getsize(path)
    if info.get("max_video_post_duration_sec"):
        print("batas durasi kreator:", info["max_video_post_duration_sec"], "detik")
    potong, jumlah = _rencana_potong(ukuran)
    privasi = "PUBLIC_TO_EVERYONE" if not pilihan or "PUBLIC_TO_EVERYONE" in pilihan else pilihan[0]
    try:
        d = _init(caption, privasi, ukuran, potong, jumlah, info, cover_ms)
    except TikTokError as e:
        if e.kode != "unaudited_client_can_only_post_to_private_accounts":
            raise
        print("aplikasi TikTok belum diaudit: kirim ke inbox TikTok (pemilik menyelesaikan posting di aplikasi)")
        privasi = "INBOX"
        d = _init_inbox(ukuran, potong, jumlah)
    pid = d["publish_id"]
    _unggah(d["upload_url"], path, ukuran, potong, jumlah)
    status, post = "PROCESSING_UPLOAD", None
    for _ in range(60):  # maks ~10 menit
        time.sleep(10)
        s = _api("post/publish/status/fetch/", {"publish_id": pid})
        status = s.get("status", status)
        ids = s.get("publicaly_available_post_id") or []
        if ids:
            post = str(ids[0])
        if s.get("uploaded_bytes") and int(s["uploaded_bytes"]) != ukuran:
            print(f"TikTok: diterima {s['uploaded_bytes']} dari {ukuran} byte")
        if status == "FAILED":
            raise RuntimeError(f"TikTok gagal terbit: {s.get('fail_reason')}")
        if status == "PUBLISH_COMPLETE" or (privasi == "INBOX" and status == "SEND_TO_USER_INBOX"):
            break
    url = f"https://www.tiktok.com/@{USERNAME}/video/{post}" if post else None
    return {"publish_id": pid, "privasi": privasi, "status": status, "post_id": post, "url": url}


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "url":
        print(url_izin(a[1]))
    elif len(a) == 3 and a[0] == "tukar":
        tukar(a[1], a[2])
    elif a == ["cek"]:
        i = kreator()
        print("akun:", i.get("creator_username"), "privasi:", i.get("privacy_level_options"),
              "maks durasi:", i.get("max_video_post_duration_sec"))
    elif len(a) >= 2 and a[0] == "status":  # baca saja: status dan jumlah byte yang diterima TikTok
        for pid in a[1:]:
            try:
                r = _api("post/publish/status/fetch/", {"publish_id": pid})
                print(pid, {k: r.get(k) for k in ("status", "uploaded_bytes", "downloaded_bytes", "fail_reason")})
            except RuntimeError as e:
                print(pid, "gagal dibaca:", str(e)[:160])
    elif len(a) == 2 and a[0] == "posting":
        od = a[1]
        print(json.dumps(posting_video(os.path.join(od, "video.mp4"), open(os.path.join(od, "caption.txt")).read().strip(), os.path.join(od, "cover.jpg"))))
    else:
        sys.exit(__doc__)
