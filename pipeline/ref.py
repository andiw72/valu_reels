"""Info reel referensi dari link Instagram (oEmbed): akun, caption, thumbnail. python3 pipeline/ref.py URL [URL ...]"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig  # noqa: E402

for u in sys.argv[1:]:
    u = u.split("?")[0]
    try:
        d = ig._req("GET", "instagram_oembed", {"url": u, "fields": "author_name,title,thumbnail_url,thumbnail_width,thumbnail_height"},
                    base=ig.API_FB)
        print(json.dumps({"url": u, **d}, ensure_ascii=False))
    except Exception as e:  # noqa: BLE001
        print(u, "gagal:", str(e)[:300])
