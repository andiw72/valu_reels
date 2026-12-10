"""Pustaka aset voxel buatan kode (gratis, konsisten, dibuat ulang saat produksi): renderer voxel 3D mini (OpenCV).
Tokoh persona (topik.TOKOH) x pose, maskot Koin x pose, latar kamar/meja/kedai/kantor. Dipakai `remotion/src/voxel.tsx`.

python3 pipeline/voxel_aset.py <folder_keluar>      (mis. remotion/public/voxel/pustaka)
"""
import math
import os
import sys

import cv2
import numpy as np

SS = 2  # supersampling


def rot(v, ax, deg, piv):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); x, y, z = v[0] - piv[0], v[1] - piv[1], v[2] - piv[2]
    if ax == "x": y, z = y * c - z * s, y * s + z * c
    elif ax == "y": x, z = x * c + z * s, -x * s + z * c
    else: x, y = x * c - y * s, x * s + y * c
    return (x + piv[0], y + piv[1], z + piv[2])


class Box:
    def __init__(self, p0, size, col, rots=(), grid=1.0, emit=0.0, decal=False):
        x, y, z = p0; w, h, d = size
        self.v = [(x + dx * w, y + dy * h, z + dz * d) for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)]
        for ax, deg, piv in rots:
            self.v = [rot(p, ax, deg, piv) for p in self.v]
        self.col = np.array(col[::-1], float)  # BGR
        self.size = size; self.grid = grid; self.emit = emit; self.decal = decal


FACES = [((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)), ((0, 4, 5, 1), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)),
         ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1))]
LIGHT = np.array([-0.35, 0.55, -0.75]); LIGHT /= np.linalg.norm(LIGHT)


class Cam:
    def __init__(self, pos, look, f, W, H):
        self.p = np.array(pos, float); fwd = np.array(look, float) - self.p; fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
        self.R = np.stack([right, up, fwd]); self.f = f; self.W = W; self.H = H

    def proj(self, v):
        c = self.R @ (np.array(v) - self.p)
        return (self.W / 2 + self.f * c[0] / c[2], self.H / 2 - self.f * c[1] / c[2], c[2])


def render(boxes, cam, bg=None, alpha=False):
    W, H = cam.W, cam.H
    img = np.zeros((H, W, 3), np.uint8) if bg is None else bg.copy()
    mask = np.zeros((H, W), np.uint8)
    polys = []
    for b in boxes:
        V = [np.array(v, float) for v in b.v]
        for idx, _ in FACES:
            P = [V[i] for i in idx]
            n = np.cross(P[1] - P[0], P[3] - P[0]); nn = np.linalg.norm(n)
            if nn == 0: continue
            n /= nn; ctr = sum(P) / 4
            if np.dot(n, cam.p - ctr) <= 0: continue
            pr = [cam.proj(p) for p in P]
            if min(q[2] for q in pr) <= 0.05: continue
            sh = 0.55 + 0.55 * max(0.0, float(np.dot(n, LIGHT)))
            col = np.clip(b.col * (sh + b.emit) + b.emit * 40, 0, 255)
            polys.append((float(np.linalg.norm(cam.p - ctr)) - (3.0 if b.decal else 0.0), pr, col, P, b))
    polys.sort(key=lambda t: -t[0])
    for _, pr, col, P, b in polys:
        pts = np.array([[q[0] * 16, q[1] * 16] for q in pr], np.int32)
        cv2.fillPoly(img, [pts], col.tolist(), cv2.LINE_AA, shift=4)
        cv2.fillPoly(mask, [pts], 255, cv2.LINE_AA, shift=4)
        # garis voxel halus di permukaan
        if b.grid:
            e1, e2 = P[1] - P[0], P[3] - P[0]; l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
            dark = (col * 0.86).tolist()
            for L, ea, eb, a0 in ((l1, e1, e2, P[0]), (l2, e2, e1, P[0])):
                k = int(L / b.grid)
                for i in range(1, k):
                    if k > 40: break
                    s = a0 + ea * (i / (L / b.grid)) if False else a0 + ea * (i * b.grid / L)
                    q0, q1 = cam.proj(s), cam.proj(s + eb)
                    cv2.line(img, (int(q0[0] * 16), int(q0[1] * 16)), (int(q1[0] * 16), int(q1[1] * 16)), dark, 1, cv2.LINE_AA, shift=4)
        cv2.polylines(img, [pts], True, (col * 0.72).tolist(), 1, cv2.LINE_AA, shift=4)
    if alpha:
        return np.dstack([img, mask])
    return img


