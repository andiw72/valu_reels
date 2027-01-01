"""Penjaga agar pujian tidak berubah jadi template (pemilik 24 Des 2026 15:04: "kalau aku bilang bagus, kamu malah jadiin template").

Yang boleh menetap hanya PRINSIP (jelas, bersumber, bendanya memperagakan sebab). Yang harus terus berganti adalah WUJUD: alur cerita, bentuk 3D,
ruang pembuka, cara membuka. Pergantian dipilih kode dari riwayat tayang, yang paling lama tidak dipakai didahulukan, tanpa bobot dari views atau pujian.

python3 pipeline/segar.py        laporan kejenuhan 10 reel terakhir ke data/segar.md + cek naskah tulisan tangan yang kembar (keluar 1 bila kembar)
"""
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Semua alur tetap memuat inti dan sebab, jadi uji kejelasan (paham.py) berlaku sama.
ALUR = {
    "tabrakan": "Buka dengan dua fakta yang bertentangan. Ceritakan kejadiannya berurutan, lalu sebab yang mendamaikan keduanya.",
    "tebakan": "Buka dengan situasi singkat dan minta penonton menebak hasilnya. Sebut tebakan yang wajar, lalu hasil sebenarnya, lalu kenapa tebakan itu meleset.",
    "mundur": "Buka dari akibat di ujung cerita. Mundur satu langkah demi satu langkah ('sebelum itu', 'pemicunya') sampai ketemu sebab pertama.",
    "dua_orang": "Ikuti dua orang contoh (sebut 'misalnya') yang melakukan hal hampir sama tetapi hasilnya beda. Tunjukkan satu perbedaan yang menentukan.",
    "penyelidikan": "Buka dengan kejanggalan. Ajukan satu dugaan penyebab yang masuk akal, gugurkan dengan fakta, lalu tunjukkan penyebab yang benar.",
    "sisi_lain": "Ceritakan dari sudut pihak yang membuat keputusan atau yang diuntungkan. Jelaskan alasannya hanya bila ada di FAKTA, lalu akibatnya ke penonton.",
    "jejak_uang": "Ikuti satu jumlah uang dari titik awal, berpindah tangan atau berubah nilai di tiap adegan, sampai titik akhir. Sebabnya muncul di titik perubahannya.",
}
# Wujud nyata alur di dua kalimat pertama dan sesudahnya. Uji 24 Des 2026: tanpa ini penulis mengikuti arahan adegan 1 dan alurnya kembali seragam.
WUJUD = {
    "tabrakan": "Adegan 1: fakta pertama, lalu fakta kedua yang bertentangan.",
    "tebakan": "Adegan 1: situasi, lalu kalimat tanya yang meminta tebakan ('Menurutmu ...?'). Hasil sebenarnya BELUM disebut di adegan 1. Sesudahnya sebut 'Kebanyakan orang menebak ...'.",
    "mundur": "Adegan 1: akibat akhirnya. Adegan 2 dan 3 memakai penanda mundur seperti 'Sebelum itu', 'Pemicunya', 'Awalnya'.",
    "dua_orang": "Adegan 1: 'Misalnya ada dua orang', lalu hasil mereka berbeda. Tiap langkah sesudahnya membandingkan orang pertama dan orang kedua.",
    "penyelidikan": "Adegan 1: kejanggalannya. Adegan 2 mengajukan dugaan ('Dugaan pertama ...'), lalu dugaan itu gugur, baru penyebab yang benar.",
    "sisi_lain": "Adegan 1: subjek kalimat pertama adalah pihak lain itu (perusahaan, bank, manajer, negara), bukan 'kamu'. Penonton baru muncul saat akibatnya.",
    "jejak_uang": "Adegan 1: sebut satu jumlah uang di titik awal dan ajak mengikutinya ('Kita ikuti ...'). Hasil akhirnya BELUM disebut. Tiap adegan menyebut uang itu sekarang jadi berapa atau di mana.",
}
ALUR_JENIS = {"bedah": ("tabrakan", "tebakan", "penyelidikan"),   # urutan kartunya tetap
              "berita": ("tabrakan", "tebakan", "mundur")}        # tanpa tokoh contoh atau motif yang bisa dikarang
KHUSUS = {"kereta", "seratus", "lingkaran", "truk"}     # adegan buatan khusus satu cerita: topik lain tidak memakainya lagi
KELUARGA = {"dua_arah": "panah"}  # beda kode, di mata penonton sama: dihitung dan dilarang bersama
JEDA_KHUSUS = 40        # reel
JENUH = 0.4             # satu nilai mengisi >= 40% dari 10 reel terakhir = jenuh


def terlama(calon, urutan):
    """Kandidat yang belum pernah atau paling lama tidak dipakai. `urutan`: pemakaian lama ke baru. Seri dimenangkan urutan `calon`."""
    akhir = {x: i for i, x in enumerate(urutan)}
    return min(calon, key=lambda c: akhir.get(c, -1))


def alur_terpakai(riwayat):
    return [r["variasi"]["alur"] for r in riwayat or [] if (r.get("variasi") or {}).get("alur")]


def pilih_alur(riwayat, rng, jenis="", tetap=None):
    """Alur naskah tetap mengikuti penulisnya; selain itu yang paling lama tidak dipakai. ALUR=... memaksa (uji)."""
    if tetap:
        return tetap
    if os.environ.get("ALUR") in ALUR:
        return os.environ["ALUR"]
    calon = list(ALUR_JENIS.get(jenis, ALUR)); rng.shuffle(calon)
    return terlama(calon, alur_terpakai(riwayat))


def bentuk_terpakai(riwayat):
    return [b for r in riwayat or [] if isinstance(r.get("sinema3d"), dict) for b in r["sinema3d"].get("bentuk") or []]


