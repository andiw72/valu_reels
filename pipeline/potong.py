"""Siapkan aset voxel untuk Remotion: latar (bg_*) diubah ke 1080x1920, tokoh (selain bg_*) dipotong dari latar hijau
(chroma key + buang tumpahan hijau di tepi + tepi halus), dipangkas rapat, disimpan sebagai PNG alfa.

python3 pipeline/potong.py <folder_aset> <folder_public_remotion>
"""
import os
import sys

import cv2
import numpy as np


def latar(src, dst):
    im = cv2.imread(src)
    h, w = im.shape[:2]; s = max(1080 / w, 1920 / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y = (im.shape[0] - 1920) // 2; x = (im.shape[1] - 1080) // 2
    cv2.imwrite(dst, im[y:y + 1920, x:x + 1080])


def tokoh(src, dst):
    im = cv2.imread(src)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    # hijau latar: hue 35-90, saturasi dan nilai cukup tinggi; ambil warna sudut sebagai acuan tambahan
    hijau = cv2.inRange(hsv, (35, 90, 70), (90, 255, 255))
    b, g, r = [im[:, :, i].astype(np.int16) for i in range(3)]
    dom = ((g - np.maximum(r, b)) > 40).astype(np.uint8) * 255
    bg = cv2.bitwise_or(hijau, dom)
    # hanya hijau yang terhubung ke tepi gambar dianggap latar (hijau di dalam tokoh tetap)
    n, lab = cv2.connectedComponents(bg)
    tepi = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    latar_m = np.isin(lab, list(tepi)).astype(np.uint8) * 255
    a = 255 - latar_m
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # buang pulau kecil
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    if n > 1:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); keep = np.zeros_like(a)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= 0.02 * st[big, cv2.CC_STAT_AREA]:
                keep[lab == i] = 255
        a = keep
    a = cv2.erode(a, np.ones((3, 3), np.uint8), 1)
    a = cv2.GaussianBlur(a, (5, 5), 0)
    # buang tumpahan hijau: batasi G ke max(R,B) di piksel tepi
    out = im.copy(); edge = (a > 0) & (a < 250) | ((g - np.maximum(r, b)) > 15) & (a > 0)
    mx = np.maximum(out[:, :, 0], out[:, :, 2])
    out[:, :, 1] = np.where(edge, np.minimum(out[:, :, 1], mx), out[:, :, 1])
    rgba = np.dstack([out, a])
    ys, xs = np.where(a > 10)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    cv2.imwrite(dst, rgba[y0:y1, x0:x1])
    return (x1 - x0, y1 - y0)


def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        if not f.endswith(".png"):
            continue
        p = os.path.join(src, f)
        if f.startswith("bg_"):
            latar(p, os.path.join(dst, f)); print(f, "latar")
        else:
            print(f, "tokoh", tokoh(p, os.path.join(dst, f)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
