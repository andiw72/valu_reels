"""Mode visual voxel 2.5D (standar sejak 10 Des 2026, arahan pemilik): siapkan aset dan rencana adegan untuk spec reel.

Aset diambil dari pustaka Gemini (remotion/public/voxel/pustaka/<nama>.png, lihat docs/voxel-pustaka.md) bila ada;
selain itu dibuat oleh renderer voxel sendiri (pipeline/vox_sementara.py) dari data tokoh di pipeline/topik.py.

Pemetaan adegan:
- cerita : latar kamar, tokoh dengan pose = ekspresi per kalimat (eks), Koin ikut dari adegan kedua.
- data (angka, banding, daftar, mitos, hook): latar meja dekat + panel angka, Koin menjelaskan.
- cta    : latar kamar + panel, tokoh melambai, Koin.
"""
import os
import shutil

import vox_sementara as vs

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PUB = os.path.join(ROOT, "remotion", "public")
POSE_EKS = {"datar": "netral", "netral": "netral", "bingung": "bingung", "kaget": "kaget", "senang": "senang", "sedih": "sedih", "mikir": "mikir"}
KAMERA = ["maju", "kiri", "kanan"]


def _slug(s):
    return "".join(c for c in s.lower() if c.isalnum())


def _aset(dirv, nama, buat):
    """Pakai gambar pustaka bila ada, selain itu buat dengan renderer sendiri."""
    out = os.path.join(PUB, dirv, nama + ".png")
    pus = os.path.join(PUB, "voxel", "pustaka", nama + ".png")
    if os.path.exists(out):
        return
    if os.path.exists(pus):
        shutil.copy(pus, out)
    else:
        buat(out)


def siapkan(spec):
    """Tambah spec['voxel'] dan buat aset di remotion/public/voxel/<id>/. Kembalikan spec."""
    dirv = f"voxel/{spec['id']}"; os.makedirs(os.path.join(PUB, dirv), exist_ok=True)
    S = spec["scenes"]
    tk = next((sc["data"].get("tokoh") for sc in S if sc["tpl"] == "cerita" and sc["data"].get("tokoh")), None)
    nama = _slug(tk["nama"]) if tk else None
    _aset(dirv, "bg_kamar", lambda p: vs.kamar(p))
    _aset(dirv, "bg_meja", lambda p: vs.kamar(p, dekat=True))
    perlu = set(); koin = set(); adegan = []
    pertama_cerita = True
    for i, sc in enumerate(S):
        n = max(1, len(sc.get("caps", [])))
        kam = KAMERA[i % len(KAMERA)]
        if sc["tpl"] == "cerita" and tk:
            eks = sc["data"].get("eks") or ["netral"]
            poses = [f"{nama}_{POSE_EKS.get(e, 'netral')}" for e in eks][:n] or [f"{nama}_netral"]
            perlu.update(poses)
            tok = [{"id": "orang", "pose": poses, "x": 330, "kaki": 1840, "h": 1020}]
            if pertama_cerita:
                at = sc["caps"][1]["at"] if len(sc.get("caps", [])) > 1 else None
                if at is not None:
                    tok.append({"id": "koin", "pose": ["koin_pede"], "x": 800, "kaki": 1720, "h": 400, "masuk": at, "bicara": True, "kilau": True})
            else:
                tok.append({"id": "koin", "pose": ["koin_pede"], "x": 810, "kaki": 1730, "h": 380, "masuk": 0.2, "bicara": True, "kilau": True})
            pertama_cerita = False
            adegan.append({"bg": "bg_kamar", "kamera": kam, "tokoh": tok})
        elif sc["tpl"] == "cta":
            tok = [{"id": "koin", "pose": ["koin_senang", "koin_tunjuk"][:n], "x": 800, "kaki": 1820, "h": 420, "masuk": 0.15, "bicara": True, "kilau": True}]
            if tk:
                perlu.add(f"{nama}_dadah"); tok.insert(0, {"id": "orang", "pose": [f"{nama}_dadah"], "x": 320, "kaki": 1940, "h": 900})
            adegan.append({"bg": "bg_kamar", "kamera": "maju", "panel": True, "tokoh": tok})
        else:
            pose = ["koin_tunjuk", "koin_pede"] * n
            adegan.append({"bg": "bg_meja", "kamera": kam, "panel": True,
                           "tokoh": [{"id": "koin", "pose": pose[:n], "x": 560, "kaki": 1820, "h": 640, "masuk": 0.05, "bicara": True, "kilau": True}]})
        for a in adegan[-1]["tokoh"]:
            if a["id"] == "koin":
                koin.update(a["pose"])
    for p in sorted(perlu):
        pose = p.split("_", 1)[1]
        _aset(dirv, p, lambda out, pose=pose: vs.sprite(vs.manusia(pose, tk), 1100, out))
    for p in sorted(koin):
        pose = p.split("_", 1)[1]
        _aset(dirv, p, lambda out, pose=pose: vs.sprite(vs.koin(pose), 700, out, sudut=-12))
    spec["voxel"] = {"dir": dirv, "adegan": adegan}
    spec.pop("latar", None)
    return spec
