"""Riset peer: reel akun keuangan lain (Business Discovery Instagram API, hanya akun bisnis/kreator publik).
Hasil: data/peers.json dan data/peers.md (hook dan format yang paling banyak interaksinya), dipakai playbook naskah.

python3 pipeline/peers.py        (daftar akun di data/peers.txt, satu username per baris)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import ig  # noqa: E402

DATA = os.path.join(ROOT, "data")


def ambil(user, n=30):
    me = ig.IG_USER_ID if ig.jenis() == "fb" else ig.akun()["user_id"]
    f = (f"business_discovery.username({user}){{username,followers_count,media_count,"
         f"media.limit({n}){{caption,like_count,comments_count,timestamp,media_type,media_product_type,permalink}}}}")
    d = ig._req("GET", me, {"fields": f})["business_discovery"]
    return d


def main():
    users = [x.strip().lstrip("@") for x in open(os.path.join(DATA, "peers.txt")) if x.strip() and not x.startswith("#")]
    semua, akun = [], {}
    for u in users:
        try:
            d = ambil(u)
        except Exception as e:  # noqa: BLE001
            print("lewat", u, str(e)[:120]); continue
        fol = d.get("followers_count") or 1
        akun[u] = {"followers": fol, "media": d.get("media_count")}
        for m in (d.get("media") or {}).get("data", []):
            if m.get("media_product_type") != "REELS":
                continue
            eng = (m.get("like_count") or 0) + 3 * (m.get("comments_count") or 0)
            cap = (m.get("caption") or "").strip()
            semua.append({"akun": u, "hook": cap.split("\n")[0][:140], "eng": eng, "eng_per_1k": round(eng / fol * 1000, 2),
                          "tgl": m.get("timestamp", "")[:10], "link": m.get("permalink")})
    semua.sort(key=lambda r: -r["eng_per_1k"])
    json.dump({"akun": akun, "reel": semua[:200]}, open(os.path.join(DATA, "peers.json"), "w"), ensure_ascii=False, indent=1)
    L = ["# Riset peer (reel dengan interaksi per 1.000 pengikut tertinggi)", ""]
    for r in semua[:25]:
        L.append(f"- @{r['akun']} ({r['tgl']}, {r['eng_per_1k']}/1k): {r['hook']}")
    open(os.path.join(DATA, "peers.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:15]))


if __name__ == "__main__":
    main()
