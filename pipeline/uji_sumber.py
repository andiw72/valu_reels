"""Sementara: cek RSS berita ekonomi dan isi artikel dari runner Actions."""
import re, urllib.request, xml.etree.ElementTree as ET
UA = {"User-Agent": "Mozilla/5.0 (valu-reels; edukasi)"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
for u in ["https://www.antaranews.com/rss/ekonomi.xml", "https://www.antaranews.com/rss/ekonomi-makro.xml", "https://www.cnbcindonesia.com/news/rss",
          "https://www.cnbcindonesia.com/market/rss", "https://www.kontan.co.id/rss", "https://rss.kontan.co.id/news/nasional",
          "https://www.bisnis.com/rss", "https://ekonomi.bisnis.com/rss", "https://www.republika.co.id/rss/ekonomi", "https://rss.tempo.co/bisnis",
          "https://www.cnnindonesia.com/ekonomi/rss", "https://www.bi.go.id/id/publikasi/ruang-media/news-release/rss.xml"]:
    try:
        root = ET.fromstring(get(u)); its = list(root.iter("item"))
        print("OK", u, len(its), [(i.findtext("title") or "")[:60] for i in its[:2]], (its[0].findtext("pubDate") if its else ""))
        if its:
            l = its[0].findtext("link"); h = get(l).decode("utf-8", "ignore")
            ps = [re.sub("<[^>]+>", "", p) for p in re.findall(r"<p[^>]*>(.*?)</p>", h, re.S)]
            print("   artikel", l[:80], len(" ".join(ps)), " ".join(ps)[:200].replace("\n", " "))
    except Exception as e:
        print("GAGAL", u, type(e).__name__, str(e)[:80])
