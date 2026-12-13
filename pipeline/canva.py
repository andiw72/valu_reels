"""Canva Craft (Image generation API, preview): cadangan gambar setelah Cloudflare, sebelum foto stok (pemilik 13 Des 2026 17:02).

Env (GitHub Secrets): CANVA_CLIENT_ID, CANVA_CLIENT_SECRET, ARSIP_TOKEN.
OAuth dengan PKCE atas nama akun Canva pemilik, scope asset:read asset:write. Refresh token Canva sekali pakai (rotasi): yang terbaru
disimpan di Supabase IHSG (koleksi pribadi, id canva), tidak di repo dan tidak dicetak ke log (repo publik).
Tiap gambar memotong kredit AI akun Canva; kredit habis = HTTP 402 credit_quota_exceeded, rantai gambar turun ke foto stok.

python3 pipeline/canva.py url            buat code_verifier (disimpan di Supabase) dan cetak URL izin (dibuka pemilik sekali)
python3 pipeline/canva.py tukar <url>    tukar code dari URL setelah izin (atau code saja), simpan token
python3 pipeline/canva.py cek            refresh token + kapabilitas akun (uji koneksi)
python3 pipeline/canva.py uji            satu gambar contoh ke uji-canva.jpg
"""
import base64
import datetime as dt
import hashlib
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.canva.com/rest/v1"
AUTH = "https://www.canva.com/api/oauth/authorize"
SCOPE = "asset:read asset:write"
REDIRECT = os.environ.get("CANVA_REDIRECT", "http://127.0.0.1:8765/callback")
MODEL = os.environ.get("CANVA_MODEL", "craft_v1_2k")
SUPA = "https://ombpfrcphvcfkmytgrih.supabase.co"
SUPA_KEY = "sb_publishable_NO1kvExavFNtoIx70hYeEg_ERCnrLxp"


def aktif():
    return bool(os.environ.get("CANVA_CLIENT_ID", "").strip() and os.environ.get("CANVA_CLIENT_SECRET", "").strip()
                and os.environ.get("ARSIP_TOKEN"))


