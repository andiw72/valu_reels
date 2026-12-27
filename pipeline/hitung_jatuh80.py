"""Berapa saham BEI yang sudah jatuh 80% dari puncaknya lalu harganya masih terbelah dua lagi? Keluaran data/jatuh80.json. Dipakai topik jatuh_80.

Harga penutupan harian Yahoo sejak awal data (disesuaikan pemecahan saham), semua kode yang masih tercatat (data/kode_idx.txt). "Beli" = penutupan pertama
yang <= 20% dari penutupan tertinggi sebelumnya, minimal 60 hari data. Sesudah itu: mana yang lebih dulu, tinggal separuh atau naik dua kali lipat.
Gerak sehari di luar 0,55-1,9x dianggap aksi korporasi yang belum disesuaikan: hitungan dimulai ulang dari hari itu.
Batas: saham yang sudah dihapus dari bursa tidak ada di daftar, jadi angka sebenarnya kemungkinan lebih buruk. Harga terendah reguler Rp50, jadi saham di bawah
Rp100 sulit terbelah dua; kelompok harga beli >= Rp100 dihitung terpisah."""
import concurrent.futures
import json
import os
import statistics
import time
import urllib.request

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def ambil(kode):
    for coba in range(4):
        try:
            u = f"https://query1.finance.yahoo.com/v8/finance/chart/{kode}.JK?period1=0&period2={int(time.time())}&interval=1d"
            r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())["chart"]["result"][0]
            return kode, [(t, c) for t, c in zip(r.get("timestamp") or [], r["indicators"]["quote"][0].get("close") or []) if c and c > 0]
        except Exception as e:  # noqa: BLE001
            galat = e; time.sleep(3 * (coba + 1))
    print("gagal", kode, str(galat)[:80], flush=True)
    return kode, None


def potong(h):
    """Pecah deret di gerak sehari yang mustahil (aksi korporasi belum disesuaikan)."""
    S, a = [], 0
    for i in range(1, len(h)):
        if not 0.55 <= h[i][1] / h[i - 1][1] <= 1.9:
            S.append(h[a:i]); a = i
    return S + [h[a:]]


def lanjut(seg, i):
    """Sesudah beli di hari i: ('separuh'|'dobel'|'belum', hari kalender sampai kejadian, separuh kapan pun)."""
    p, dulu, kapan, pernah = seg[i][1], None, None, False
    for t, c in seg[i + 1:]:
        if c <= p / 2:
            pernah = True
        if dulu is None and (c <= p / 2 or c >= 2 * p):
            dulu, kapan = ("separuh" if c <= p / 2 else "dobel"), (t - seg[i][0]) / 86400
    return dulu or "belum", kapan, pernah, (seg[-1][0] - seg[i][0]) / 86400


def beli(seg, ambang):
    puncak = 0
    for i, (_, c) in enumerate(seg):
        puncak = max(puncak, c)
        if i >= 60 and c <= ambang * puncak:
            return i
    return None


def ringkas(X):
    n = len(X); k = {a: sum(x[1] == a for x in X) for a in ("separuh", "dobel", "belum")}
    hr = [x[2] for x in X if x[1] == "separuh"]
    return {"n": n, **k, "pct_separuh_dulu": round(100 * k["separuh"] / n, 1) if n else None, "pct_dobel_dulu": round(100 * k["dobel"] / n, 1) if n else None,
            "pct_pernah_separuh": round(100 * sum(x[3] for x in X) / n, 1) if n else None, "median_hari_separuh": round(statistics.median(hr)) if hr else None}


def main():
    K = open(os.path.join(D, "kode_idx.txt")).read().split()
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        H = {k: h for k, h in ex.map(ambil, K) if h}
    out = {"kode": len(K), "terbaca": len(H), "awal": min(time.strftime("%Y-%m-%d", time.gmtime(h[0][0])) for h in H.values()), "akhir": max(time.strftime("%Y-%m-%d", time.gmtime(h[-1][0])) for h in H.values())}
    for nama, amb in (("jatuh80", .2), ("jatuh50", .5)):
        X = []
        for k, h in H.items():
            for s in potong(h):
                i = beli(s, amb)
                if i is not None:
                    d, hr, pernah, umur = lanjut(s, i); X.append((k, d, hr, pernah, s[i][1], umur, time.strftime("%Y-%m-%d", time.gmtime(s[i][0]))))
                    break
        Y = [x for x in X if x[5] >= 365]
        out[nama] = {"semua": ringkas(X), "min_1_tahun": ringkas(Y), "min_1_tahun_harga_100_ke_atas": ringkas([x for x in Y if x[4] >= 100])}
        if nama == "jatuh80":
            out["rinci"] = X
    P = []  # pembanding: saham apa pun dibeli di hari pertama tiap tahun, harga >= Rp100, minimal setahun ke depan
    for k, h in H.items():
        for s in potong(h):
            th = None
            for i, (t, c) in enumerate(s):
                y = time.gmtime(t).tm_year
                if y != th:
                    th = y
                    if c >= 100 and s[-1][0] - t >= 365 * 86400:
                        d, hr, pernah, umur = lanjut(s, i); P.append((k, d, hr, pernah))
    out["pembanding_awal_tahun_harga_100_ke_atas"] = ringkas(P)
    json.dump(out, open(os.path.join(D, "jatuh80.json"), "w"), indent=0)
    print(json.dumps({k: v for k, v in out.items() if k != "rinci"}, indent=1)); print(out["rinci"][:12])


if __name__ == "__main__":
    main()
