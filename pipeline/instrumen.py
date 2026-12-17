"""Rotasi instrumen investasi (kategori `instrumen`, 2x seminggu; arahan pemilik 11 Des 2026): obligasi, emas, crypto, RDPU, komoditas.

Angka hanya dari data publik yang diambil saat produksi (dan dihitung di sini), tidak dari AI:
- FRED (St. Louis Fed, CSV tanpa kunci): suku bunga pasar uang antarbank overnight Indonesia (IRSTCI01IDM156N, bulanan, OECD),
  inflasi tahunan (FPCPITOTLZGIDN). Seri yield SBN 10 tahun (IRLTLT01IDM156N) sudah 404 dan Stooq memakai tantangan bot
  (11 Des 2026), jadi topik obligasi memakai kupon contoh (ilustrasi, ditulis begitu di video) sampai ada sumber yield resmi.
- Yahoo Finance chart (tanpa kunci): emas COMEX GC=F, kurs IDR=X, minyak Brent BZ=F, batubara Newcastle MTF=F, tembaga HG=F.
- CoinGecko (tanpa kunci): harga dan riwayat bitcoin dalam rupiah.
Data gagal diambil: pembuat melempar galat, produksi.pilih jatuh ke topik cerita (slot tidak hilang).

python3 pipeline/instrumen.py [nama]   # cetak fakta (butuh akses jaringan ke sumber di atas)
"""
import csv
import datetime as dt
import io
import json
import urllib.request

from angka import num, pct as _pct, rp, rp_singkat

HASHTAG = ["#investasi", "#literasikeuangan", "#valuid"]
UA = {"User-Agent": "Mozilla/5.0 (valu-reels; edukasi)"}
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def _get(url, timeout=30):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as f:
        return f.read().decode()