# ---------------------------------------------------------------- tokoh
KULIT = [(236, 192, 160), (214, 164, 122), (184, 132, 92), (150, 104, 70)]


def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# pose lengan: rotasi (sumbu, derajat) di bahu; x+ = ke depan (ke kamera), z = angkat ke samping
POSE = {"netral": ([("z", -6)], [("z", 6)]), "bingung": ([("x", 62)], [("z", 150), ("x", 15)]),
        "mikir": ([("x", 88), ("z", 28)], [("x", 82), ("z", -28)]), "senang": ([("z", -158)], [("z", 158)]),
        "dadah": ([("z", -8)], [("z", 138)]), "kaget": ([("z", -125), ("x", 20)], [("z", 125), ("x", 20)]),
        "sedih": ([("z", -2), ("x", 10)], [("z", 2), ("x", 10)])}
WAJAH = {"netral": "senyum", "bingung": "bingung", "mikir": "mikir", "senang": "senang", "dadah": "senyum", "kaget": "kaget", "sedih": "sedih"}


def manusia(pose, p):
    kulit = KULIT[p.get("kulit", 1) % 4]; baju = hex2rgb(p.get("baju", "#C2410C"))
    celana = (40, 44, 58) if p.get("jilbab") else (70, 64, 56); sepatu = (235, 235, 235)
    B = [Box((-1.6, 0, -0.9), (1.4, 1.0, 2.0), sepatu), Box((0.2, 0, -0.9), (1.4, 1.0, 2.0), sepatu),
         Box((-1.5, 1, -0.7), (1.3, 5.0, 1.5), celana), Box((0.2, 1, -0.7), (1.3, 5.0, 1.5), celana),
         Box((-1.9, 6, -1.0), (3.8, 4.6, 2.0), baju)]
    for side, rr in zip((-1, 1), POSE[pose]):
        x0 = -3.1 if side < 0 else 1.9; piv = (x0 + 0.6, 10.4, 0)
        rots = [(ax, deg, piv) for ax, deg in rr]
        B += [Box((x0, 6.2, -0.6), (1.2, 4.4, 1.2), baju, rots), Box((x0 + 0.05, 5.0, -0.55), (1.1, 1.2, 1.1), kulit, rots)]
        if pose == "bingung" and side < 0:
            B += [Box((x0 - 0.1, 4.0, -1.0), (1.4, 2.2, 0.3), (25, 30, 40), rots)]
    if p.get("jilbab"):
        hj = hex2rgb(p["jilbab"])
        B += [Box((-2.2, 10.4, -1.6), (4.4, 4.4, 3.4), hj), Box((-2.6, 9.6, -1.2), (5.2, 1.6, 2.6), hj),
              Box((-1.7, 10.9, -1.75), (3.4, 3.0, 0.3), kulit)]
    else:
        rambut = [(30, 26, 24), (52, 36, 26), (20, 20, 22)][p.get("rambut", 0) % 3]
        B += [Box((-2.0, 10.4, -1.5), (4.0, 4.0, 3.2), kulit), Box((-2.15, 13.4, -1.65), (4.3, 1.3, 3.5), rambut),
              Box((-2.15, 11.6, -0.2), (0.5, 2.0, 2.0), rambut), Box((1.65, 11.6, -0.2), (0.5, 2.0, 2.0), rambut),
              Box((-1.9, 13.1, -1.68), (2.6, 0.6, 0.2), rambut)]
        if p.get("rambut", 0) % 3 == 2:
            B += [Box((-2.15, 10.6, 0.8), (4.3, 3.0, 1.0), rambut)]
    mata = (20, 20, 26); w = WAJAH[pose]; z = -1.85 if p.get("jilbab") else -1.62
    if w == "senang":
        B += [Box((-1.2, 12.5, z), (0.9, 0.3, 0.12), mata, decal=True), Box((0.3, 12.5, z), (0.9, 0.3, 0.12), mata, decal=True)]
    elif w == "kaget":
        B += [Box((-1.2, 12.1, z), (0.8, 1.0, 0.12), mata, decal=True), Box((0.4, 12.1, z), (0.8, 1.0, 0.12), mata, decal=True)]
    else:
        B += [Box((-1.1, 12.2, z), (0.7, 0.8, 0.12), mata, decal=True), Box((0.4, 12.2, z), (0.7, 0.8, 0.12), mata, decal=True)]
    mulut = {"senyum": (0.9, 0.25), "senang": (1.4, 0.55), "bingung": (0.8, 0.2), "mikir": (0.6, 0.2), "kaget": (0.8, 0.8), "sedih": (1.0, 0.2)}[w]
    B += [Box((-mulut[0] / 2, 11.2, z), (mulut[0], mulut[1], 0.12), (120, 40, 40), decal=True)]
    B += [Box((-1.6, 11.6, z + 0.03), (0.6, 0.35, 0.1), (232, 140, 130), decal=True), Box((1.0, 11.6, z + 0.03), (0.6, 0.35, 0.1), (232, 140, 130), decal=True)]
    if w in ("bingung", "sedih"):
        d = 15
        B += [Box((-1.2, 13.2, z), (0.8, 0.2, 0.12), mata, [("z", d, (-0.8, 13.3, 0))], decal=True),
              Box((0.4, 13.2, z), (0.8, 0.2, 0.12), mata, [("z", -d, (0.8, 13.3, 0))], decal=True)]
    if p.get("kacamata"):
        k = (15, 15, 18)
        B += [Box((-1.45, 11.9, z - 0.05), (1.3, 0.15, 0.1), k, decal=True), Box((0.15, 11.9, z - 0.05), (1.3, 0.15, 0.1), k, decal=True),
              Box((-1.45, 13.1, z - 0.05), (1.3, 0.15, 0.1), k, decal=True), Box((0.15, 13.1, z - 0.05), (1.3, 0.15, 0.1), k, decal=True),
              Box((-1.45, 11.9, z - 0.05), (0.15, 1.35, 0.1), k, decal=True), Box((1.3, 11.9, z - 0.05), (0.15, 1.35, 0.1), k, decal=True),
              Box((-0.15, 11.9, z - 0.05), (0.15, 1.35, 0.1), k, decal=True), Box((0.15, 11.9, z - 0.05), (0.15, 1.35, 0.1), k, decal=True)]
    return B


