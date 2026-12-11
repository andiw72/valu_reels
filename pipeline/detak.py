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
          ("2026-12-12", 15, 2, "e", "wapres_lhkpn", {"posting": "false"})]

# slot yang harus selesai diproduksi dulu sebelum slot rutin (a/b) hari itu boleh dipicu (kuota TTS gratis ~2-3 reel/hari)
PRIORITAS = {"2026-12-12": ["c", "e"]}
# terbitkan reel yang sudah diproduksi tanpa posting: (tanggal, jam, menit, id reel)
TERBIT = [("2026-12-12", 17, 15, "2026-12-12-e")]


def gh(*a):
    return subprocess.run(["gh", "api", *a], check=True, text=True, capture_output=True).stdout


def jatuh_tempo(now):
    """Daftar (workflow, waktu jatuh tempo terakhir <= now, inputs)."""
    hari = now.date(); out = []
    for jam, mnt, slot in ((11, 17, "a"), (18, 17, "b")):
        t = dt.datetime.combine(hari, dt.time(jam, mnt), WIB)
        if t <= now:
            out.append(("produksi.yml", t, {"slot": slot, "posting": "true", "otomatis": "true"}))
    for tgl, jam, mnt, rid in TERBIT:
        t = dt.datetime.combine(dt.date.fromisoformat(tgl), dt.time(jam, mnt), WIB)
        if t <= now and t.date() == hari:
            out.append(("terbit-rilis.yml", t, {"id": rid}))
    for tgl, jam, mnt, slot, topik, *tambah in EKSTRA:  # posting tambahan sekali jalan (pengganti reel yang dihapus pemilik)
        t = dt.datetime.combine(dt.date.fromisoformat(tgl), dt.time(jam, mnt), WIB)
        if t <= now and t.date() == hari:
            out.append(("produksi.yml", t, {"slot": slot, "topik": topik, "posting": "true", "otomatis": "true", **(tambah[0] if tambah else {})}))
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
    senin = dt.datetime.combine(hari - dt.timedelta(days=hari.weekday()), dt.time(7, 7), WIB)
    if senin <= now:
        out.append(("belajar.yml", senin, {}))
    return out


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
                if not sudah_jalan(wf, t, inp):
                    picu(wf, inp)
            except subprocess.CalledProcessError as e:
                print("gagal", wf, e.stderr[:200], flush=True)
        time.sleep(120)
    picu("detak.yml", {})


if __name__ == "__main__":
    main()
