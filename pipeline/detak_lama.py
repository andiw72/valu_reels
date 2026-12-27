"""VERSI LAMA (2 reel per hari, sebelum 27 Des 2026). Dipakai hanya bila data/mode.json berisi "lama" (pipeline/mode.py). Jangan dikembangkan di sini.
Penjadwal cadangan (detak). Cron GitHub tidak memicu workflow di repo ini (10 Des 2026: nol run 'schedule'),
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
]
ANTREAN_PER_HARI = 1
# draf untuk direvisi pemilik (tidak diposting): workflow uji-reel suara Gemini, hasil di prerelease uji-*
UJI = [("2026-12-13", 15, 30, {"topik": "berita_makro", "suara": "asli", "voxel": "0",
                                "berita_link": "https://www.cnbcindonesia.com/news/20261211164840-4-793403/sudah-terserap-98-anggaran-subsidi-bbm-bisa-bengkak-ke-rp800-t"}),
       ("2026-12-13", 16, 0, {"topik": "rapikan_2027", "suara": "asli", "voxel": "0"}),
       ("2026-12-13", 16, 30, {"topik": "simpanan_timpang", "suara": "asli", "voxel": "0"})]

# slot yang harus selesai diproduksi dulu sebelum slot rutin (a/b) hari itu boleh dipicu (kuota TTS gratis ~2-3 reel/hari)
PRIORITAS = {"2026-12-12": ["c", "e", "k", "l"]}  # slot rutin menunggu reel prioritas hari itu
# terbitkan reel yang sudah diproduksi tanpa posting: (tanggal, jam, menit, id reel)
# 2026-12-12-e (Wapres) TIDAK diterbitkan: suaranya Chirp, pemilik 12 Des 17:56 hanya mau suara Gemini.
TERBIT = [("2026-12-28", 18, 40, "2026-12-27-c1"),   # permintaan pemilik 27 Des 2026 23:20: posting contoh jatuh_80 (reel kedua hari itu)
          ("2026-12-20", 18, 15, "2026-12-17-r1")]  # repost r1 versi render ulang; ikut mode GAS 20 Des
# 2026-12-12-l (SIMP suara Chirp) TIDAK diterbitkan: pemilik 20:09 hanya mau suara Orus


def gh(*a):
    return subprocess.run(["gh", "api", *a], check=True, text=True, capture_output=True).stdout


def jatuh_tempo(now):
    """Daftar (workflow, waktu jatuh tempo terakhir <= now, inputs)."""
    hari = now.date(); out = []
    slots = [(11, 17, "a"), (19, 17, "b")]  # slot b 19:17 sejak 12 Des 2026 (puncak penonton malam)
    if uji_frekuensi(hari):  # eksperimen 3 reel/hari (20 Des 2026): slot c 15:17 Selasa/Kamis/Sabtu
        slots.append((15, 17, "c"))
    for jam, mnt, slot in slots:
        t = dt.datetime.combine(hari, dt.time(jam, mnt), WIB)
        if t <= now:
            out.append(("produksi.yml", t, {"slot": slot, "posting": "true", "otomatis": "true"}))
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
MAKS_HARI = 2  # maksimal posting per hari WIB (diagnosa 16 Des 2026: 14 Des terbit 7 reel, semua non-harga-wajar TURUN)
# Eksperimen frekuensi (autopilot pemilik 20 Des 2026 02:17 "perbaiki jadwal dari self-learning"). Data 37 reel sampai 20 Des:
# median views per reel 292 (1 reel/hari, n=4), 612 (2/hari, n=6), 1.524 (3/hari, n=9), 217 (4+/hari, n=10). Sampel kecil dan
# bercampur topik, jadi diuji terkendali: hari Selasa/Kamis/Sabtu 21 Des 2026-3 Jan 2027 boleh 3 reel (slot c 15:17), hari lain tetap 2.
# Evaluasi 4 Jan 2027 (riset harian): bandingkan median views per reel dan total views per hari antara hari 3 dan hari 2;
# pertahankan bila median per reel tidak turun > 20% dan total per hari naik, kalau tidak kembalikan ke 2.
UJI_FREKUENSI = (dt.date(2026, 12, 21), dt.date(2027, 1, 3), {1, 3, 5})


def uji_frekuensi(hari):
    a, b, hr = UJI_FREKUENSI
    return a <= hari <= b and hari.weekday() in hr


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
    return 3 if uji_frekuensi(now.date()) else MAKS_HARI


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


def antrean(now):
    """Jalankan antrean pemilik. True selama antrean belum habis (slot rutin ditahan)."""
    riw = _riwayat(); st = {}
    for q, *_ in ANTREAN:
        rs = [r for r in riw if str(r.get("id", "")).endswith(f"-{q}")]
        # status "dihapus" (pemilik minta ganti versi baru, mis. 2026-12-13-q1 diganti q1b) = sudah selesai, draf lama tidak diterbitkan ulang
        st[q] = ("terbit" if any(str(r.get("status", "")).startswith(("terbit", "dihapus")) for r in rs) else "draft" if rs else None,
                 next((r["id"] for r in reversed(rs)), None))
    if all(v[0] == "terbit" for v in st.values()):
        return False
    # produksi: item pertama yang belum ada sama sekali; satu per satu; gagal (kuota habis) diulang paling cepat 60 menit kemudian
    runs, sibuk = _jalan("produksi.yml")
    belum = [(q, t, kw) for q, t, kw in ANTREAN if st[q][0] is None]
    if belum and not sibuk:
        akhir = max((dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) for r in runs), default=None)
        # kuota reset 15:00 WIB (Gemini) dan 07:00 WIB (gambar Cloudflare, 00:00 UTC): dua kali gagal sejak reset terakhir
        # = tunggu reset berikutnya
        reset = max(r - dt.timedelta(days=1) if r > now else r
                    for r in (now.replace(hour=h, minute=0, second=0, microsecond=0) for h in (7, 15)))
        gagal = sum(1 for r in runs if r.get("conclusion") == "failure"
                    and dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) >= reset)
        if gagal < 2 and (not akhir or now - akhir >= dt.timedelta(minutes=60) or runs[0].get("conclusion") == "success"):
            q, t, kw = belum[0]
            picu("produksi.yml", {"slot": q, "topik": t, "posting": "false", **kw})
    # draf lama yang bentuk 3D-nya sudah jenuh di reel terbit dirender ulang (suara tetap) sebelum boleh tayang (pemilik 27 Des 2026)
    import segar
    runs_u, sibuk_u = _jalan("render-ulang.yml"); hari = now.date().isoformat(); drafs = {v[1] for v in st.values() if v[0] == "draft"}
    gagal_u = sum(1 for r in runs_u if r.get("conclusion") == "failure" and dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")).astimezone(WIB).date() == now.date())
    usang = [r["id"] for r in segar.unik(riw) if r.get("id") in drafs and segar.perlu_disegarkan(r, riw, hari)]
    if usang and gagal_u < 2 and not sibuk_u:
        picu("render-ulang.yml", {"id": usang[0], "gaya": "sinema3d"}); sibuk_u = True
    if gagal_u >= 2:
        usang = []  # render ulang gagal dua kali hari ini: jangan menahan jadwal tayang
    # terbit: berurutan; item pertama yang belum terbit harus sudah jadi draf
    berikut = next((q for q, *_ in ANTREAN if st[q][0] != "terbit"), None)
    if berikut and st[berikut][0] == "draft" and boleh_tayang(now) and st[berikut][1] not in usang and not sibuk_u:
        akhir_t = terbit_terakhir()
        _, sibuk_t = _jalan("terbit-rilis.yml")
        q_hari = sum(1 for r in riw if r.get("terbit") and str(r.get("id", "")).rsplit("-", 1)[-1] in {x[0] for x in ANTREAN}
                     and dt.datetime.fromisoformat(r["terbit"]).astimezone(WIB).date() == now.date())
        if not sibuk_t and (not akhir_t or now - akhir_t >= jarak_min(now)) and terbit_hari_ini(now) < maks_hari(now) and (q_hari < ANTREAN_PER_HARI or gas(now)):
            picu("terbit-rilis.yml", {"id": st[berikut][1]})
    return True


def picu(wf, inputs):
    a = [f"repos/{REPO}/actions/workflows/{wf}/dispatches", "-X", "POST", "-f", "ref=main"]
    for k, v in inputs.items():
        a += ["-f", f"inputs[{k}]={v}"]
    gh(*a)
    print(dt.datetime.now(WIB).strftime("%F %T"), "picu", wf, inputs, flush=True)


def main():
    mulai = time.time()
    while time.time() - mulai < BATAS:
        now = dt.datetime.now(WIB)
        try:
            aktif = antrean(now)
        except subprocess.CalledProcessError as e:
            print("antrean gagal", e.stderr[:200], flush=True); aktif = True
        for wf, t, inp in jatuh_tempo(now):
            terbit_khusus = wf == "terbit-rilis.yml" and inp.get("id") in {x[3] for x in TERBIT}
            if aktif and not terbit_khusus and (wf == "terbit-rilis.yml" or (wf == "produksi.yml" and inp.get("slot") != "a")):
                continue  # antrean pemilik didahulukan; slot rutin b menunggu, slot a tetap jalan (16 Des 2026)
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