def fred(seri, maks_hari=200):
    """[(tanggal, nilai)] urut lama ke baru, tanpa nilai kosong. Data terakhir lebih tua dari maks_hari: galat (seri berhenti)."""
    rows = list(csv.reader(io.StringIO(_get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={seri}"))))[1:]
    out = [(dt.date.fromisoformat(d), float(v)) for d, v in rows if v not in ("", ".")]
    if not out:
        raise RuntimeError(f"FRED {seri} kosong")
    if (dt.date.today() - out[-1][0]).days > maks_hari:
        raise RuntimeError(f"FRED {seri} basi: data terakhir {out[-1][0]}")
    return out


def yahoo(simbol, rentang="1y"):
    """[(tanggal, penutupan)] harian."""
    d = json.loads(_get(f"https://query1.finance.yahoo.com/v8/finance/chart/{simbol}?range={rentang}&interval=1d"))["chart"]["result"][0]
    ts, cl = d["timestamp"], d["indicators"]["quote"][0]["close"]
    out = [(dt.datetime.utcfromtimestamp(t).date(), c) for t, c in zip(ts, cl) if c]
    if len(out) < 20:
        raise RuntimeError(f"Yahoo {simbol} data kurang")
    return out


def coingecko(koin="bitcoin", hari=365):
    d = json.loads(_get(f"https://api.coingecko.com/api/v3/coins/{koin}/market_chart?vs_currency=idr&days={hari}&interval=daily"))
    out = [(dt.datetime.utcfromtimestamp(t / 1000).date(), p) for t, p in d["prices"]]
    if len(out) < 30:
        raise RuntimeError("CoinGecko data kurang")
    return out


def _p(f, d=1):
    """Persen dari pecahan (angka.pct menerima nilai persen)."""
    return _pct(f * 100, d)


def _bulan(d):
    return f"{BULAN[d.month - 1]} {d.year}"


def _tgl(d):
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"


def _cta(tanya, ketik):
    return {"tpl": "cta", "data": {"tanya": tanya, "ketik": ketik}, "n": 1,
            "arah": f"Ajak penonton menjawab di komentar: '{tanya}'. Satu kalimat pendek, sebut 'tulis di komen'.", "warna": "hijau"}


def _harga_obligasi(kupon, yld, tahun=10):
    """Harga per 100 nominal, kupon tahunan."""
    return sum(kupon * 100 / (1 + yld) ** t for t in range(1, tahun + 1)) + 100 / (1 + yld) ** tahun


def _turun_terdalam(seri):
    puncak, dalam = seri[0][1], 0.0
    for _, v in seri:
        puncak = max(puncak, v); dalam = min(dalam, v / puncak - 1)
    return dalam


# ------------------------------------------------------------------ pembuat topik
def inst_obligasi(rng):
    """Cara kerja kupon dan yield (harga berlawanan arah dengan yield). Kupon contoh, bukan yield pasar hari ini."""
    kupon = rng.choice([6.0, 6.25, 6.5, 6.75]) / 100
    naik = _harga_obligasi(kupon, kupon + 0.01); turun = _harga_obligasi(kupon, kupon - 0.01)
    modal = rng.choice([10e6, 50e6, 100e6]); bunga = modal * kupon; bersih = bunga * 0.9
    rows = [{"label": "Yield turun 1%", "nilai": turun, "teks": num(turun, 1), "warna": "hijau"},
            {"label": "Yield tetap", "nilai": 100, "teks": "100", "warna": "biru"},
            {"label": "Yield naik 1%", "nilai": naik, "teks": num(naik, 1), "warna": "merah", "sorot": True}]
    return {
        "topik": "inst_obligasi", "instrumen": "obligasi", "judul": "Yield obligasi itu apa sih?",
        "fakta": {"kupon_contoh": _p(kupon, 2) + " per tahun (contoh)", "modal": rp(modal), "modal_singkat": rp_singkat(modal), "kupon_setahun": rp(bunga),
                  "kupon_bersih_pajak_10%": rp(bersih), "harga_jika_yield_naik_1%": num(naik, 1) + " dari 100",
                  "harga_jika_yield_turun_1%": num(turun, 1) + " dari 100", "tenor": "10 tahun",
                  "turun_harga": _p(1 - naik / 100, 1), "naik_harga": _p(turun / 100 - 1, 1)},
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "obligasi 10 tahun, kupon contoh", "big": _p(kupon, 2), "sub": "kok harganya bisa turun?"}, "n": 2, "warna": "biru",
             "arah": (f"Kalimat 1: contoh obligasi 10 tahun dengan kupon {_p(kupon, 2)} setahun, kelihatannya aman dan pasti. "
                      "Kalimat 2: tapi banyak yang kaget, harga obligasi bisa turun.")},
            {"tpl": "angka", "data": {"label": f"kupon {_p(kupon, 2)} setahun", "nilai": bunga, "teks": rp(bunga), "fmt": "rp",
                                      "sub": f"dari modal {rp_singkat(modal)}, sebelum pajak"}, "n": 2, "warna": "hijau",
             "arah": (f"Kalimat 1: modal {rp_singkat(modal)} dengan kupon {_p(kupon, 2)} dapat {rp(bunga)} setahun. "
                      f"Kalimat 2: setelah pajak 10%, sekitar {rp(bersih)}.")},
            {"tpl": "banding", "data": {"judul": "harga obligasi 10 th (per 100)", "rows": rows}, "n": 3, "warna": "emas",
             "arah": (f"Kalimat 1: yield itu imbal hasil pasar, dan arahnya berlawanan dengan harga. Kalimat 2: kalau yield naik 1%, harga "
                      f"obligasi 10 tahun turun jadi sekitar {num(naik, 1)} dari 100. Kalimat 3: kalau yield turun 1%, harganya naik ke sekitar {num(turun, 1)}.")},
            {"tpl": "daftar", "data": {"judul": "yang perlu diingat", "items": [
                {"t": "Pegang sampai jatuh tempo"}, {"t": "Jual di tengah jalan bisa rugi atau untung"}, {"t": "Makin panjang tenor, makin sensitif"}]},
             "n": 3, "warna": "biru", "arah": "Tiga kalimat pendek tanpa angka baru, satu per poin, bahasa sehari-hari."},
            _cta("Kamu lebih suka kupon rutin atau harga naik?", "kupon"),
        ],
        "disclaimer": "Kupon dan tenor contoh, pajak 10%. Edukasi, bukan rekomendasi.",
        "hashtag": ["#obligasi", "#sbn", "#yield"] + HASHTAG,
    }


