"""Penjadwal cadangan (detak). Cron GitHub tidak memicu workflow di repo ini (10 Des 2026: nol run 'schedule'),
jadi workflow `detak` berjalan terus: tidur, memicu workflow yang jatuh tempo lewat workflow_dispatch, lalu memicu
dirinya sendiri sebelum batas 6 jam. workflow_dispatch dengan GITHUB_TOKEN memang diizinkan memicu run baru.
Duplikat dicegah: tugas hanya dipicu bila belum ada run workflow itu sejak waktu jatuh temponya.
"""
import datetime as dt
import json
import os
import subprocess
import time

WIB = dt.timezone(dt.timedelta(hours=7))
REPO = os.environ.get("GITHUB_REPOSITORY", "andiw72/valu_reels")
BATAS = 5.6 * 3600  # detik, sebelum batas job 6 jam


def gh(*a):
    return subprocess.run(["gh", "api", *a], check=True, text=True, capture_output=True).stdout


def jatuh_tempo(now):
    """Daftar (workflow, waktu jatuh tempo terakhir <= now, inputs)."""
    hari = now.date(); out = []
    for jam, mnt, slot in ((11, 17, "a"), (18, 17, "b")):
        t = dt.datetime.combine(hari, dt.time(jam, mnt), WIB)
        if t <= now:
            out.append(("produksi.yml", t, {"slot": slot, "posting": "true", "otomatis": "true"}))
    k = now.replace(minute=23, second=0, microsecond=0)
    if k > now:
        k -= dt.timedelta(hours=1)
    if k.hour % 2:
        k -= dt.timedelta(hours=1)
    out.append(("komentar.yml", k, {"dry": "false"}))
    senin = dt.datetime.combine(hari - dt.timedelta(days=hari.weekday()), dt.time(7, 7), WIB)
    if senin <= now:
        out.append(("belajar.yml", senin, {}))
    return out


def sudah_jalan(wf, sejak):
    runs = json.loads(gh(f"repos/{REPO}/actions/workflows/{wf}/runs?per_page=10"))["workflow_runs"]
    return any(dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) >= sejak - dt.timedelta(minutes=2) for r in runs)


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
            if now - t > dt.timedelta(hours=6):
                continue
            try:
                if not sudah_jalan(wf, t):
                    picu(wf, inp)
            except subprocess.CalledProcessError as e:
                print("gagal", wf, e.stderr[:200], flush=True)
        time.sleep(120)
    picu("detak.yml", {})


if __name__ == "__main__":
    main()
