"""Penjadwal cadangan (detak). Cron GitHub tidak memicu workflow di repo ini (10 Des 2026: nol run 'schedule'),
jadi workflow `detak` berjalan terus: tidur, memicu workflow yang jatuh tempo lewat workflow_dispatch, lalu memicu
dirinya sendiri sebelum batas 6 jam. workflow_dispatch dengan GITHUB_TOKEN memang diizinkan memicu run baru.
Duplikat dicegah: tugas hanya dipicu bila belum ada run workflow itu sejak waktu jatuh temponya.
Produksi yang gagal (mis. kuota TTS harian Gemini habis; reset 00:00 waktu Pasifik = 15:00 WIB) diulang tiap 60 menit
sampai 10 jam setelah jatuh tempo.
"""
import datetime as dt
import json
import os
import subprocess
import time

WIB = dt.timezone(dt.timedelta(hours=7))
REPO = os.environ.get("GITHUB_REPOSITORY", "andiw72/valu_reels")
BATAS = 5.6 * 3600  # detik, sebelum batas job 6 jam
# (tanggal, jam, menit, slot, topik): pengganti reel 10 Des yang dihapus pemilik; setelah reset kuota TTS 15:00 WIB
EKSTRA = [("2026-12-11", 15, 10, "c", "harga_waktu"),
          # pengganti reel Dinda 10 Des: versi voxel ~45 dtk (permintaan pemilik 10 Des malam; reel lama dihapus pemilik setelah ini terbit)
          ("2026-12-11", 15, 25, "d", "anggaran_503020", {"tokoh": "Dinda", "gaji": "4000000"}),
          # berita proyeksi rupiah 2027 (permintaan pemilik 11 Des pagi); setelah reset kuota TTS 15:00 WIB
          # Sabtu 12 Des: rupiah (c) dan Wapres (e) diprioritaskan pemilik (11 Des 19:41): diproduksi begitu kuota TTS reset 15:00 WIB.
          # e diproduksi tanpa posting lalu diterbitkan 17:15 (TERBIT) supaya tidak berdekatan dengan c (jangkauan saling makan).
          ("2026-12-12", 15, 0, "c", "rupiah_2027"),
          ("2026-12-12", 15, 2, "e", "wapres_lhkpn", {"posting": "false"}),
          ]

