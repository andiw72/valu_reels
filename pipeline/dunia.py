"""Dunia gerak per topik (20 Des 2026, pemilik: "jangan jadi template; inovasi terus tanpa henti").

Satu topik bisa punya beberapa dunia (remotion/src/dunia.tsx + tangga.tsx). Dunia hanya salah satu pilihan visual di
aturan.PEMBAWAAN ("dunia"), jadi variasi.visual tetap bergilir dan aturan.belajar mengunci yang lebih ramai. Tiap pembuat menerima
bundel topik yang sudah dihitung (FAKTA dan angka dari rumus) lalu mengembalikan (spec dunia, adegan). Angka di spec hanya dari bundel.
Menambah dunia baru: tulis komponen di dunia.tsx, daftarkan pembuatnya di PEMBUAT di sini, catat di docs/log.md.
"""
from angka import pct, rp_label, rp_singkat


def _t(arah, n=2, warna="emas"):
    return {"tpl": "dunia", "data": {}, "n": n, "warna": warna, "arah": arah}


def _cta_dari(b):
    c = b["adegan"][-1]
    return _t(("Penutup menjawab hook dengan implikasi, bukan nasihat. " + c.get("arah", "")).strip(), n=2, warna="hijau")


def volatility_drag(b):
    f = b["fakta"]; F = b["_angka"]
    m, turun, akhir, t, n, perlu = F["m"], F["turun"], F["akhir"], F["t"], F["n"], F["perlu"]
    spec = {"jenis": "tangga", "judul": "Turun lalu naik, persen sama", "fmt": "jt", "dari": m, "babak": [
        {"lihat": [m * 0.3, m * 1.15], "lantai": [{"nilai": m, "label": "MODAL AWAL"}], "kata": f"-{pct(t * 100)} LALU +{pct(n * 100)}"},
        {"lihat": [m * 0.3, m * 1.15], "ke": turun, "gerak": "jatuh", "mulai": 0.5, "lama": 1.5, "lantai": [{"nilai": m, "label": "MODAL AWAL"}],
         "kata": "JATUH DULU", "lencana": {"teks": f"-{pct(t * 100)}"}},
        {"lihat": [m * 0.3, m * 1.15], "ke": akhir, "gerak": "halus", "mulai": 0.4, "lama": 1.4, "lantai": [{"nilai": m, "label": "MODAL AWAL"}],
         "zona": [{"dari": akhir, "ke": m, "label": "BOLONG", "warna": "#FF4D5E"}], "kata": "NAIK LAGI, KOK KURANG?",
         "lencana": {"teks": f"+{pct(n * 100)}", "warna": "#21D19F"}},
        {"lihat": [m * 0.3, m * 1.15], "ke": m, "gerak": "halus", "mulai": 0.6, "lama": 1.8, "lantai": [{"nilai": m, "label": "MODAL AWAL"}],
         "kata": "BUTUH NAIK SEGINI", "lencana": {"teks": f"+{pct(perlu * 100)}", "warna": "#F7B538"}},
        {"lihat": [m * 0.3, m * 1.15], "lantai": [{"nilai": m, "label": "MODAL AWAL"}], "kata": "PERSEN ITU MENIPU"},
    ]}
    ad = [
        _t(f"Hook POV, taruhan di kalimat 1 (maks 7 kata): modal {f['modal_contoh']} turun {f['turun']}, lalu naik {f['naik']}. Kalimat 2: uangmu balik? Tidak."),
        _t(f"Layar: bola jatuh. Turun {f['turun']} membuat modal tinggal {f['setelah_turun']}.", warna="merah"),
        _t(f"Belokan: naik {f['naik']} dihitung dari angka yang sudah kecil, jadi cuma sampai {f['akhir']}. Rugi {f['rugi']} padahal persennya sama. Layar: celah merah 'bolong'.", warna="merah"),
        _t(f"Titik tekan: untuk balik modal butuh naik {f['naik_yang_dibutuhkan_untuk_balik_modal']}. Ini yang disebut volatility drag."),
        _cta_dari(b),
    ]
    return spec, ad