def koin(pose):
    B = []; emas = (255, 200, 60); emas2 = (236, 160, 30); R = 4.2
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = i * 0.5, j * 0.5
            if x * x + y * y <= R * R:
                tepi = x * x + y * y > (R - 0.7) ** 2
                B.append(Box((x - 0.25, 5.2 + y - 0.25, -0.9 if tepi else -0.6), (0.5, 0.5, 1.8 if tepi else 1.2), emas2 if tepi else emas, grid=0))
    mata = (25, 25, 30)
    if pose == "senang":
        B += [Box((-1.7, 6.3, -1.05), (1.1, 0.35, 0.15), mata, decal=True), Box((0.6, 6.3, -1.05), (1.1, 0.35, 0.15), mata, decal=True)]
    elif pose == "kaget":
        B += [Box((-1.7, 5.8, -1.05), (1.1, 1.4, 0.15), mata, decal=True), Box((0.6, 5.8, -1.05), (1.1, 1.4, 0.15), mata, decal=True)]
    else:
        B += [Box((-1.6, 6.0, -1.05), (0.9, 1.1, 0.15), mata, decal=True), Box((0.7, 6.0, -1.05), (0.9, 1.1, 0.15), mata, decal=True)]
    m = {"kaget": (0.9, 0.9), "senang": (2.0, 0.6)}.get(pose, (1.6, 0.4))
    B += [Box((-m[0] / 2, 4.2, -1.05), (m[0], m[1], 0.15), (120, 40, 30), decal=True), Box((-2.6, 7.6, -1.0), (1.0, 1.0, 0.1), (255, 245, 200), decal=True, grid=0)]
    B += [Box((-1.6, 0, -0.5), (1.1, 1.3, 1.0), emas2), Box((0.5, 0, -0.5), (1.1, 1.3, 1.0), emas2)]
    piv_l, piv_r = (-4.0, 5.6, 0), (4.0, 5.6, 0)
    a = {"pede": (-50, 50), "tunjuk": (-20, 165), "dadah": (-30, 150), "kaget": (-140, 140), "senang": (-160, 160)}[pose]
    B += [Box((-5.2, 5.0, -0.5), (1.2, 1.0, 1.0), emas2, [("z", a[0], piv_l)]), Box((4.0, 5.0, -0.5), (1.2, 1.0, 1.0), emas2, [("z", a[1], piv_r)])]
    return B