# Antrean pemilik (12 Des 2026 20:15), berurutan, semua standar sinematik + suara Orus. Diproduksi satu per satu tanpa posting
# kapan pun kuota ada (malam pun boleh), lalu diterbitkan berurutan di jam tayang dengan jarak minimal 2,5 jam. Selama antrean belum
# habis, slot rutin a/b tidak dipicu. Setelah semua terbit, jadwal rutin berjalan lagi.
ANTREAN = [
    # 16 Des 2026 23:13 (pemilik): standar clay + tokoh clay, tanpa label teks. r1 dana_darurat (terbit 17 Des).
    # 17 Des 2026 16:44 (pemilik): konten terlalu normatif. Draf repost topik pemula r2-r5 (andai_nabung, rapikan_2027, mulai_umur, inflasi)
    # DIBATALKAN, diganti topik "daging" (pipeline/daging.py) berselang-seling dengan repost berita r6-r10 (diproduksi dengan prompt baru).
    ("r1", "dana_darurat", {}),
    ("d7", "trading_ai", {}),  # permintaan pemilik 17 Des 2026 16:55: kenyataan trading pakai AI
    ("d5", "desember_ihsg", {}),  # sebelum Desember berakhir
    ("r6", "simpanan_timpang", {}),
    ("r7", "rupiah_2027", {}),
    ("d3", "pajak_dividen", {}),  # sebelum batas investasi dividen 31 Maret
    ("r8", "wapres_lhkpn", {}),
    ("d2", "volatility_drag", {}),
    ("d1", "pinjol_setahun", {"visual": "dunia"}),  # 20 Des 18:10: draf kertas 50 dtk diganti dunia gerak tumpuk
    ("r9", "berita_aksi", {}),
    ("d4", "biaya_kecil", {}),
    ("r10", "berita_makro", {"berita_link": "https://www.cnbcindonesia.com/news/20261211164840-4-793403/sudah-terserap-98-anggaran-subsidi-bbm-bisa-bengkak-ke-rp800-t"}),
    # 23 Des 2026 malam: draf d6 dan d8 ditarik (naskah lama sulit dipahami, keluhan pemilik), dibuat ulang dengan penulis berkerangka
    # 24 Des 2026: d6b dan d8b (latar polos) ditarik juga, dibuat ulang dengan panggung 2D
    # d8b: suara dan naskah baru, gambar dirender ulang ke panggung 2D. d6b tidak ditayangkan: satu kalimatnya mencampur cum-ex dengan perkiraan laba.
    ("d8b", "pajak_jual_rugi", {"visual": "sinema3d"}),
    # 24 Des 2026 13:39: contoh rata_rata_semu boleh tayang tetapi idenya diganti; rata_rata_semu keluar rotasi
    ("x1", "investor_rugi", {"visual": "sinema3d"}),
    ("d6c", "jebakan_dividen", {}),
    # riset harian 25 Des 2026: aturan ARB 2027 resmi 23 Des (Kep-00186/BEI/12-2026), tayang sebelum berlaku 1 Januari 2027
    ("a1", "ara_arb_2027", {"visual": "sinema3d"}),
    # riset harian 26 Des 2026: net sell asing 2026 dari sisi pembeli (data s.d. 11 Des 2026), tayang sebelum tutup tahun
    ("x2", "asing_jual", {"visual": "sinema3d"}),
    # riset harian 27 Des 2026: surat pernyataan omzet marketplace wajib dikirim lagi tiap awal tahun pajak (PMK 37/2025 Pasal 6 ayat 5a), tayang sebelum Januari
    ("x3", "pajak_marketplace", {"visual": "sinema3d"}),
    # riset harian 28 Des 2026: lulus meja 8,88 (juri 8/8/8) dan paham 8/10. TBP LPS 4,25%/6,5% berlaku s.d. 31 Jan 2027: wajib tayang sebelum itu,
    # setelahnya cek ulang angka TBP periode baru sebelum produksi.
    ("x4", "bunga_lps", {"visual": "sinema3d"}),
    # riset harian 29 Des 2026: naik gaji Rp100.000 di batas TER Rp12,5 juta, gaji bersih bulanan -Rp30.000, setahun +Rp1.020.000 (PP 58/2023).
    # Lulus meja 8,0 (juri 4/8/7) dengan naskah dac2d37; paham 7/10 (inti dan sebab tertangkap). Tidak terikat tanggal; PPh 21 DTP 2027 (bila terbit) hanya untuk gaji <= Rp10 juta.
    ("x5", "naik_gaji_ter", {"visual": "sinema3d"}),
    # riset harian 30 Des 2026: hadiah Rp20 juta, undian 25% (Rp5.000.000) lawan lomba 5% (Rp1.000.000), PP 132/2000 dan PER-11/PJ/2015.
    # Lulus meja 7,73 (juri 8/7/6), paham 8/10. Cocok musim doorprize tahun baru; tidak terikat tanggal. Bentuk 3D baru `iris`.
    ("x6", "pajak_undian", {"visual": "sinema3d"}),
    # riset harian 1 Jan 2027: rapor IHSG 2026 (-40,42%), DSSA+BREN 17% penurunan, 10 saham 47,40% (Bareksa, CNBC Indonesia). Lulus meja 8,75 (juri 8/8/6),
    # paham 8/10. Subjenis baru daging_indeks. Tayang awal Januari selagi rapor tahunan masih dibicarakan.
    ("x7", "dua_saham_ihsg", {"visual": "sinema3d"}),
]
# draf untuk direvisi pemilik (tidak diposting): workflow uji-reel suara Gemini, hasil di prerelease uji-*
UJI = [("2026-12-13", 15, 30, {"topik": "berita_makro", "suara": "asli", "voxel": "0",
                                "berita_link": "https://www.cnbcindonesia.com/news/20261211164840-4-793403/sudah-terserap-98-anggaran-subsidi-bbm-bisa-bengkak-ke-rp800-t"}),
       ("2026-12-13", 16, 0, {"topik": "rapikan_2027", "suara": "asli", "voxel": "0"}),
       ("2026-12-13", 16, 30, {"topik": "simpanan_timpang", "suara": "asli", "voxel": "0"})]

