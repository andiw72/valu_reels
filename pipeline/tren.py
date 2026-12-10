"""Ikut tren: momen kalender (Harbolnas, gajian, THR, akhir tahun, dll.) dan topik yang sedang ramai
(Google Trends harian Indonesia + Google News ekonomi). Keputusan pemilik 10 Des 2026.

Prinsip: angka hanya dari judul berita yang terbaca; isi reel tren berupa tips umum, bukan klaim fakta baru.
"""
import datetime as dt
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WIB = dt.timezone(dt.timedelta(hours=7))
FEED = ["https://trends.google.com/trending/rss?geo=ID",
        "https://news.google.com/rss/search?q=(ekonomi%20OR%20keuangan%20OR%20rupiah%20OR%20saham%20OR%20pinjol%20OR%20harga)%20when:1d&hl=id&gl=ID&ceid=ID:id"]

# Momen tahunan: (bulan, tanggal, nama, sudut cerita, topik yang cocok). Dipakai 3 hari sebelum sampai hari H.
MOMEN = [
    (1, 1, "tahun baru", "resolusi keuangan tahun baru", ["checklist", "target_tabungan"]),
    (2, 14, "Valentine", "kado dan budget pasangan", ["jajan_harian", "anggaran_503020"]),
    (3, 31, "batas lapor SPT", "rapikan keuangan sebelum lapor pajak", ["checklist"]),
    (9, 9, "promo 9.9", "godaan checkout promo", ["cicilan_flat", "checklist"]),
    (10, 10, "promo 10.10", "godaan checkout promo", ["cicilan_flat", "checklist"]),
    (11, 11, "promo 11.11", "godaan checkout promo", ["cicilan_flat", "checklist"]),
    (12, 12, "Harbolnas 12.12", "checkout diskon tapi pakai cicilan atau paylater", ["cicilan_flat", "checklist", "jajan_harian"]),
    (12, 25, "Natal dan libur akhir tahun", "budget liburan akhir tahun", ["anggaran_503020", "dana_darurat"]),
]


def momen(tgl=None):
    tgl = tgl or dt.datetime.now(WIB).date()
    for b, h, nama, sudut, topik in MOMEN:
        for th in (tgl.year, tgl.year + 1):
            t = dt.date(th, b, h)
            if 0 <= (t - tgl).days <= 3:
                return {"nama": nama, "tanggal": t.isoformat(), "sudut": sudut, "topik": topik, "hari_lagi": (t - tgl).days}
    # gajian: tanggal 25 sampai akhir bulan
    if tgl.day >= 24:
        return {"nama": "gajian", "tanggal": tgl.isoformat(), "sudut": "gaji baru masuk, langsung dibagi sebelum habis",
                "topik": ["anggaran_503020", "checklist"], "hari_lagi": 0}
    return None


def judul_tren():
    out = []
    for u in FEED:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 valu-reels"})
            with urllib.request.urlopen(req, timeout=30) as f:
                root = ET.fromstring(f.read())
            for it in root.iter("item"):
                t = (it.findtext("title") or "").strip()
                if t:
                    out.append(t)
        except Exception as e:  # noqa: BLE001
            print("feed gagal:", u[:60], type(e).__name__)
    return out[:80]


def pilih_tren():
    """Satu tren yang paling relevan dengan keuangan pribadi, atau None. Hasil disimpan di data/tren.json (sekali sehari)."""
    path = os.path.join(ROOT, "data", "tren.json"); hari = dt.datetime.now(WIB).date().isoformat()
    if os.path.exists(path):
        d = json.load(open(path))
        if d.get("tanggal") == hari:
            return d.get("tren")
    import gemini
    jud = judul_tren(); tren = None
    if jud:
        p = f"""Dari judul tren dan berita Indonesia hari ini, pilih SATU yang paling ramai dan bisa dikaitkan dengan keuangan pribadi
(belanja, cicilan, gaji, harga kebutuhan, tabungan, investasi, penipuan keuangan). Abaikan politik, kriminal, duka, gosip, dan SARA.
Bila tidak ada yang cocok, jawab {{"tren": null}}.

Judul:
{json.dumps(jud, ensure_ascii=False, indent=0)}

Jawab JSON: {{"tren": {{"judul_asli": "...", "kata_kunci": "maks 18 karakter", "sudut": "kaitan dengan keuangan pribadi, satu kalimat",
"poin": ["tips umum 1 (maks 34 karakter)", "tips 2", "tips 3"], "tanya": "pertanyaan ajakan komentar, pakai kata kamu, maks 45 karakter", "skor": 1-10}}}}
Tips harus umum dan aman, tanpa angka, tanpa merek, tanpa saran beli/jual saham. Bahasa santai, pakai "kamu", bukan "Anda"."""
        try:
            _, t = gemini.tanya(p, as_json=True, temperature=0.4)
            tren = json.loads(t).get("tren")
            if tren and (int(tren.get("skor") or 0) < 7 or len(tren.get("poin") or []) < 3):
                tren = None
        except Exception as e:  # noqa: BLE001
            print("pilih tren gagal:", str(e)[:200])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump({"tanggal": hari, "tren": tren, "jumlah_judul": len(jud)}, open(path, "w"), ensure_ascii=False, indent=1)
    return tren


if __name__ == "__main__":
    print(momen()); print(json.dumps(pilih_tren(), ensure_ascii=False, indent=1))