def sprite(boxes, tinggi_px, path, sudut=-18):
    W, H = 900, 1200
    for b in boxes:
        b.v = [rot(v, "y", sudut, (0, 0, 0)) for v in b.v]
    cam = Cam((0, 7.5, -38), (0, 7.0, 0), 1300 * SS, W * SS, H * SS)
    im = render(boxes, cam, alpha=True)
    ys, xs = np.where(im[:, :, 3] > 8)
    im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = tinggi_px / im.shape[0]
    im = cv2.resize(im, (max(1, int(im.shape[1] * s)), tinggi_px), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, im)


# ---------------------------------------------------------------- latar
def kota(img, x0, y0, x1, y1, seed=3):
    rng = np.random.default_rng(seed)
    g = np.linspace(0, 1, y1 - y0)[:, None]
    img[y0:y1, x0:x1] = (np.array([60, 28, 14]) * (1 - g) + np.array([110, 52, 22]) * g)[:, None, :].astype(np.uint8)
    x = x0
    while x < x1:
        w = int(rng.integers(50, 130)); h = int(rng.integers(150, (y1 - y0) - 40))
        top = y1 - h; c = (int(rng.integers(55, 80)), int(rng.integers(30, 45)), int(rng.integers(18, 28)))
        cv2.rectangle(img, (x, top), (min(x1, x + w), y1), c, -1)
        for wy in range(top + 14, y1 - 10, 26):
            for wx in range(x + 10, min(x1, x + w) - 10, 22):
                if rng.random() < 0.38:
                    cv2.rectangle(img, (wx, wy), (wx + 9, wy + 12), (90, 205, 255) if rng.random() < 0.8 else (230, 220, 160), -1)
        x += w + int(rng.integers(4, 18))