# slot yang harus selesai diproduksi dulu sebelum slot rutin (a/b) hari itu boleh dipicu (kuota TTS gratis ~2-3 reel/hari)
PRIORITAS = {"2026-12-12": ["c", "e", "k", "l"]}  # slot rutin menunggu reel prioritas hari itu
# terbitkan reel yang sudah diproduksi tanpa posting: (tanggal, jam, menit, id reel)
# 2026-12-12-e (Wapres) TIDAK diterbitkan: suaranya Chirp, pemilik 12 Des 17:56 hanya mau suara Gemini.
TERBIT = [("2027-01-01", 18, 45, "2027-01-01-t1"),   # permintaan pemilik 1 Jan 2027 11:24: post berikutnya isu pergantian tahun (truk_odol)
          ("2026-12-28", 18, 40, "2026-12-27-c1"),   # permintaan pemilik 27 Des 2026 23:20: posting contoh jatuh_80 (reel kedua hari itu)
          ("2026-12-20", 18, 15, "2026-12-17-r1")]  # repost r1 versi render ulang; ikut mode GAS 20 Des
# 2026-12-12-l (SIMP suara Chirp) TIDAK diterbitkan: pemilik 20:09 hanya mau suara Orus


def gh(*a):
    return subprocess.run(["gh", "api", *a], check=True, text=True, capture_output=True).stdout


def jatuh_tempo(now):
    """Daftar (workflow, waktu jatuh tempo terakhir <= now, inputs)."""
    hari = now.date(); out = []
    for tgl, jam, mnt, rid in TERBIT:
        t = dt.datetime.combine(dt.date.fromisoformat(tgl), dt.time(jam, mnt), WIB)
        if t <= now and t.date() == hari:
            out.append(("terbit-rilis.yml", t, {"id": rid, "paksa": "true"}))  # daftar ini hanya diisi atas permintaan pemilik
    for tgl, jam, mnt, slot, topik, *tambah in EKSTRA:  # posting tambahan sekali jalan (pengganti reel yang dihapus pemilik)
        t = dt.datetime.combine(dt.date.fromisoformat(tgl), dt.time(jam, mnt), WIB)
        if t <= now and t.date() == hari:
            out.append(("produksi.yml", t, {"slot": slot, "topik": topik, "posting": "true", "otomatis": "true", **(tambah[0] if tambah else {})}))
    for tgl, jam, mnt, inp in UJI:  # draf uji-reel untuk ditinjau pemilik
        t = dt.datetime.combine(dt.date.fromisoformat(tgl), dt.time(jam, mnt), WIB)
        if t <= now and t.date() == hari:
            out.append(("uji-reel.yml", t, inp))
    k = now.replace(minute=23, second=0, microsecond=0)
    if k > now:
        k -= dt.timedelta(hours=1)
    if k.hour % 2:
        k -= dt.timedelta(hours=1)
    out.append(("komentar.yml", k, {"dry": "false"}))
    d = now.replace(minute=47, second=0, microsecond=0)  # diagnosa views tiap 3 jam di menit ke-47
    if d > now:
        d -= dt.timedelta(hours=1)
    d -= dt.timedelta(hours=d.hour % 3)
    out.append(("diagnosa.yml", d, {}))
    rh = dt.datetime.combine(hari, dt.time(5, 36), WIB)  # riset harian cadangan (lewat bila tanpa secret / utama sudah jalan), 20 Des 2026
    if rh <= now:
        out.append(("riset-harian.yml", rh, {}))
    senin = dt.datetime.combine(hari - dt.timedelta(days=hari.weekday()), dt.time(7, 7), WIB)
    if senin <= now:
        out.append(("belajar.yml", senin, {}))
    return out


JENDELA = (7, 0), (21, 30)  # jam tayang yang boleh (WIB): reel yang terbit 23:00-05:00 kalah jauh (data 11-12 Des: ~210 views vs ~1.300)
JARAK_MIN = dt.timedelta(hours=2, minutes=30)  # jarak minimal antar posting: dua reel berdekatan saling memakan jangkauan
MAKS_HARI = 1  # pemilik 27 Des 2026 18:49: satu reel per hari, dipoles sebelum tayang (menggantikan 2 per hari dan uji 3 per hari)


# Mode GAS (pemilik 20 Des 2026 18:13: "langsung upload sampai limit model di pipeline habis"): dalam jendela ini batas harian
# dan batas antrean per hari dilepas, jarak antar posting 30 menit. Yang menghentikan hanya kuota model (naskah/TTS) dan jam tayang.
GAS = (dt.datetime(2026, 12, 20, 18, 10, tzinfo=WIB), dt.datetime(2026, 12, 20, 21, 30, tzinfo=WIB))