def inst_emas(rng):
    g = yahoo("GC=F"); k = yahoo("IDR=X")
    kurs = dict(k); d, usd = g[-1]; kd = k[-1][1]
    per_gram = usd * kd / 31.1035
    d0, usd0 = g[0]; kd0 = next((v for t, v in k if t >= d0), k[0][1]); gram0 = usd0 * kd0 / 31.1035
    ubah = per_gram / gram0 - 1; modal = rng.choice([5e6, 10e6, 20e6]); jadi = modal * (1 + ubah)
    dalam = _turun_terdalam([(t, v * kurs.get(t, kd) / 31.1035) for t, v in g])
    return {
        "topik": "inst_emas", "instrumen": "emas", "judul": "Emas setahun terakhir",
        "fakta": {"harga_emas_dunia_per_gram": rp(round(per_gram)), "per_tanggal": _tgl(d), "setahun_lalu_per_gram": rp(round(gram0)),
                  "perubahan_setahun": _p(ubah, 1), "modal": rp(modal), "modal_singkat": rp_singkat(modal), "jadi": rp(round(jadi, -3)),
                  "jadi_singkat": rp_singkat(jadi), "penurunan_terdalam_setahun": _p(abs(dalam), 1), "satuan": "1 troy ons = 31,1 gram"},
        "sumber": f"harga emas COMEX dan kurs USD/IDR, Yahoo Finance, {_tgl(d)}",
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "emas dunia per gram", "big": rp(round(per_gram)), "sub": "setahun lalu " + rp(round(gram0))}, "n": 2, "warna": "emas",
             "arah": (f"Kalimat 1: harga emas dunia sekarang sekitar {rp(round(per_gram))} per gram. "
                      f"Kalimat 2: setahun lalu masih sekitar {rp(round(gram0))}.")},
            {"tpl": "angka", "data": {"label": f"{rp_singkat(modal)} setahun lalu", "nilai": jadi, "teks": rp_singkat(jadi), "fmt": "rp",
                                      "sub": f"berubah {_p(ubah, 1)} dalam setahun"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: {rp_singkat(modal)} di emas setahun lalu sekarang jadi sekitar {rp_singkat(jadi)}. Kalimat 2: itu berubah {_p(ubah, 1)}."},
            {"tpl": "angka", "data": {"label": "turun terdalam dalam setahun", "nilai": abs(dalam) * 100, "teks": _p(abs(dalam), 1), "fmt": "pct",
                                      "sub": "dari titik tertinggi"}, "n": 2, "warna": "merah",
             "arah": (f"Kalimat 1: tapi di tengah jalan sempat turun sampai {_p(abs(dalam), 1)} dari puncaknya. "
                      "Kalimat 2: emas juga bisa turun, bukan cuma naik.")},
            {"tpl": "daftar", "data": {"judul": "yang menggerakkan harga emas", "items": [
                {"t": "Kurs rupiah ke dolar"}, {"t": "Bunga riil Amerika"}, {"t": "Selisih harga beli-jual"}]},
             "n": 3, "warna": "emas", "arah": ("Mekanisme, bukan nasihat (pemilik 17 Des 2026): harga emas dunia dalam dolar, jadi rupiah melemah ikut "
                                                "menaikkan harga emas di sini; emas tidak berbunga, jadi saat bunga riil naik emas cenderung tertekan; "
                                                "selisih harga beli-jual adalah biaya yang langsung kamu tanggung. Tanpa angka baru dan tanpa merek.")},
            _cta("Kamu tahu emasmu naik karena emasnya atau karena rupiahnya?", "rupiahnya"),
        ],
        "disclaimer": "Harga emas dunia, belum termasuk selisih jual-beli toko. Edukasi, bukan rekomendasi.",
        "hashtag": ["#emas", "#investasiemas"] + HASHTAG,
    }


def inst_crypto(rng):
    s = coingecko("bitcoin", 365); d, p = s[-1]; d0, p0 = s[0]
    ubah = p / p0 - 1; dalam = _turun_terdalam(s); modal = rng.choice([1e6, 5e6, 10e6]); jadi = modal * (1 + ubah)
    hari = sum(1 for (_, a), (_, b) in zip(s, s[1:]) if abs(b / a - 1) >= 0.05)
    return {
        "topik": "inst_crypto", "instrumen": "crypto", "judul": "Bitcoin setahun: naik turunnya",
        "fakta": {"harga_bitcoin": rp(round(p, -3)), "harga_singkat": rp_singkat(p), "per_tanggal": _tgl(d), "setahun_lalu": rp_singkat(p0),
                  "perubahan_setahun": _p(ubah, 1), "modal": rp(modal), "modal_singkat": rp_singkat(modal), "jadi_singkat": rp_singkat(jadi),
                  "penurunan_terdalam_setahun": _p(abs(dalam), 1), "hari_bergerak_5%_lebih": f"{hari} hari"},
        "sumber": f"harga bitcoin dalam rupiah, CoinGecko, {_tgl(d)}",
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "1 bitcoin sekarang", "big": rp_singkat(p), "sub": "setahun lalu " + rp_singkat(p0)}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: satu bitcoin sekarang sekitar {rp_singkat(p)}. Kalimat 2: setahun lalu sekitar {rp_singkat(p0)}."},
            {"tpl": "angka", "data": {"label": f"{rp_singkat(modal)} setahun lalu", "nilai": jadi, "teks": rp_singkat(jadi), "fmt": "rp",
                                      "sub": f"berubah {_p(ubah, 1)}"}, "n": 2, "warna": "emas",
             "arah": f"Kalimat 1: {rp_singkat(modal)} setahun lalu sekarang jadi sekitar {rp_singkat(jadi)}. Kalimat 2: perubahannya {_p(ubah, 1)}."},
            {"tpl": "angka", "data": {"label": "turun terdalam dalam setahun", "nilai": abs(dalam) * 100, "teks": _p(abs(dalam), 1), "fmt": "pct",
                                      "sub": f"{hari} hari bergerak 5% lebih dalam sehari"}, "n": 3, "warna": "merah",
             "arah": (f"Kalimat 1: yang jarang diceritakan: sempat jatuh {_p(abs(dalam), 1)} dari puncaknya. Kalimat 2: dalam setahun ada {hari} hari "
                      "harganya bergerak 5% lebih dalam sehari. Kalimat 3: mentalmu harus siap lihat naik turun begitu.")},
            {"tpl": "daftar", "data": {"judul": "aturan main", "items": [
                {"t": "Pakai uang dingin"}, {"t": "Porsi kecil dari total aset"}, {"t": "Pakai platform berizin"}]},
             "n": 3, "warna": "emas", "arah": "Tiga kalimat pendek tanpa angka baru dan tanpa merek, satu per poin."},
            _cta("Kamu kuat lihat portofolio turun separuh?", "kuat"),
        ],
        "disclaimer": "Data historis, bukan jaminan ke depan. Edukasi, bukan rekomendasi.",
        "hashtag": ["#bitcoin", "#crypto", "#kripto"] + HASHTAG,
    }


