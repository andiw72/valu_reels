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
    t = show.replace("**", "").replace("±", "sekitar ").replace("≈", "sekitar ").replace("×", " kali ")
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