def gas(now):
    return GAS[0] <= now <= GAS[1]


def jarak_min(now):
    return dt.timedelta(minutes=30) if gas(now) else JARAK_MIN


def maks_hari(now):
    if gas(now):
        return 99
    return MAKS_HARI


def terbit_hari_ini(now):
    """Jumlah reel yang terbit hari ini (WIB)."""
    n = 0
    for r in _riwayat():
        t = r.get("terbit")
        if t and dt.datetime.fromisoformat(t).astimezone(WIB).date() == now.date():
            n += 1
    return n


def boleh_tayang(now):
    a, b = (dt.time(*x) for x in JENDELA)
    return a <= now.timetz().replace(tzinfo=None) <= b


def terbit_terakhir():
    import base64
    d = json.loads(gh(f"repos/{REPO}/contents/data/riwayat.jsonl"))
    raw = base64.b64decode(d["content"]).decode() if d.get("content") else \
        subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/data/riwayat.jsonl"],
                       check=True, text=True, capture_output=True).stdout
    ts = [json.loads(x).get("terbit") for x in raw.splitlines() if x.strip()]
    ts = [dt.datetime.fromisoformat(t) for t in ts if t]
    return max(ts) if ts else None


def _riwayat_ids():
    import base64
    d = json.loads(gh(f"repos/{REPO}/contents/data/riwayat.jsonl"))
    raw = base64.b64decode(d["content"]).decode() if d.get("content") else \
        subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/data/riwayat.jsonl"],
                       check=True, text=True, capture_output=True).stdout
    return {json.loads(x).get("id") for x in raw.splitlines() if x.strip()}


def sudah_jalan(wf, sejak, inputs=None):
    runs = json.loads(gh(f"repos/{REPO}/actions/workflows/{wf}/runs?per_page=20"))["workflow_runs"]
    baru = [r for r in runs if dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) >= sejak - dt.timedelta(minutes=2)]
    if wf == "terbit-rilis.yml" and inputs:  # run yang mati sebelum mencatat hasil diulang (28 Des 2026), paling banyak 3 kali
        if any(r.get("id") == inputs["id"] and str(r.get("status", "")).startswith("terbit") for r in _riwayat()) or any(r["status"] != "completed" for r in runs):
            return True
        return len(baru) >= 3
    if wf != "produksi.yml":
        return bool(baru)
    # produksi per slot: selesai bila id slot sudah ada di riwayat. Bila belum: tunggu run yang masih jalan,
    # dan ulang paling cepat 60 menit setelah run terakhir (mis. kuota TTS harian habis sampai 15:00 WIB).
    if f"{sejak.date().isoformat()}-{(inputs or {}).get('slot')}" in _riwayat_ids():
        return True
    if any(r["status"] != "completed" for r in runs):
        return True
    if baru:
        akhir = max(dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) for r in baru)
        return dt.datetime.now(dt.timezone.utc) - akhir < dt.timedelta(minutes=60)
    return False


def _riwayat():
    import base64
    d = json.loads(gh(f"repos/{REPO}/contents/data/riwayat.jsonl"))
    raw = base64.b64decode(d["content"]).decode() if d.get("content") else \
        subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/data/riwayat.jsonl"],
                       check=True, text=True, capture_output=True).stdout
    return [json.loads(x) for x in raw.splitlines() if x.strip()]


def _jalan(wf):
    runs = json.loads(gh(f"repos/{REPO}/actions/workflows/{wf}/runs?per_page=10"))["workflow_runs"]
    return runs, any(r["status"] != "completed" for r in runs)


# ---------- Satu reel per hari dari stok yang lulus kurasi (pemilik 27 Des 2026 18:49) ----------
# Senin, Rabu, Jumat = harga wajar (slot a); hari lain = antrean topik bertemuan. Produksi H-1 atau lebih awal, dinilai kurasi.py, direvisi bila belum
# lulus, dan hanya yang berstatus "lulus" yang tayang. Tidak ada yang lulus = hari itu kosong.
HARI_WAJAR = (0, 2, 4)
JAM_TAYANG = {True: (11, 45), False: (18, 45)}  # harga wajar siang, lainnya malam: reel 20 rb, 14 rb (siang) dan 41 rb views (18:52)
STOK_HARI = 4        # hari yang disiapkan ke depan, termasuk hari ini