def _rpc(fn, body):
    r = urllib.request.Request(f"{SUPA}/rest/v1/rpc/{fn}", data=json.dumps(body).encode(), method="POST",
                               headers={"apikey": SUPA_KEY, "Authorization": "Bearer " + SUPA_KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.load(f)


def _baca():
    return _rpc("baca_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "canva"}) or {}


def _tulis(data, gabung=False):
    _rpc("tulis_dok", {"p_token": os.environ["ARSIP_TOKEN"], "p_koleksi": "pribadi", "p_id": "canva", "p_merge": gabung,
                       "p_data": {**data, "kunci": os.environ["CANVA_CLIENT_ID"].strip()[-6:],
                                  "upd": dt.datetime.now(dt.timezone.utc).isoformat()}})


def _token(form):
    basic = base64.b64encode(f"{os.environ['CANVA_CLIENT_ID'].strip()}:{os.environ['CANVA_CLIENT_SECRET'].strip()}".encode()).decode()
    r = urllib.request.Request(f"{API}/oauth/token", data=urllib.parse.urlencode(form).encode(), method="POST",
                               headers={"Authorization": "Basic " + basic, "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            d = json.load(f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Canva oauth: HTTP {e.code} {e.read()[:300]!r}") from None
    if "access_token" not in d:
        raise RuntimeError(f"Canva oauth gagal: {d.get('error')} {d.get('error_description')}")
    return d


def url_izin():
    ver = secrets.token_urlsafe(64)[:96]
    chal = base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).decode().rstrip("=")
    st = secrets.token_urlsafe(16)
    _tulis({"verifier": ver, "state": st}, gabung=True)  # gabung: izin lama tetap ada sampai izin baru ditukar
    q = {"code_challenge": chal, "code_challenge_method": "s256", "scope": SCOPE, "response_type": "code",
         "client_id": os.environ["CANVA_CLIENT_ID"].strip(), "state": st, "redirect_uri": REDIRECT}
    return AUTH + "?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)


def tukar(teks):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(teks).query) if "code=" in teks else {}
    kode = q.get("code", [teks.strip()])[0]
    s = _baca()
    if not s.get("verifier"):
        raise RuntimeError("belum ada code_verifier: jalankan dulu mode url")
    if q.get("state") and s.get("state") and q["state"][0] != s["state"]:
        raise RuntimeError("state tidak cocok: buat ulang URL izin")
    tok = _token({"grant_type": "authorization_code", "code": kode, "code_verifier": s["verifier"], "redirect_uri": REDIRECT})
    _tulis({"refresh_token": tok["refresh_token"], "scope": tok.get("scope")})
    print("izin Canva tersimpan di Supabase; scope:", tok.get("scope"))


_AKSES = {}


def akses():
    """Token akses (berlaku singkat) dari refresh token tersimpan; refresh token pengganti langsung disimpan (rotasi)."""
    if _AKSES.get("t") and time.time() < _AKSES["sampai"]:
        return _AKSES["t"]
    s = _baca()
    if not s.get("refresh_token"):
        raise RuntimeError("belum ada izin Canva: jalankan workflow canva-izin")
    if s.get("kunci") and s["kunci"] != os.environ["CANVA_CLIENT_ID"].strip()[-6:]:
        raise RuntimeError("izin Canva tersimpan milik client lain: jalankan ulang workflow canva-izin")
    tok = _token({"grant_type": "refresh_token", "refresh_token": s["refresh_token"]})
    _tulis({"refresh_token": tok["refresh_token"], "scope": tok.get("scope")})
    _AKSES.update(t=tok["access_token"], sampai=time.time() + int(tok.get("expires_in", 3600)) - 120)
    return _AKSES["t"]


def _api(metode, path, body=None):
    r = urllib.request.Request(f"{API}{path}", data=json.dumps(body).encode() if body is not None else None, method=metode,
                               headers={"Authorization": "Bearer " + akses(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=120) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Canva {path}: HTTP {e.code} {e.read()[:300]!r}") from None


def gambar(prompt, path, potong):
    """Satu gambar Canva Craft potret 1:2, diunduh lalu dipotong ke 1080x1920 dengan fungsi `potong(data, path)`."""
    import uuid
    j = _api("POST", "/image-generations", {"prompt": prompt[:10000], "idempotency_key": str(uuid.uuid4()), "model": MODEL,
                                             "aspect_ratio": "portrait_1_2", "asset_upload": {"type": "none"}})["job"]
    t0 = time.time()
    while j.get("status") == "in_progress" and time.time() - t0 < 240:
        time.sleep(4)
        j = _api("GET", f"/image-generations/{j['id']}")["job"]
    if j.get("status") != "success":
        raise RuntimeError(f"Canva gagal: {j.get('status')} {j.get('error')}")
    url = j["result"]["image"]["url"]
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "valu-reels"}), timeout=120) as f:
        potong(f.read(), path)
    return "canva:" + MODEL


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["url"]:
        print("Buka URL ini, setujui, lalu salin alamat lengkap dari address bar (halaman error 127.0.0.1 itu wajar):")
        print(url_izin())
    elif len(a) == 2 and a[0] == "tukar":
        tukar(a[1])
    elif a == ["cek"]:  # kapabilitas butuh scope profile:read (tidak diminta); cukup cek token bisa diperbarui
        akses(); print("token Canva bisa diperbarui")
    elif a == ["uji"]:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import gambar as g
        print("dipakai:", gambar("Cinematic photograph, vertical, warm golden light, realistic, no text: an Indonesian traditional "
                                 "market stall at dusk with sacks of rice", "uji-canva.jpg", g._potong))
    else:
        sys.exit(__doc__)