def inst_rdpu(rng):
    s = fred("IRSTCI01IDM156N"); d, r = s[-1]; inf = fred("FPCPITOTLZGIDN", maks_hari=800); di, i = inf[-1]
    modal = rng.choice([5e6, 10e6, 25e6]); hasil = modal * r / 100; riil = r - i
    return {
        "topik": "inst_rdpu", "instrumen": "rdpu", "judul": "Reksa dana pasar uang ngikutin apa?",
        "fakta": {"bunga_pasar_uang_antarbank": _p(r / 100, 2), "data_bulan": _bulan(d), "inflasi_tahunan": _p(i / 100, 1), "tahun_inflasi": str(di.year),
                  "modal": rp(modal), "modal_singkat": rp_singkat(modal), "imbal_setahun_kasar": rp(round(hasil, -3)),
                  "selisih_dengan_inflasi": _p(riil / 100, 2)},
        "sumber": f"suku bunga pasar uang antarbank overnight Indonesia ({_bulan(d)}) dan inflasi {di.year}, OECD/Bank Dunia via FRED",
        "adegan": [
            {"tpl": "hook", "data": {"kicker": "bunga pasar uang antarbank", "big": _p(r / 100, 2), "sub": "RDPU ngikutin ini"}, "n": 2, "warna": "biru",
             "arah": (f"Kalimat 1: suku bunga pasar uang antarbank sekitar {_p(r / 100, 2)} (data {_bulan(d)}). "
                      "Kalimat 2: imbal hasil reksa dana pasar uang biasanya bergerak mengikuti angka ini.")},
            {"tpl": "angka", "data": {"label": f"{rp_singkat(modal)} setahun", "nilai": hasil, "teks": rp_singkat(hasil), "fmt": "rp",
                                      "sub": "ilustrasi kasar, sebelum biaya"}, "n": 2, "warna": "hijau",
             "arah": f"Kalimat 1: kasarnya, {rp_singkat(modal)} setahun menghasilkan sekitar {rp_singkat(hasil)}. Kalimat 2: itu sebelum biaya pengelolaan."},
            {"tpl": "angka", "data": {"label": f"dikurangi inflasi {di.year}", "nilai": riil, "teks": _p(riil / 100, 2), "fmt": "pct",
                                      "sub": f"inflasi {_p(i / 100, 1)}"}, "n": 2, "warna": "emas",
             "arah": (f"Kalimat 1: inflasi tahun {di.year} sekitar {_p(i / 100, 1)}. Kalimat 2: jadi pertumbuhan daya belinya kira-kira "
                      f"{_p(riil / 100, 2)}.")},
            {"tpl": "daftar", "data": {"judul": "dari mana hasil RDPU", "items": [
                {"t": "Deposito dan surat utang pendek"}, {"t": "Ikut bunga acuan BI"}, {"t": "Bebas pajak di tangan investor"}]},
             "n": 3, "warna": "biru", "arah": ("Mekanisme, bukan nasihat (pemilik 17 Des 2026): RDPU menaruh dana di deposito dan surat utang di bawah "
                                                "setahun, jadi hasilnya ikut naik-turun bunga acuan; keuntungan reksa dana bukan objek pajak bagi investor "
                                                "karena pajaknya sudah di level portofolio. Tanpa angka baru dan tanpa merek.")},
            _cta("Kamu kira hasil RDPU kena pajak lagi?", "kena"),
        ],
        "disclaimer": "Ilustrasi dari suku bunga pasar, imbal RDPU aktual berbeda. Bukan rekomendasi.",
        "hashtag": ["#reksadana", "#pasaruang", "#danadarurat"] + HASHTAG,
    }


