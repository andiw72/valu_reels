"""Instagram API (Instagram Login): posting Reel, insight, perpanjang token.

Env: IG_TOKEN (secret awal), ARSIP_TOKEN (untuk menyimpan token yang diperpanjang di Supabase IHSG, koleksi pribadi id ig),
IG_API (bawaan https://graph.instagram.com/v25.0).
Token Instagram berlaku 60 hari; `perpanjang` dijalankan mingguan dan token baru disimpan di Supabase (tidak di repo).
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_IG = "https://graph.instagram.com/v25.0"     # token Instagram Login (IGAA...)
API_FB = "https://graph.facebook.com/v25.0"      # token Facebook Login for Business / pengguna sistem (EAA...)
IG_USER_ID = os.environ.get("IG_USER_ID", "17841463869121663")  # @valu.id (ID publik akun, bukan rahasia)
SUPA = "https://ombpfrcphvcfkmytgrih.supabase.co"
SUPA_KEY = "sb_publishable_NO1kvExavFNtoIx70hYeEg_ERCnrLxp"


def _rpc(fn, body):
    r = urllib.request.Request(f"{SUPA}/rest/v1/rpc/{fn}", data=json.dumps(body).encode(), method="POST",
                               headers={"apikey": SUPA_KEY, "Authorization": "Bearer " + SUPA_KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.load(f)


def token():
    """Token terbaru: yang tersimpan di Supabase (hasil perpanjang) bila ada, selain itu secret IG_TOKEN."""
    t = os.environ.get("IG_TOKEN", "").strip()
    if os.environ.get("ARSIP_TOKEN"):
        try:
            d = _rpc("baca_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "ig"}) or {}
            if d.get("token") and d.get("asal") == t[-12:]:
                return d["token"]
        except Exception as e:  # noqa: BLE001
            print("baca token Supabase gagal:", type(e).__name__)
    return t


def aktif():
    return bool(os.environ.get("IG_TOKEN", "").strip())


def jenis():
    """'fb' untuk token Facebook (EAA...), selain itu 'ig'."""
    return "fb" if token().startswith("EAA") else "ig"


def _req(method, path, params=None, base=None):
    base = base or (API_FB if jenis() == "fb" else API_IG)
    params = {**(params or {}), "access_token": token()}
    q = urllib.parse.urlencode(params)
    url = f"{base}/{path}" if path else base
    if method in ("GET", "DELETE"):
        req = urllib.request.Request(f"{url}?{q}", method=method)
    else:
        req = urllib.request.Request(url, data=q.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Instagram API {path}: HTTP {e.code} {e.read()[:300]!r}") from None


def akun():
    if jenis() == "fb":
        d = _req("GET", IG_USER_ID, {"fields": "id,username"})
        return {"user_id": d["id"], "username": d.get("username")}
    return _req("GET", "me", {"fields": "user_id,username"})


def sudah_tayang(caption, jam=72):
    """(media_id, permalink, waktu) bila caption yang sama sudah terbit dalam `jam` terakhir. Mencegah reel ganda bila run sebelumnya mati setelah posting."""
    import datetime as dt
    rata = lambda t: " ".join((t or "").split())
    for m in _req("GET", f"{akun()['user_id']}/media", {"fields": "id,caption,permalink,timestamp", "limit": "15"}).get("data", []):
        t = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if rata(m.get("caption")) == rata(caption) and dt.datetime.now(dt.timezone.utc) - t <= dt.timedelta(hours=jam):
            return m["id"], m.get("permalink"), t.isoformat(timespec="seconds")
    return None


def posting_reel(video_url, caption, cover_ms=1200, cover_url=None):
    """Buat container REELS, tunggu FINISHED (maks 10 menit), terbitkan. Kembalikan (media_id, permalink)."""
    me = akun(); uid = me["user_id"]
    c = _req("POST", f"{uid}/media", {"media_type": "REELS", "video_url": video_url, "caption": caption,
                                      "share_to_feed": "true",
                                      **({"cover_url": cover_url} if cover_url else {"thumb_offset": str(cover_ms)})})["id"]
    for _ in range(40):
        time.sleep(15)
        st = _req("GET", c, {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {st}")
    else:
        raise RuntimeError("container tidak selesai dalam 10 menit")
    mid = _req("POST", f"{uid}/media_publish", {"creation_id": c})["id"]
    link = _req("GET", mid, {"fields": "permalink"}).get("permalink")
    return mid, link


METRIK = ["reach", "views", "saved", "shares", "likes", "comments", "total_interactions", "ig_reels_avg_watch_time",
          "ig_reels_video_view_total_time"]


def hapus(media_id):
    """Hapus reel milik akun sendiri (hanya atas permintaan pemilik)."""
    return _req("DELETE", str(media_id))


def komentari(media_id, teks):
    """Komentar dari akun sendiri di reel (arahan cek mandiri, pemilik 12 Des 2026)."""
    return _req("POST", f"{media_id}/comments", {"message": teks}).get("id")


def insight(media_id):
    out = {}
    for m in METRIK + ["reels_skip_rate"]:  # metrik satu per satu: metrik yang tidak didukung tidak menggagalkan yang lain
        try:
            d = _req("GET", f"{media_id}/insights", {"metric": m})["data"]
            v = d[0]["values"][0]["value"] if d and d[0].get("values") else (d[0].get("total_value", {}).get("value") if d else None)
            out[m] = v
        except RuntimeError as e:
            if m != "reels_skip_rate":
                print("metrik", m, "gagal:", str(e)[:120])
    return {"reach": out.get("reach"), "views": out.get("views"), "saved": out.get("saved"), "shares": out.get("shares"),
            "likes": out.get("likes"), "comments": out.get("comments"), "avg_watch_ms": out.get("ig_reels_avg_watch_time"),
            "skip_rate": out.get("reels_skip_rate"), "diambil": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}


def umur_jam(r):
    t = r.get("terbit")
    if not t:
        return 0
    return (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(t)).total_seconds() / 3600


def perpanjang():
    t = token()
    if jenis() == "fb":
        print("token Facebook (pengguna sistem): tidak kedaluwarsa, tidak perlu diperpanjang")
        return False
    r = _req("GET", "refresh_access_token", {"grant_type": "ig_refresh_token"}, base="https://graph.instagram.com")
    baru = r["access_token"]
    if os.environ.get("ARSIP_TOKEN"):
        _rpc("tulis_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "ig", "p_merge": False,
                           "p_data": {"token": baru, "asal": os.environ.get("IG_TOKEN", "").strip()[-12:],
                                      "kedaluwarsa_detik": r.get("expires_in"), "upd": dt.datetime.now(dt.timezone.utc).isoformat()}})
        print("token diperpanjang, berlaku", r.get("expires_in"), "detik; disimpan di Supabase")
    else:
        print("token diperpanjang, tapi ARSIP_TOKEN tidak ada: token baru tidak disimpan", file=sys.stderr)
    return t != baru


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["akun"]:
        print(akun())
    elif a == ["perpanjang"]:
        perpanjang()
    else:
        sys.exit(__doc__)
