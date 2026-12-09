"""Info reel referensi pemilik lewat Instagram oEmbed (Graph API). python3 pipeline/ref.py URL [URL ...]
Mencetak akun pembuat dan judul; tidak menulis apa pun."""
import json
import os
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig  # noqa: E402

for u in sys.argv[1:]:
    u = u.split("?")[0]
    try:
        q = urllib.parse.urlencode({"url": u, "access_token": ig.token(), "fields": "author_name,title,thumbnail_url,provider_name"})
        with urllib.request.urlopen(f"{ig.API_FB}/instagram_oembed?{q}", timeout=60) as f:
            d = json.load(f)
        print("REF", u, json.dumps({k: d.get(k) for k in ("author_name", "title", "thumbnail_url")}, ensure_ascii=False))
    except Exception as e:  # noqa: BLE001
        body = getattr(e, "read", lambda: b"")()[:300]
        print("REF", u, "GAGAL", type(e).__name__, body)