def deposito_riil(b):
    f = b["fakta"]; F = b["_angka"]; r, bersih, riil = F["r"], F["bersih"], F["riil"]
    spec = {"jenis": "wadah", "judul": "Bunga deposito setahun", "warnaCair": "#21D19F", "babak": [
        {"isi": 1, "tuang": True, "mulai": 0.3, "lama": 1.4, "nilai": f["bunga_contoh"], "kata": f"BUNGA {f['bunga_contoh']}"},
        {"isi": 0.8, "bocor": "PAJAK 20%", "nilai": f["bunga_setelah_pajak"], "kata": "DIPOTONG PAJAK"},
        {"isi": max(0.04, riil / (r * 100)), "uap": "INFLASI", "nilai": f["bunga_riil"], "kata": "DIGEROGOTI INFLASI",
         "lencana": {"teks": f["bunga_riil"], "warna": "#F7B538", "mulai": 2.0}},
        {"isi": max(0.04, riil / (r * 100)), "garis": [{"isi": 1, "label": f"tertulis {f['bunga_contoh']}"}], "nilai": f["bunga_riil"], "kata": "YANG BENAR-BENAR KAMU DAPAT"},
        {"isi": max(0.04, riil / (r * 100)), "garis": [{"isi": 1, "label": f"tertulis {f['bunga_contoh']}"}], "nilai": f["bunga_riil"], "kata": "KECUALI SALDO KECIL"},
    ]}
    ad = [
        _t(f"Hook, taruhan di kalimat 1 (maks 7 kata): bunga deposito {f['bunga_contoh']} itu bukan yang kamu dapat. Kalimat 2: lihat gelasnya."),
        _t(f"Layar: gelas bocor. Bunga deposito dipotong pajak 20%, tinggal {f['bunga_setelah_pajak']}.", warna="merah"),
        _t(f"Belokan: inflasi {f['inflasi_contoh']} ikut menguapkan nilainya. Hasil nyata tinggal {f['bunga_riil']}. Layar: cairan menguap.", warna="merah"),
        _t(f"Titik tekan: dari {f['bunga_contoh']} yang tertulis, yang benar-benar menambah daya belimu cuma {f['bunga_riil']}."),
        _t(f"Fakta jarang diketahui: pajak bunga tidak dipotong kalau saldo deposito dan tabungan tidak melebihi Rp7.500.000. "
           "Lalu tanya penonton satu kata: kamu tahu ini sebelumnya? Tulis di komen.", warna="hijau"),
    ]
    return spec, ad


def pinjol_setahun(b):
    f = b["fakta"]; F = b["_angka"]; h = F["h"]
    b["fakta"]["hari_setahun"] = "365 hari"; b["fakta"]["batas_tercapai"] = "hari ke-334"
    spec = {"jenis": "tumpuk", "judul": "Satu balok = satu hari", "kolom": 20, "satuan": "hari", "babak": [
        {"n": h, "mulai": 0.4, "lama": 1.6, "label": f["biaya_maksimal"], "kata": "0,3% SEHARI"},
        {"n": 365, "mulai": 0.3, "lama": 2.2, "kata": "KALAU SETAHUN", "lencana": {"teks": f["setara_per_tahun"], "mulai": 2.4}},
        {"n": 334, "mulai": 0.4, "lama": 0.9, "plafon": {"n": 334, "label": "BATAS 100%"}, "kata": "ADA PLAFON"},
        {"n": 334, "plafon": {"n": 334, "label": "BATAS 100%"}, "kata": "0,1% ITU ATURAN LAMA", "lencana": {"teks": "0,2%", "warna": "#F7B538", "mulai": 1.6}},
        {"n": 334, "plafon": {"n": 334, "label": "BATAS 100%"}, "kata": "TERMASUK BIAYA ADMIN"},
    ]}
    ad = [
        _t(f"Hook, taruhan di kalimat 1 (maks 7 kata): bunga 0,3% sehari kedengarannya receh. Kalimat 2: pinjam {f['pinjaman_contoh']} "
           f"selama {f['hari']}, biayanya bisa {f['biaya_maksimal']}. Layar: balok harian bertumpuk."),
        _t(f"Belokan: kalau disetahunkan, 0,3% sehari setara {f['setara_per_tahun']}. Layar: balok menumpuk sampai 365 hari.", warna="merah"),
        _t("Titik tekan: tapi ada plafon, total biaya plus denda maksimal 100% dari pinjaman. Batas itu tercapai di hari ke-334.", warna="merah"),
        _t("Koreksi info beredar: angka 0,1% itu aturan 2023 yang sudah dicabut; tenor di atas 6 bulan batasnya 0,2% per hari."),
        _t("Penutup implikasi: batas itu sudah termasuk biaya admin. Lalu tanya penonton satu kata: kamu kira berapa? Tulis di komen.", warna="hijau"),
    ]
    return spec, ad


def _jalur(label, warna, nilai):
    return {"label": label, "warna": warna, "nilai": [round(x) for x in nilai], "teks": [rp_label(x) for x in nilai]}


