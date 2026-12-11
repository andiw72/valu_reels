"""Sementara: cek ketersediaan seri yield di Stooq dan FRED dari runner Actions."""
import urllib.request
UA = {"User-Agent": "Mozilla/5.0 (valu-reels; edukasi)"}
for u in ["https://stooq.com/q/d/l/?s=10idy.b&i=d", "https://stooq.com/q/d/l/?s=1idy.b&i=d", "https://stooq.com/q/d/l/?s=5idy.b&i=d",
          "https://stooq.com/q/d/l/?s=2idy.b&i=d", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=IRLTLT01IDM156N",
          "https://fred.stlouisfed.org/graph/fredgraph.csv?id=INTDSRIDM193N", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=IRSTCI01IDM156N"]:
    try:
        t = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode()
        ls = t.strip().splitlines(); print("OK", u, len(ls), ls[:1], ls[-2:])
    except Exception as e:
        print("GAGAL", u, e)