KOMODITAS = [("BZ=F", "minyak Brent", "per barel", "emiten migas"), ("MTF=F", "batubara Newcastle", "per ton", "emiten batubara"),
             ("HG=F", "tembaga", "per pon", "emiten tambang logam")]


def inst_komoditas(rng):
    pil = []
    for sim, nama, sat, sektor in KOMODITAS:
        try:
            s = yahoo(sim); pil.append((abs(s[-1][1] / s[0][1] - 1), sim, nama, sat, sektor, s))
        except Exception as e:  # noqa: BLE001
            print("[komoditas] lewati", sim, str(e)[:100])
    if not pil:
        raise RuntimeError("data komoditas tidak ada")
    _, sim, nama, sat, sektor, s = max(pil)  # yang paling bergerak setahun ini
    d, p = s[-1]; d0, p0 = s[0]; ubah = p / p0 - 1
    bln = next((v for t, v in reversed(s) if t <= d - dt.timedelta(days=30)), s[0][1]); ubah1 = p / bln - 1
    arah = "naik" if ubah > 0 else "turun"
    return {
        "topik": "inst_komoditas", "instrumen": "komoditas", "judul": f"Harga {nama} setahun",
        "fakta": {"komoditas": nama, "harga": f"US${num(p, 2)} {sat}", "per_tanggal": _tgl(d), "setahun_lalu": f"US${num(p0, 2)}",
                  "perubahan_setahun": _p(ubah, 1), "perubahan_sebulan": _p(ubah1, 1)},
        "sumber": f"harga kontrak berjangka {nama} ({sim}), Yahoo Finance, {_tgl(d)}",
        "adegan": [
            {"tpl": "hook", "data": {"kicker": f"harga {nama}", "big": f"US${num(p, 2)}", "sub": f"{arah} {_p(abs(ubah), 1)} setahun"}, "n": 2, "warna": "emas",
             "arah": (f"Kalimat 1: harga {nama} sekarang sekitar US${num(p, 2)} {sat}. "
                      f"Kalimat 2: dibanding setahun lalu US${num(p0, 2)}, berubah {_p(ubah, 1)}.")},
            {"tpl": "angka", "data": {"label": "sebulan terakhir", "nilai": ubah1 * 100, "teks": _p(ubah1, 1), "fmt": "pct", "sub": nama}, "n": 2, "warna": "biru",
             "arah": f"Kalimat 1: sebulan terakhir saja berubah {_p(ubah1, 1)}. Kalimat 2: komoditas memang bisa bergerak cepat."},
            {"tpl": "daftar", "data": {"judul": "dampaknya ke kamu", "items": [
                {"t": f"Laba {sektor} ikut bergerak"}, {"t": "Harga barang turunannya bisa berubah"}, {"t": "Rupiah dan APBN ikut terasa"}]},
             "n": 3, "warna": "emas",
             "arah": f"Tiga kalimat pendek tanpa angka baru, jelaskan rantai sebab-akibat: harga {nama} ke laba {sektor}, ke harga barang, ke ekonomi. Tanpa menyebut kode saham."},
            _cta(f"Menurutmu harga {nama} ke depan gimana?", "naik"),
        ],
        "disclaimer": "Harga kontrak berjangka dunia. Edukasi, bukan rekomendasi.",
        "hashtag": ["#komoditas", "#" + nama.split()[0]] + HASHTAG,
    }


PEMBUAT = {"inst_obligasi": inst_obligasi, "inst_emas": inst_emas, "inst_crypto": inst_crypto, "inst_rdpu": inst_rdpu, "inst_komoditas": inst_komoditas}


if __name__ == "__main__":
    import random
    import sys
    for n in (sys.argv[1:] or PEMBUAT):
        try:
            b = PEMBUAT[n](random.Random(1))
            print(n, json.dumps(b["fakta"], ensure_ascii=False), "\n  sumber:", b.get("sumber", "-"))
        except Exception as e:  # noqa: BLE001
            print(n, "GAGAL", e)