def kamar(path, dekat=False, jenis="kamar"):
    W, H = 1080 * SS, 1920 * SS
    bg = np.zeros((H, W, 3), np.uint8)
    B = []
    dinding, sisi, lantai = {"kamar": ((46, 62, 104), (40, 54, 92), (140, 100, 70)), "kedai": ((44, 96, 92), (38, 84, 80), (168, 124, 84)),
                             "kantor": ((70, 84, 112), (62, 74, 100), (92, 98, 112))}[jenis]
    B += [Box((-30, -6, 14), (60, 50, 1), dinding)]
    for j in range(-12, 4):
        for k in range(-2, 10):
            B += [Box((-22, k * 5, j * 4), (1, 5, 4), sisi, grid=0), Box((21, k * 5, j * 4), (1, 5, 4), sisi, grid=0)]
    for i in range(-8, 8):
        for j in range(-12, 4):
            c = lantai if (i + j) % 2 else tuple(int(v * 0.93) for v in lantai)
            B.append(Box((i * 4, -1, j * 4), (4, 1, 4), c, grid=2.0))
    # jendela (bingkai), kaca diisi kota setelah render
    B += [Box((-9, 12, 13.6), (18, 1, 0.6), (92, 66, 44)), Box((-9, 29, 13.6), (18, 1, 0.6), (92, 66, 44)),
          Box((-9, 12, 13.6), (1, 18, 0.6), (92, 66, 44)), Box((8, 12, 13.6), (1, 18, 0.6), (92, 66, 44)), Box((-0.5, 12, 13.5), (1, 18, 0.6), (92, 66, 44))]
    # meja + laptop + lampu + mug
    B += [Box((2, 7, 6), (14, 1, 7), (120, 78, 46)), Box((3, -1, 7), (1, 8, 1), (90, 58, 34)), Box((14, -1, 7), (1, 8, 1), (90, 58, 34)),
          Box((3, -1, 11), (1, 8, 1), (90, 58, 34)), Box((14, -1, 11), (1, 8, 1), (90, 58, 34))]
    B += [Box((5, 8, 7.5), (6, 0.4, 4), (60, 66, 80)), Box((5, 8.4, 11.2), (6, 4, 0.4), (60, 66, 80)), Box((5.4, 8.8, 11.1), (5.2, 3.2, 0.1), (230, 190, 120), emit=0.5)]
    B += [Box((12.5, 8, 8), (1.4, 1.6, 1.4), (230, 230, 225))]
    B += [Box((14, 8, 10), (0.6, 5, 0.6), (40, 40, 44)), Box((12.8, 12.6, 9.4), (2.8, 1.6, 2.2), (255, 200, 110), emit=0.9)]
    if jenis == "kamar":  # kasur
        B += [Box((-21, -1, -2), (11, 4, 15), (90, 64, 44)), Box((-21, 3, -2), (11, 1.2, 15), (40, 150, 140)), Box((-20, 4.2, 9), (9, 1.6, 3.5), (225, 225, 230))]
    elif jenis == "kedai":  # meja bar, mesin kopi, papan menu, kursi tinggi
        B += [Box((-21, -1, 2), (12, 8, 5), (120, 78, 46)), Box((-21.5, 7, 1.5), (13, 0.8, 6), (225, 210, 180)),
              Box((-19, 7.8, 4), (3, 3.5, 2.5), (70, 74, 82)), Box((-15, 7.8, 4.5), (1.4, 1.8, 1.4), (240, 240, 235)),
              Box((-20, 16, 13.4), (9, 6, 0.4), (30, 34, 40)), Box((-19.4, 16.6, 13.3), (8, 0.5, 0.1), (240, 200, 120), emit=0.4),
              Box((-19.4, 18.2, 13.3), (6, 0.5, 0.1), (240, 200, 120), emit=0.4), Box((-19.4, 19.8, 13.3), (7, 0.5, 0.1), (240, 200, 120), emit=0.4)]
        for i in range(2):
            B += [Box((-19 + i * 5, -1, -2.5), (0.6, 6, 0.6), (60, 60, 66)), Box((-20 + i * 5, 5, -3.5), (2.6, 0.6, 2.6), (200, 80, 50))]
    else:  # kantor: meja kedua + monitor + kursi
        B += [Box((-20, 7, 4), (11, 1, 7), (200, 200, 205)), Box((-19, -1, 5), (1, 8, 1), (120, 120, 130)), Box((-10.5, -1, 5), (1, 8, 1), (120, 120, 130)),
              Box((-17, 8, 8), (6, 4, 0.5), (30, 34, 40)), Box((-16.6, 8.4, 7.9), (5.2, 3.2, 0.1), (120, 200, 230), emit=0.5),
              Box((-16, -1, 0), (3.2, 4.4, 3.2), (40, 44, 54)), Box((-16, 3.4, 2.6), (3.2, 5, 0.6), (40, 44, 54))]
    # rak + tanaman
    B += [Box((-20.5, 14, 6), (8, 0.6, 7), (92, 66, 44)), Box((-20.5, 18, 6), (8, 0.6, 7), (92, 66, 44))]
    for i, c in enumerate([(200, 70, 60), (60, 120, 200), (230, 180, 60), (70, 160, 110), (150, 90, 180)]):
        B += [Box((-20 + i * 1.4, 14.6, 8), (1.1, 2.4 + (i % 2) * 0.6, 3), c)]
    B += [Box((16, -1, 2), (2.4, 2.4, 2.4), (150, 90, 60)), Box((15.6, 1.4, 1.6), (3.2, 3.6, 3.2), (60, 150, 80))]
    # lampu gantung kecil
    for i in range(10 if jenis != "kantor" else 0):
        B += [Box((-18 + i * 4, 33 - abs(i - 4.5) * 0.4, 13), (0.8, 0.8, 0.5), (255, 210, 120), emit=1.0, grid=0)]
    if dekat:
        cam = Cam((9, 11.5, -4), (9, 9.5, 12), 1500 * SS, W, H)
    else:
        cam = Cam((0, 15, -14), (0, 13.5, 12), 820 * SS, W, H)
    img = render(B, cam, bg)
    # kaca jendela: kota malam di dalam bingkai (tutup bagian kaca)
    q = [cam.proj(v) for v in [(-8, 13, 13.55), (8, 13, 13.55), (8, 29, 13.55), (-8, 29, 13.55)]]
    xs = [int(p[0]) for p in q]; ys = [int(p[1]) for p in q]
    x0, x1, y0, y1 = max(0, min(xs)), min(W, max(xs)), max(0, min(ys)), min(H, max(ys))
    kaca = img.copy(); kota(kaca, x0, y0, x1, y1)
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array([[p[0], p[1]] for p in q], np.int32)], 255)
    # sisakan tiang tengah jendela
    tq = [cam.proj(v) for v in [(-0.5, 12, 13.5), (0.5, 12, 13.5), (0.5, 30, 13.5), (-0.5, 30, 13.5)]]
    cv2.fillPoly(m, [np.array([[p[0], p[1]] for p in tq], np.int32)], 0)
    img = np.where(m[:, :, None] > 0, kaca, img)
    # cahaya hangat lampu meja + bayangan sudut
    lp = cam.proj((14.2, 13.4, 10.5))
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - lp[0]) ** 2 + (yy - lp[1]) ** 2) / (W * 0.55)
    glow = np.clip(1 - d, 0, 1) ** 2
    img = np.clip(img + glow[:, :, None] * np.array([40, 95, 150]), 0, 255).astype(np.uint8)
    if dekat:
        img = cv2.GaussianBlur(img, (0, 0), 1.2)
    img = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, img)




