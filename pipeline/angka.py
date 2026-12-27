"""Format angka Indonesia untuk layar dan cara mengucapkannya untuk suara.

Satu sumber: teks layar (`show`) dibuat dari angka hasil hitung, lalu narasi (`ucap`) dibuat dari teks layar yang sama.
Akibatnya angka yang diucapkan selalu sama dengan angka di layar.
"""
import math
import re

from num2words import num2words

# angka format Indonesia: 8.124.000 / 16,7 / 2027 (titik di akhir kalimat bukan bagian angka)
NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"


def _desimal(v, d):
    s = f"{v:,.{d}f}"
    s = s.replace(",", "_").replace(".", ",").replace("_", ".")
    if d and s.endswith("," + "0" * d):
        s = s[: -(d + 1)]
    return s


def num(v, d=0):
    return _desimal(v, d)


def rp(v):
    """Rp8.124.000"""
    return "Rp" + _desimal(round(v), 0)


def rp_singkat(v):
    """Rp2,1 juta / Rp500 ribu / Rp1,2 miliar (untuk subtitle dan label)."""
    a = abs(v)
    if a >= 1e9:
        return f"Rp{_desimal(v / 1e9, 1)} miliar"
    if a >= 1e6:
        return f"Rp{_desimal(v / 1e6, 1)} juta"
    if a >= 1e3:
        return f"Rp{_desimal(round(v / 1e3), 0)} ribu"
    return rp(v)


def rp_label(v):
    """Rp2,1 jt / Rp500 rb (untuk label sempit di grafik)."""
    return rp_singkat(v).replace(" juta", " jt").replace(" ribu", " rb").replace(" miliar", " M")


def pct(v, d=1):
    return _desimal(v, d) + "%"


def durasi(bulan):
    """16,7 tahun atau 20 bulan (di bawah 2 tahun pakai bulan)."""
    if bulan < 24:
        return f"{math.ceil(bulan)} bulan"
    return f"{_desimal(bulan / 12, 1)} tahun"


def durasi_label(bulan):
    return durasi(bulan).replace(" tahun", " th").replace(" bulan", " bln")


# ------------------------------------------------------------------ pengucapan
def _kata(a):
    """'8.124.000' -> kata; '16,7' -> 'enam belas koma tujuh'; '2,95' -> 'dua koma sembilan lima'."""
    a = a.replace(".", "")
    if "," in a:
        i, f = a.split(",", 1)
        return num2words(int(i or 0), lang="id") + " koma " + " ".join(num2words(int(c), lang="id") for c in f if c.isdigit())
    return num2words(int(a), lang="id")


SATUAN = {"jt": "juta", "juta": "juta", "rb": "ribu", "ribu": "ribu", "M": "miliar", "miliar": "miliar", "triliun": "triliun"}
SINGKAT = {"th": "tahun", "thn": "tahun", "bln": "bulan", "hr": "hari", "HP": "hape", "hp": "hape", "vs": "versus", "&": "dan",
           "KPR": "ka pe er", "OJK": "o je ka", "BI": "be i", "THR": "te ha er", "e-wallet": "i wolet"}


def ucap(show):
    """Teks subtitle (boleh ada **tebal**) menjadi teks narasi untuk TTS, semua angka ditulis dengan kata."""
    t = show.replace("**", "").replace("bit.ly/valuid-app", "link di komentar").replace("valu.id", "valu titik i de").replace("±", "sekitar ").replace("≈", "sekitar ").replace("×", " kali ")
    t = re.sub(r"(?<=[\d%])\s?[-−]\s?(?=\d)", " dikurangi ", t)  # 15,7%-3% -> dikurangi
    t = re.sub(r"(?<=[\d%])\s?[:/÷]\s?(?=\d)", " dibagi ", t)
    t = re.sub(r"/\s*(bulan|bln)\b", " per bulan", t)
    t = re.sub(r"/\s*(tahun|th|thn)\b", " per tahun", t)
    t = re.sub(r"/\s*hari\b", " per hari", t)
    # Rp + angka + satuan opsional -> "<angka> <satuan> rupiah"
    t = re.sub(r"Rp\s?(" + NUM + r")(?:\s?(jt|juta|rb|ribu|M|miliar|triliun)\b)?",
               lambda m: _kata(m.group(1)) + (" " + SATUAN[m.group(2)] if m.group(2) else "") + " rupiah", t)
    t = re.sub(r"(" + NUM + r")\s?%", lambda m: _kata(m.group(1)) + " persen", t)
    t = re.sub(r"(\d+)\s?x\b", lambda m: _kata(m.group(1)) + " kali", t)
    t = re.sub(NUM, lambda m: _kata(m.group(0)), t)
    for a, b in SINGKAT.items():
        t = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", b, t)
    return re.sub(r"\s+", " ", t).strip()