def _kurasi():
    try:
        return json.loads(subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/data/kurasi.json"],
                                         check=True, text=True, capture_output=True).stdout or "{}")
    except subprocess.CalledProcessError as e:
        if "404" in (e.stderr or ""):
            return {}
        raise


def keadaan(akhiran, riw, K):
    """(status, id): None belum dibuat, baru, revisi, lulus, ditahan, terbit. `akhiran` = id penuh (slot a) atau nama slot antrean."""
    rs = [r for r in riw if str(r.get("id", "")) == akhiran or str(r.get("id", "")).endswith(f"-{akhiran}")]
    if any(str(r.get("status", "")).startswith(("terbit", "dihapus")) for r in rs):
        return "terbit", None
    if not rs:
        return None, None
    rid = rs[-1]["id"]; s = K.get(rid, {}).get("status")
    return ("baru" if s in (None, "ulang") else s), rid


def rencana(now, riw, K, terbit_n, rutin_gagal=False):
    """[(tanggal, jenis, kunci, topik, kw, status, id)] untuk STOK_HARI hari, urut tanggal.
    rutin_gagal: harga wajar hari ini sudah ditolak dua kali; harinya diisi stok antrean supaya tidak kosong dan tidak menghalangi produksi topik lain (28 Des 2026)."""
    antre = [(q, t, kw, *keadaan(q, riw, K)) for q, t, kw in ANTREAN]
    antre = [x for x in antre if x[3] not in ("terbit", "ditahan")]; out = []
    for d in range(STOK_HARI):
        tgl = now.date() + dt.timedelta(days=d); a = f"{tgl.isoformat()}-a"; sa, ia = keadaan(a, riw, K)
        if d == 0 and terbit_n >= MAKS_HARI:
            continue
        if sa not in ("ditahan", "terbit") and (tgl.weekday() in HARI_WAJAR or not antre) and not (d == 0 and rutin_gagal and sa is None and antre):
            out.append((tgl, "rutin", "a", None, {}, sa, ia))
        elif antre:
            q, t, kw, s, i = antre.pop(0); out.append((tgl, "antrean", q, t, kw, s, i))
    return out


def putuskan(now, riw, K, terbit_n, boleh_tayang_sekarang=True, usang=lambda rid: False, rutin_gagal=False):
    """Satu tindakan (workflow, inputs) atau None. Fungsi murni supaya bisa diuji tanpa GitHub."""
    R = rencana(now, riw, K, terbit_n, rutin_gagal); hari = now.date()
    if terbit_n < MAKS_HARI and boleh_tayang_sekarang:
        ini = [x for x in R if x[0] == hari]
        jam = dt.time(*JAM_TAYANG[hari.weekday() in HARI_WAJAR])
        if ini and ini[0][5] == "lulus" and now.time() >= jam:
            return "terbit-rilis.yml", {"id": ini[0][6]}
        if now.time() >= dt.time(18, 45):  # reel hari ini belum lulus: pakai stok antrean yang sudah lulus
            for q, *_ in ANTREAN:
                s, i = keadaan(q, riw, K)
                if s == "lulus":
                    return "terbit-rilis.yml", {"id": i}
    for tgl, jenis, slot, t, kw, s, rid in R:
        d = (tgl - hari).days
        if s == "baru":
            if usang(rid):  # bentuk 3D sudah jenuh di reel terbit (pemilik 27 Des 2026): segarkan sebelum dinilai
                return "render-ulang.yml", {"id": rid, "gaya": "sinema3d"}
            return "kurasi.yml", {"id": rid}
        if s not in (None, "revisi"):
            continue
        if jenis == "rutin" and not (d == 0 and now.hour < 19 or d == 1 and now.hour >= 17):
            continue  # harga wajar memakai harga penutupan terbaru: dibuat setelah 17:00 hari sebelumnya, bukan lebih awal
        e = K.get(rid or "", {})
        if s == "revisi" and e.get("bidang") == ["visual"] and e.get("sinema3d"):
            return "render-ulang.yml", {"id": rid, "gaya": "sinema3d"}
        inp = {"slot": slot, "posting": "false", "tanggal": (tgl if jenis == "rutin" else hari).isoformat(), **({"topik": t} if t else {}), **kw}
        return "produksi.yml", {**inp, **({"revisi": rid} if s == "revisi" else {})}
    return None


