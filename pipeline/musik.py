"""Musik latar buatan sendiri (bebas lisensi): pad akor lembut, arpeggio pluck, kick dan hi-hat tipis, sekitar 100 BPM.
Variasi progresi akor, tempo, dan nada dasar dari seed, jadi tiap reel tidak sama persis.

python3 pipeline/musik.py OUT.wav DETIK [SEED]
"""
import sys

import numpy as np
import soundfile as sf

SR = 48000
PROG = [[0, 5, 3, 4], [0, 4, 5, 3], [5, 3, 0, 4], [0, 3, 4, 4], [0, 5, 1, 4]]  # derajat skala mayor (I, vi, IV, V, ...)
MAYOR = [0, 2, 4, 5, 7, 9, 11]


def _akor(derajat, dasar):
    a = [MAYOR[(derajat + k) % 7] + 12 * ((derajat + k) // 7) for k in (0, 2, 4)]
    return [dasar + x for x in a]


def _f(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _env(n, a, r):
    e = np.ones(n, np.float32); ia, ir = int(a * SR), int(r * SR)
    if ia:
        e[:ia] = np.linspace(0, 1, ia)
    if ir:
        e[-ir:] *= np.linspace(1, 0, ir)
    return e


def _lpf(x, a):
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):  # satu kutub; cukup cepat untuk < 1 menit audio di runner
        s += a * (x[i] - s); y[i] = s
    return y


# suasana per reel (variasi 20 Des 2026): tempo, lapisan, dan kekuatan arpeggio/drum berbeda; tidak ada BPM optimal yang terbukti
# (riset 20 Des 2026), jadi tujuannya keragaman antar reel, bukan satu tempo terbaik.
SUASANA = {"tenang": dict(bpm=[84, 88, 92], arp=0.6, drum=0.5), "tegang": dict(bpm=[108, 112, 116], arp=1.2, drum=1.2),
           "ceria": dict(bpm=[100, 104, 108], arp=1.0, drum=1.0), "minimal": dict(bpm=[90, 96], arp=0.35, drum=0.0)}


def buat(detik, seed=0, suasana=None):
    rng = np.random.default_rng(seed)
    sa = SUASANA.get(suasana) or dict(bpm=[92, 96, 100, 104], arp=1.0, drum=1.0)
    bpm = float(rng.choice(sa["bpm"])); beat = 60 / bpm; bar = 4 * beat
    dasar = int(rng.choice([57, 58, 60, 62]))  # A3..D4
    prog = PROG[int(rng.integers(len(PROG)))]
    N = int(detik * SR) + SR; out = np.zeros(N, np.float32); t = np.arange(int(bar * SR)) / SR
    nbar = int(np.ceil(detik / bar)) + 1
    for b in range(nbar):
        i0 = int(b * bar * SR); ak = _akor(prog[b % 4], dasar)
        pad = sum(np.sin(2 * np.pi * _f(m - 12) * t + rng.uniform(0, 6)) + 0.3 * np.sin(2 * np.pi * _f(m) * 1.003 * t) for m in ak)
        pad = (pad * _env(len(t), 0.6, 0.6) * 0.05).astype(np.float32)
        bas = (np.sin(2 * np.pi * _f(ak[0] - 24) * t) * _env(len(t), 0.02, 0.3) * 0.08).astype(np.float32)
        seg = pad + bas
        for k in range(8):  # arpeggio 1/8
            m = ak[k % 3] + (12 if k >= 4 else 0); n = int(beat / 2 * SR); tt = np.arange(n) / SR
            pl = sa["arp"] * (np.sin(2 * np.pi * _f(m) * tt) * np.exp(-tt * 9) * 0.035) + sa["arp"] * np.sin(2 * np.pi * _f(m) * 2 * tt) * np.exp(-tt * 14) * 0.01
            j = int(k * beat / 2 * SR); seg[j:j + n] += pl[:len(seg) - j].astype(np.float32)
        for k in range(4):  # kick tiap ketuk, hi-hat di sela
            n = int(0.25 * SR); tt = np.arange(n) / SR
            kick = np.sin(2 * np.pi * (50 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12) * 0.09 * sa["drum"]
            j = int(k * beat * SR); seg[j:j + n] += kick[:len(seg) - j].astype(np.float32)
            n2 = int(0.05 * SR); hh = rng.standard_normal(n2) * np.exp(-np.arange(n2) / SR * 80) * 0.012 * sa["drum"]
            hh = np.diff(hh, prepend=0)
            j2 = int((k + 0.5) * beat * SR); seg[j2:j2 + n2] += hh[:len(seg) - j2].astype(np.float32)
        if i0 >= N:
            break
        m = min(len(seg), N - i0); out[i0:i0 + m] += seg[:m]
    out = out[:int(detik * SR)]
    out = 0.7 * out + 0.3 * _lpf(out, 0.25)
    rv = np.zeros_like(out)  # gema sederhana untuk ruang
    for d, g in ((0.11, 0.25), (0.23, 0.15), (0.37, 0.08)):
        k = int(d * SR); rv[k:] += out[:-k] * g
    y = out + rv
    return (y / (np.abs(y).max() + 1e-9) * 0.8).astype(np.float32)


if __name__ == "__main__":
    a = sys.argv[1:]
    sf.write(a[0], buat(float(a[1]), int(a[2]) if len(a) > 2 else 0), SR)