def bentuk_jenuh(riwayat, hanya_terbit=False, n=6):
    """Bentuk yang tampil di separuh atau lebih dari n reel 3D terakhir. Dilarang dipakai, termasuk oleh arahan tulisan tangan.
    27 Des 2026 (pemilik): `panah` sudah dilaporkan jenuh tetapi draf lama tetap tayang memakainya. Laporan saja tidak cukup."""
    r = [x for x in unik(riwayat or []) if isinstance(x.get("sinema3d"), dict) and (not hanya_terbit or x.get("terbit"))]
    if hanya_terbit:
        r.sort(key=lambda x: x["terbit"])
    r = r[-n:]
    c = collections.Counter(b for x in r for b in {KELUARGA.get(b, b) for b in x["sinema3d"].get("bentuk") or []})
    out = {b for b, j in c.items() if len(r) >= 3 and j / len(r) >= 0.5}
    return out | {a for a, induk in KELUARGA.items() if induk in out}


def perlu_disegarkan(rec, riwayat, hari):
    """True bila draf memakai bentuk yang sudah jenuh di reel TERBIT; paling banyak sekali per hari per draf."""
    if not isinstance(rec.get("sinema3d"), dict) or rec.get("disegarkan") == hari:
        return False
    return bool(set(rec["sinema3d"].get("bentuk") or []) & bentuk_jenuh([r for r in riwayat if r.get("id") != rec.get("id")], hanya_terbit=True))


def khusus_dilarang(bentuk, topik, riwayat):
    """True bila adegan khusus ini sudah dipakai cerita lain dalam JEDA_KHUSUS reel terakhir."""
    return bentuk in KHUSUS and any(bentuk in ((r.get("sinema3d") or {}).get("bentuk") or []) and r.get("topik_dasar") != topik
                                    for r in (riwayat or [])[-JEDA_KHUSUS:])


def unik(riwayat):
    """Riwayat bisa memuat satu id berkali-kali (draf lalu terbit): pakai catatan terakhir, urutan kemunculan terakhir."""
    d = {}
    for r in riwayat:
        d.pop(r.get("id"), None); d[r.get("id")] = r
    return list(d.values())


def _awal(k):
    k = re.sub(r"[\d.,]+", "#", (k or "").replace("**", "").lower())
    return " ".join(k.split()[:2])


def kejenuhan(riwayat, n=10):
    """{dimensi: (nilai, porsi, jumlah)} untuk nilai yang mendominasi n reel terakhir."""
    r = unik(riwayat)[-n:]; out = {}
    dim = {"alur": [[x] for x in alur_terpakai(r)], "ruang pembuka": [[x["sinema3d"].get("awal")] for x in r if isinstance(x.get("sinema3d"), dict)],
           "bentuk 3D": [x["sinema3d"].get("bentuk") or [] for x in r if isinstance(x.get("sinema3d"), dict)],
           "kata pembuka": [[_awal(x.get("hook"))] for x in r if x.get("hook")], "visual": [[(x.get("pembawaan") or {}).get("visual")] for x in r]}
    for k, v in dim.items():
        c = collections.Counter(y for x in v for y in set(x) if y)
        if len(v) >= 5 and c:
            y, j = c.most_common(1)[0]
            if j / len(v) >= JENUH:
                out[k] = (y, j / len(v), len(v))
    return out


def _kata(t):
    return set(re.findall(r"[a-z]{3,}", re.sub(r"\*\*", "", t.lower())))


def kembar(topik):
    """Pasangan naskah tulisan tangan yang pembuka atau adegan khususnya kembar. topik: {nama: bahan}."""
    out = []; isi = [(n, b) for n, b in topik.items() if b.get("naskah_tetap")]
    for n, b in isi:
        if b["naskah_tetap"].get("alur") not in ALUR:
            out.append(f"{n}: naskah_tetap wajib menyebut `alur` dari segar.ALUR")
    for i, (n, b) in enumerate(isi):
        for m, c in isi[i + 1:]:
            x, y = (_kata(" ".join(q["naskah_tetap"]["adegan"][0])) for q in (b, c))
            if len(x & y) / max(1, min(len(x), len(y))) >= 0.6:
                out.append(f"{n} dan {m}: pembukanya terlalu mirip")
            p, q = ({(a.get("s3d") or {}).get("bentuk") for a in z["adegan"]} & KHUSUS for z in (b, c))
            if p & q:
                out.append(f"{n} dan {m}: memakai adegan khusus yang sama ({', '.join(p & q)})")
    return out


def main():
    sys.path.insert(0, HERE)
    import random
    import belajar
    import daging
    riw = belajar.riwayat(); j = kejenuhan(riw); bahan = {}
    for n, f in daging.PEMBUAT.items():
        try:
            bahan[n] = f(random.Random(1))
        except Exception as e:  # noqa: BLE001  data pasar tidak tersedia: bukan naskah tetap
            print("lewati", n, str(e)[:80])
    k = kembar(bahan); pakai = alur_terpakai(unik(riw))[-10:]
    t = ["# Kesegaran reel (dibuat pipeline/segar.py)", "", "Alur 10 reel terakhir: " + (", ".join(pakai) or "belum ada data"), "",
         "## Jenuh (wajib diberi pilihan baru oleh riset harian)"]
    t += [f"- {d}: `{v}` mengisi {round(p * 100)}% dari {n} reel" for d, (v, p, n) in j.items()] or ["- tidak ada"]
    t += ["", "## Naskah kembar"] + ([f"- {x}" for x in k] or ["- tidak ada"])
    open(os.path.join(os.path.dirname(HERE), "data", "segar.md"), "w").write("\n".join(t) + "\n"); print("\n".join(t))
    sys.exit(1 if k else 0)


if __name__ == "__main__":
    main()