PERSONA = [  # sama dengan topik.TOKOH
    {"nama": "Raka", "baju": "#1F8A70", "kulit": 0, "rambut": 0}, {"nama": "Dinda", "baju": "#C2410C", "kulit": 1, "jilbab": "#3F6E8C"},
    {"nama": "Bima", "baju": "#2563EB", "kulit": 2, "rambut": 1, "kacamata": True}, {"nama": "Sari", "baju": "#7C3AED", "kulit": 1, "jilbab": "#475569"},
    {"nama": "Andi", "baju": "#0F766E", "kulit": 3, "rambut": 2}, {"nama": "Nadia", "baju": "#BE185D", "kulit": 0, "jilbab": "#1F2937"},
    {"nama": "Fajar", "baju": "#4D7C0F", "kulit": 2, "rambut": 0}, {"nama": "Putri", "baju": "#0369A1", "kulit": 1, "jilbab": "#7C2D3E"},
]
POSE_KOIN = ["pede", "tunjuk", "dadah", "kaget", "senang"]


def pustaka(out, nama=None):
    """Buat semua aset (atau hanya persona `nama`). Lewati file yang sudah ada."""
    os.makedirs(out, exist_ok=True)
    def buat(f, fn):
        p = os.path.join(out, f)
        if not os.path.exists(p):
            fn(p)
    for j in ("kamar", "kedai", "kantor"):
        buat(f"bg_{j}.png", lambda p, j=j: kamar(p, jenis=j))
    buat("bg_meja.png", lambda p: kamar(p, dekat=True))
    for pr in PERSONA:
        if nama and pr["nama"] != nama:
            continue
        for pose in POSE:
            buat(f"{pr['nama'].lower()}_{pose}.png", lambda p, pose=pose, pr=pr: sprite(manusia(pose, pr), 1100, p))
    for pose in POSE_KOIN:
        buat(f"koin_{pose}.png", lambda p, pose=pose: sprite(koin(pose), 700, p, sudut=-12))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pustaka(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