def urutan_return(b):
    """Dunia lomba (21 Des 2026): dua orang, return lima tahun sama persis, urutannya dibalik, sama-sama menarik uang tiap tahun."""
    f = b["fakta"]; F = b["_angka"]; m, tarik, r = F["m"], F["tarik"], F["r"]

    def jalan(seq):
        s, out = m, [m]
        for x in seq:
            s = s * (1 + x) - tarik
            out.append(s)
        return out
    a, z = jalan(r), jalan(list(reversed(r)))
    sumbu = ["Awal"] + [f"Th {k}" for k in range(1, len(r) + 1)]
    selisih = rp_label(z[-1] - a[-1])
    spec = {"jenis": "lomba", "judul": f"Tarik {rp_singkat(tarik)} tiap tahun", "sumbu": sumbu, "acuan": {"nilai": m, "label": "MODAL AWAL"},
            "jalur": [_jalur("Turun di awal", "#FF4D5E", a), _jalur("Turun di akhir", "#21D19F", z)],
            "babak": [
                {"sampai": 0, "kata": "RETURN SAMA PERSIS"},
                {"sampai": 1, "mulai": 0.5, "lama": 1.2, "hentak": True, "kata": "TAHUN 1 BEDA NASIB",
                 "lencana": {"teks": "-20% vs +20%", "warna": "#F7B538", "mulai": 2.0}},
                {"sampai": len(r), "mulai": 0.3, "lama": 2.6, "kata": "LALU SAMA-SAMA PULIH?"},
                {"sampai": len(r), "celah": selisih, "kata": "SELISIH DI GARIS FINIS"},
                {"sampai": len(r), "celah": selisih, "kata": "URUTAN MENGALAHKAN RATA-RATA"},
            ]}
    ad = [
        _t(f"Hook POV, taruhan di kalimat 1 (maks 7 kata): dua orang, modal {f['modal_contoh']}, return lima tahun sama persis: "
           f"{f['return_5_tahun']}. Kalimat 2: siapa yang finis lebih kaya? Layar: dua pelari di garis start."),
        _t(f"Layar: tahun pertama, satu jalur jatuh, satu naik. Dua-duanya menarik {f['tarik_per_tahun']} tiap tahun. Penarikan saat saldo jatuh "
           "memaksa menjual di harga rendah.", warna="merah"),
        _t("Belokan: pasar pulih untuk keduanya, tapi uang yang sudah ditarik saat jatuh tidak ikut pulih. Layar: jalur merah tertinggal.", warna="merah"),
        _t(f"Titik tekan: di garis finis, {f['akhir_turun_di_awal']} lawan {f['akhir_turun_di_akhir']}. Selisih {f['selisih']} hanya karena urutan."),
        _cta_dari(b),
    ]
    return spec, ad


def biaya_kecil(b):
    """Dunia lomba (21 Des 2026): dua produk hasil kotor sama, beda biaya tahunan; celah melebar seiring tahun (biaya ikut majemuk)."""
    f = b["fakta"]; F = b["_angka"]; m, r, th, f1, f2 = F["m"], F["r"], F["th"], F["f1"], F["f2"]
    ys = list(range(0, th + 1, 5))
    a = [m * (1 + r - f1) ** y for y in ys]; z = [m * (1 + r - f2) ** y for y in ys]
    sumbu = ["Awal"] + [f"Th {y}" for y in ys[1:]]
    selisih = rp_label(a[-1] - z[-1]); k1 = max(1, len(ys) // 3)
    spec = {"jenis": "lomba", "judul": f"{rp_singkat(m)}, hasil kotor sama", "sumbu": sumbu,
            "jalur": [_jalur(f"Biaya {f['biaya_rendah']}", "#21D19F", a), _jalur(f"Biaya {f['biaya_tinggi']}", "#FF4D5E", z)],
            "babak": [
                {"sampai": 0, "kata": f"SELISIH {pct((f2 - f1) * 100)}"},
                {"sampai": k1, "mulai": 0.4, "lama": 1.6, "kata": "AWALNYA NYARIS SAMA"},
                {"sampai": len(ys) - 1, "mulai": 0.3, "lama": 2.6, "kata": "MAKIN LAMA MAKIN JAUH"},
                {"sampai": len(ys) - 1, "celah": selisih, "kata": "HILANG KARENA BIAYA", "lencana": {"teks": f["porsi_hilang"], "warna": "#FF4D5E", "mulai": 1.6}},
                {"sampai": len(ys) - 1, "celah": selisih, "kata": "BIAYA IKUT BERBUNGA"},
            ]}
    ad = [
        _t(f"Hook, taruhan di kalimat 1 (maks 7 kata): beda biaya tahunan {f['biaya_rendah']} dan {f['biaya_tinggi']} terdengar sepele. "
           f"Kalimat 2: dalam {f['tahun']} jadi {f['selisih']}. Layar: dua pelari di garis start."),
        _t(f"Layar: tahun-tahun awal kedua jalur nyaris berimpit. Hasil kotor sama-sama {f['hasil_contoh_per_tahun']} per tahun."),
        _t("Belokan: biaya dipotong dari saldo tiap tahun, jadi biaya ikut berbunga majemuk melawanmu. Layar: celah melebar.", warna="merah"),
        _t(f"Titik tekan: di garis finis, {f['akhir_biaya_rendah']} lawan {f['akhir_biaya_tinggi']}. Selisih {f['selisih']}, "
           f"{f['porsi_hilang']} dari hasil hilang.", warna="merah"),
        _cta_dari(b),
    ]
    return spec, ad


PEMBUAT = {"volatility_drag": volatility_drag, "deposito_riil": deposito_riil, "pinjol_setahun": pinjol_setahun,
           "urutan_return": urutan_return, "biaya_kecil": biaya_kecil}


def terapkan(nama, b):
    """Ganti adegan topik dengan dunia gerak. Mengembalikan bundel (tanpa perubahan bila topik belum punya dunia)."""
    if nama not in PEMBUAT or "_angka" not in b:
        return b
    spec, ad = PEMBUAT[nama](b)
    b = dict(b, adegan=ad, dunia=spec)
    return b