def _gagal_beruntun(wf, now):
    """True bila workflow ini sebaiknya menunggu: gagal 2 kali sejak kuota terakhir reset, atau gagal kurang dari 60 menit lalu."""
    runs, _ = _jalan(wf); w = lambda r: dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
    reset = max(r - dt.timedelta(days=1) if r > now else r for r in (now.replace(hour=h, minute=0, second=0, microsecond=0) for h in (7, 15)))
    g = [r for r in runs if r.get("conclusion") == "failure" and w(r) >= reset]
    return len(g) >= 2 or any(now - w(r) < dt.timedelta(minutes=60) for r in g)


def _rutin_gagal(now):
    """True bila hari ini hari harga wajar dan produksi sudah gagal dua kali atau lebih sejak 00:00 WIB."""
    if now.weekday() not in HARI_WAJAR:
        return False
    runs, _ = _jalan("produksi.yml"); nol = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return sum(r.get("conclusion") == "failure" and dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) >= nol for r in runs) >= 2


def harian(now):
    if any(_jalan(w)[1] for w in ("produksi.yml", "kurasi.yml", "render-ulang.yml", "terbit-rilis.yml")):
        return
    import segar
    riw = segar.unik(_riwayat()); hari = now.date().isoformat(); byid = {r.get("id"): r for r in riw}
    akhir = terbit_terakhir()
    n, rg = terbit_hari_ini(now), _rutin_gagal(now)
    if rg and any(t == hari and keadaan(i, riw, {})[0] != "terbit" for t, _, _, i in TERBIT):
        n = max(n, MAKS_HARI)  # harinya sudah terisi reel yang dijadwalkan pemilik (TERBIT); stok dipakai untuk besok
    a = putuskan(now, riw, _kurasi(), n, boleh_tayang(now) and (not akhir or now - akhir >= JARAK_MIN),
                 lambda rid: rid in byid and segar.perlu_disegarkan(byid[rid], riw, hari), rg)
    if a and not _gagal_beruntun(a[0], now):
        picu(*a)


def picu(wf, inputs):
    a = [f"repos/{REPO}/actions/workflows/{wf}/dispatches", "-X", "POST", "-f", "ref=main"]
    for k, v in inputs.items():
        a += ["-f", f"inputs[{k}]={v}"]
    gh(*a)
    print(dt.datetime.now(WIB).strftime("%F %T"), "picu", wf, inputs, flush=True)


def main():
    import mode
    if not mode.boom():
        import detak_lama
        return detak_lama.main()
    mulai = time.time()
    while time.time() - mulai < BATAS:
        now = dt.datetime.now(WIB)
        try:
            harian(now)
        except subprocess.CalledProcessError as e:
            print("jadwal harian gagal", e.stderr[:200], flush=True)
        for wf, t, inp in jatuh_tempo(now):
            # tugas produksi hanya dipicu dalam 6 jam setelah jatuh tempo (tidak mengejar jadwal lama)
            if now - t > dt.timedelta(hours=10 if wf == "produksi.yml" else 6):
                continue
            try:
                prio = PRIORITAS.get(t.date().isoformat(), [])
                if wf == "produksi.yml" and "topik" not in inp and prio and \
                        not all(f"{t.date().isoformat()}-{x}" in _riwayat_ids() for x in prio):
                    continue  # slot rutin menunggu reel prioritas hari itu selesai diproduksi
                if wf == "terbit-rilis.yml" and inp["id"] not in _riwayat_ids():
                    continue  # reel belum selesai diproduksi
                posting = (wf == "produksi.yml" and inp.get("posting") != "false") or wf == "terbit-rilis.yml"
                if posting and not boleh_tayang(now):
                    continue  # di luar jam tayang: tunggu (slot yang lewat 21:30 gugur, tidak tayang tengah malam)
                if posting:
                    akhir = terbit_terakhir()
                    if akhir and now - akhir < jarak_min(now):
                        continue
                    if terbit_hari_ini(now) >= maks_hari(now) and inp.get("paksa") != "true":
                        continue
                if not sudah_jalan(wf, t, inp):
                    picu(wf, inp)
            except subprocess.CalledProcessError as e:
                print("gagal", wf, e.stderr[:200], flush=True)
        time.sleep(120)
    picu("detak.yml", {})


if __name__ == "__main__":
    main()