# ------------------------------------------------------------------ validasi angka di naskah
def angka_nilai(teks):
    """Seperti angka_dalam, tetapi singkatan layar disamakan dengan ucapan: "Rp100 jt" = 100000000. Nilai tanpa satuan ikut disertakan."""
    out = set(angka_dalam(teks)); K = {"rb": 1e3, "ribu": 1e3, "jt": 1e6, "juta": 1e6, "m": 1e9, "miliar": 1e9, "t": 1e12, "triliun": 1e12}
    for a, k in re.findall(r"(\d[\d.,]*)\s?(rb|ribu|jt|juta|miliar|triliun|M|T)\b", teks.replace("**", "")):
        for v in angka_dalam(a.rstrip(".,")):
            out.add(round(v * K[k.lower()], 2))
    return out


def angka_dalam(teks):
    """Semua angka di teks sebagai float (format Indonesia: titik ribuan, koma desimal)."""
    out = []
    for m in re.finditer(NUM, teks.replace("**", "")):
        a = m.group(0)
        try:
            out.append(float(a.replace(".", "").replace(",", ".")))
        except ValueError:
            pass
    return out


def angka_sah(teks, izin, bebas=frozenset(range(0, 13))):
    """Angka di teks yang tidak ada di `izin` (set float). Bilangan kecil `bebas` (urutan 1-12) hanya boleh bila bukan
    nominal: tidak didahului Rp dan tidak diikuti %, juta, ribu, miliar, tahun, bulan, atau x."""
    salah = []
    t = teks.replace("**", "")
    for m in re.finditer(NUM, t):
        try:
            v = float(m.group(0).replace(".", "").replace(",", "."))
        except ValueError:
            continue
        if any(abs(v - x) <= 1e-9 * max(1, abs(x)) for x in izin):
            continue
        nominal = t[max(0, m.start() - 3):m.start()].strip().endswith("Rp") or \
            re.match(r"\s?(%|juta|jt|ribu|rb|miliar|tahun|th|bulan|bln|x\b|kali)", t[m.end():])
        if v in bebas and not nominal:
            continue
        salah.append(v)
    return salah


if __name__ == "__main__":
    for s in ["Totalnya **Rp8.124.000**.", "Bunganya **Rp2,1 juta**.", "Aslinya **±5%** per bulan.", "Setor Rp500 rb/bulan: 16,7 tahun.",
              "Cicil 12x, HP Rp6 jt", "Tinggal 3 minggu ke 2027."]:
        print(s, "->", ucap(s))
    print(rp(8124000), rp_singkat(2124000), rp_label(500000), pct(2.95, 2), durasi(200), durasi(20), num(16.666, 1))


# ------------------------------------------------------------------ pembulatan tampilan (pemilik 12 Des 2026)
# Persen tanpa desimal; ribuan dibulatkan ke ratusan terdekat; jutaan ke 2 angka penting; angka < 10 dengan satuan boleh 1 desimal.
_ANGKA = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d+)(,\d+)?(\s*%|\s*persen)?")


def _bulat1(m, harga):
    bulat, des, pers = m.group(1), m.group(2) or "", m.group(3) or ""
    v = float(bulat.replace(".", "") + ("." + des[1:] if des else ""))
    if pers:
        return f"{int(v + 0.5):d}{pers}" if v >= 1 else m.group(0)
    if not des and "." not in bulat and 1900 <= v <= 2100:
        return m.group(0)  # tahun
    if harga:
        return m.group(0)  # harga saham/harga wajar tetap apa adanya
    if v < 10:
        return m.group(0) if not des else f"{v:.1f}".replace(".", ",").replace(",0", "")
    if v < 1000:
        return f"{int(v + 0.5):d}"
    if v < 1_000_000:
        r = int((v + 50) // 100 * 100)
    else:
        k = 10 ** (len(str(int(v))) - 2); r = int((v + k / 2) // k * k)
    return f"{r:,}".replace(",", ".")


def bulatkan(teks, harga=False):
    """Bulatkan angka dalam teks untuk tampilan dan narasi."""
    return _ANGKA.sub(lambda m: _bulat1(m, harga), teks) if isinstance(teks, str) else teks


def bulatkan_bahan(b):
    """Terapkan bulatkan ke fakta, data adegan (teks), arahan, judul. Nilai numerik grafik tidak diubah.
    `angka_pasti` di bahan (riset harian 28 Des 2026): batas resmi seperti tingkat bunga penjaminan LPS 4,25% dan 6,5% tidak boleh menjadi 4% dan 7%,
    karena ceritanya justru selisih tipis di atas batas itu. Topik seperti ini tidak dibulatkan sama sekali."""
    if b.get("angka_pasti"):
        return b
    harga = b.get("topik") in ("harga_wajar", "bedah_kilat") or str(b.get("topik", "")).startswith("harga_wajar")

    def jalan(x):
        if isinstance(x, str):
            return bulatkan(x, harga)
        if isinstance(x, list):
            return [jalan(i) for i in x]
        if isinstance(x, dict):
            return {k: (v if k in ("tpl", "warna", "kode", "fmt") else jalan(v)) for k, v in x.items()}
        return x
    for k in ("fakta", "adegan", "judul", "penjelasan"):
        if k in b:
            b[k] = jalan(b[k])
    return b
