"""Rencana adegan voxel (spec.voxel) dari adegan reel. Standar animasi sejak 10 Des 2026 malam (keputusan pemilik),
kecuali konten harga wajar emiten (tanpa tokoh, gaya grafik profesional).

Aturan tata letak:
- cerita: tokoh besar di kiri, pose mengikuti ekspresi per kalimat; Koin di kanan (muncul di kalimat ke-2 pada cerita pertama).
- adegan data (hook/angka/banding/daftar/mitos/...): panel angka di atas; Koin menjelaskan (tunjuk/pede bergantian).
  Adegan data pertama memakai latar meja dekat; berikutnya latar lebar dengan tokoh bereaksi kecil di kiri.
- cta: tokoh dan Koin melambai.
"""
EKS = {"datar": "netral", "bingung": "bingung", "kaget": "kaget", "senang": "senang", "sedih": "sedih", "mikir": "mikir"}
KAMERA = ["maju", "kanan", "kiri"]


def bangun(scenes, latar=None, dir_aset="voxel/pustaka"):
    nama = next((sc["data"]["tokoh"]["nama"].lower() for sc in scenes if sc["tpl"] == "cerita" and sc["data"].get("tokoh")), None)
    lebar = f"bg_{latar}" if latar in ("kamar", "kedai", "kantor") else "bg_kamar"
    adegan = []; n_data = 0; n_cerita = 0
    for i, sc in enumerate(scenes):
        n = max(1, len(sc.get("caps") or []))
        cam = KAMERA[i % 3]
        if sc["tpl"] == "cerita" and nama:
            eks = [EKS.get(e, "netral") for e in (sc["data"].get("eks") or ["netral"])]
            pose = (eks + [eks[-1]] * n)[:n]
            masuk_koin = (sc["caps"][1]["at"] if n_cerita == 0 and n > 1 else 0.3)
            koin_pose = ["pede"] * n if n_cerita == 0 else (["kaget"] + ["pede"] * n)[:n] if "kaget" in pose else (["senang", "pede"] * n)[:n]
            adegan.append({"bg": lebar, "kamera": cam, "tokoh": [
                {"id": nama, "pose": [f"{nama}_{p}" for p in pose], "x": 330, "kaki": 1840, "h": 1020},
                {"id": "koin", "pose": [f"koin_{p}" for p in koin_pose], "x": 800, "kaki": 1720, "h": 400, "masuk": masuk_koin, "bicara": True, "kilau": True}]})
            n_cerita += 1
        elif sc["tpl"] == "cta":
            tk = [{"id": "koin", "pose": ["koin_dadah"], "x": 800 if nama else 560, "kaki": 1820, "h": 420 if nama else 600, "masuk": 0.15, "bicara": True, "kilau": True}]
            if nama:
                tk.insert(0, {"id": nama, "pose": [f"{nama}_dadah"], "x": 320, "kaki": 1940, "h": 900})
            adegan.append({"bg": lebar, "kamera": "maju", "panel": True, "tokoh": tk})
        else:
            koin_pose = [f"koin_{'tunjuk' if k % 2 == 0 else 'pede'}" for k in range(n)]
            if n_data % 2 == 0 or not nama:
                adegan.append({"bg": "bg_meja", "kamera": cam, "panel": True, "tokoh": [
                    {"id": "koin", "pose": koin_pose, "x": 560, "kaki": 1820, "h": 640, "masuk": 0.05, "bicara": True, "kilau": True}]})
            else:
                reaksi = [f"{nama}_{'mikir' if k % 2 == 0 else 'senang'}" for k in range(n)]
                adegan.append({"bg": lebar, "kamera": cam, "panel": True, "tokoh": [
                    {"id": nama, "pose": reaksi, "x": 320, "kaki": 1940, "h": 900},
                    {"id": "koin", "pose": koin_pose, "x": 810, "kaki": 1820, "h": 420, "masuk": 0.3, "bicara": True, "kilau": True}]})
            n_data += 1
    return {"dir": dir_aset, "adegan": adegan}, (nama.capitalize() if nama else None)
