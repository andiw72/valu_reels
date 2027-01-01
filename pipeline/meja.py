"""Ruang naskah (pemilik 27 Des 2026 19:09): naskah harus sudah kuat SEBELUM suara dan render, bukan diperbaiki setelah tayang.

1. calon     naskah tulisan tangan, atau tiga naskah dengan sudut pembuka berbeda; semuanya sudah lolos naskah.periksa dan penonton uji (paham.uji).
2. juri      dua pembaca terpisah menjawab delapan pertanyaan ya/tidak dan wajib mengutip buktinya. Kalimat yang bisa dibuang disebut satu per satu.
3. arena     gagasan naskah diadu buta dengan gagasan reel akun lain yang meledak dan yang biasa (patokan.py). Hanya jadi syarat bila jurinya terbukti
             bisa membedakan keduanya (AUC >= AUC_MIN); kalau tidak, hanya dicatat.
4. revisi    yang belum lulus ditulis ulang dengan catatan juri, paling banyak REVISI putaran. Tetap gagal = TIDAK diproduksi.

Nilai tidak memakai performa reel valu.id. Tampilan dan suara tidak dinilai di sini (pemilik: sudah puas)."""
import json
import os
import random
import time

import gemini

BATAS_DTK = 1500   # paling lama 25 menit per naskah: model gratis sering sibuk, sisanya dilanjutkan run berikutnya
LULUS, WAJIB, MAKS_BUANG, REVISI = 7, ("pembuka", "dibalik", "sebab"), 1, 3   # "dibalik" wajib sejak 27 Des 2026: ciri paling membedakan di patokan luar (85% lawan 44%, z +2,3)
AUC_MIN, ARENA_MIN = 0.65, 0.6
# "temuan" tidak lagi wajib mayoritas (27 Des 2026): naskah dengan angka sama dinilai ya lalu tidak, dan di patokan luar ciri ini tidak membedakan reel
# meledak (15% lawan 25%, z -0,6). Tetap dihitung di skor, dan minimal satu juri harus mengakuinya: naskah tanpa temuan sama sekali tetap ditolak.
TANYA = {
    "pembuka": "kalimat pertama saja sudah membuat orang yang tidak kenal akun ini ingin tahu kelanjutannya, dan langsung bisa dimengerti",
    "dikenali": "di dua kalimat pertama ada situasi, benda, atau berita yang pernah dialami atau dilihat penonton sendiri",
    "dibalik": "ada dugaan umum yang ternyata salah atau tidak lengkap",
    "temuan": "ada SATU temuan jelas yang belum diketahui kebanyakan pekerja 23-40 tahun yang sudah punya aplikasi saham",
    "sebab": "dijelaskan kenapa bisa begitu, langkah demi langkah, tanpa lompatan",
    "menahan": "jawaban pembuka tidak langsung habis di awal; sampai menjelang akhir masih ada yang ingin diketahui",
    "dikirim": "ada orang tertentu yang akan dikirimi video ini, dan alasannya masuk akal (sebut siapa)",
    "lisan": "semua kalimat terdengar seperti orang bercerita, bukan artikel, iklan, atau terjemahan",
}
SUDUT = ["Pembuka: situasi yang pasti pernah dialami penonton, lalu satu hal janggal di dalamnya yang tidak pernah ia sadari.",
         "Pembuka: hal yang dikira semua orang benar, langsung dibantah oleh fakta terkuat.",
         "Pembuka: akibat paling mengejutkan disebut dulu tanpa sebabnya; sebabnya baru terungkap menjelang akhir."]
PERAN = ["orang yang sedang menggulir Instagram sambil menunggu kereta: cepat bosan, tidak peduli siapa pembuatnya",
         "penyunting naskah yang dibayar untuk menolak naskah biasa-biasa saja",
         "pekerja kantoran yang punya aplikasi saham, sudah sering menonton konten keuangan, dan malas mendengar hal yang sudah ia tahu"]


class Tolak(RuntimeError):
    pass


def _j(t):
    d = json.loads(t); d = d[0] if isinstance(d, list) else d
    if not isinstance(d, dict):
        raise ValueError("bukan objek")
    return d


def baris(adegan):
    return [k.replace("**", "") for a in adegan for k in a]


def juri(adegan, peran, tanya=None):
    K = baris(adegan); isi = "\n".join(f"{i + 1}. {k}" for i, k in enumerate(K)); polos = " ".join(K).lower()
    p = f"""Kamu {peran}. Di bawah ini narasi lengkap satu video pendek keuangan. Nilai dengan pelit: naskah biasa saja mendapat 3 sampai 5 jawaban ya.
{isi}

Jawab tiap pertanyaan dengan true hanya bila buktinya ada di naskah, dan salin kutipan buktinya (kosong bila false):
{chr(10).join(f'- {k}: {v}' for k, v in TANYA.items())}
Kalimat ajakan komentar di akhir tidak perlu dinilai.
JSON: {{"jawab": {{{", ".join(f'"{k}": {{"ya": true/false, "bukti": "kutipan"}}' for k in TANYA)}}},
"kirim_ke": "siapa dan kenapa", "ceritakan": "satu kalimat yang akan kamu ceritakan ke teman setelah menonton",
"buang": [nomor kalimat yang bisa dihapus tanpa mengurangi apa pun], "perbaikan": ["maksimal 4 perintah konkret, sebut nomor kalimatnya"]}}"""
    for coba in range(3):  # JSON juri sesekali cacat (1 Jan 2027, uji truk_odol gagal karenanya): tanya ulang, jangan jatuhkan seluruh produksi
        try:
            d = _j((tanya or gemini.tanya)(p, as_json=True, temperature=0.2)[1]); break
        except ValueError:
            if coba == 2:
                raise
    ya = {}
    for k in TANYA:
        x = d["jawab"].get(k) or {}; b = str(x.get("bukti") or "").lower().strip(" .?!'\"")
        # bukti yang tidak ada di naskah = jawaban tidak dihitung; "menahan" dan "lisan" menilai keseluruhan, tidak wajib dikutip
        ya[k] = x.get("ya") is True and (k in ("menahan", "lisan") or len(b) > 5 and any(p2 in polos for p2 in (b, b[:40], b[-40:])))
    return {"ya": ya, "nilai": sum(ya.values()), "buang": [int(n) for n in d.get("buang") or [] if str(n).isdigit() and 1 <= int(n) < len(K)],
            "kirim_ke": str(d.get("kirim_ke") or "")[:160], "ceritakan": str(d.get("ceritakan") or "")[:200], "perbaikan": [str(x)[:220] for x in (d.get("perbaikan") or [])[:4]]}


def nilai(adegan, tanya=None, arena=None):
    """{lulus, nilai, catatan, juri, arena, ya}. Tiga juri, tiap pertanyaan diputus suara terbanyak: kalimat pembuka yang sama persis pernah dijawab ya lalu
    tidak pada dua run berturut-turut (27 Des 2026), jadi satu suara tidak boleh menentukan."""
    J = [juri(adegan, p, tanya) for p in PERAN]; cat = []; banyak = len(J) // 2 + 1
    ya = {k: sum(j["ya"][k] for j in J) >= banyak for k in TANYA}; skor = sum(ya.values())
    for k, v in TANYA.items():
        if not ya[k]:
            cat.append(f"belum terpenuhi: {v}")
    maks = max(MAKS_BUANG, round(0.15 * len(baris(adegan))))   # juri hampir selalu menyebut 1-2 kalimat; batasnya mengikuti panjang naskah
    buang = sorted(n for n in {n for j in J for n in j["buang"]} if sum(n in j["buang"] for j in J) >= banyak); K = baris(adegan)
    cat += [f"kalimat {n} tidak menambah apa pun, hapus atau isi dengan hal baru: {K[n - 1]!r}" for n in buang]
    cat += [x for j in J for x in j["perbaikan"][:2]]
    a = arena(adegan) if arena else None
    ok = skor >= LULUS and all(ya[k] for k in WAJIB) and any(j["ya"]["temuan"] for j in J) and len(buang) <= maks
    if a and a.get("syarat") and a["peringkat"] < ARENA_MIN:
        ok = False; cat.insert(0, f"gagasannya kalah menarik dari reel akun lain (mengalahkan {a['peringkat']:.0%}): pertajam temuan dan alasan mengirimnya")
    return {"lulus": ok, "nilai": round(skor + ((a or {}).get("peringkat") or 0) - 0.5 * max(0, len(buang) - maks), 2), "catatan": cat[:10], "juri": J, "arena": a, "ya": ya}


def gagasan(adegan):
    """Naskah kita diringkas dengan format yang sama seperti catatan reel akun lain, supaya yang diadu gagasannya."""
    d = _j(gemini.tanya(f"""Narasi video:\n{chr(10).join(baris(adegan))}\n
JSON: {{"pembuka": "gagasan kalimat pembuka dengan katamu sendiri, maks 14 kata, bukan kutipan", "temuan": "hal baru yang penonton tahu setelah menonton, satu kalimat"}}""", as_json=True, temperature=0.1)[1])
    return {"pembuka": str(d.get("pembuka") or "")[:200], "temuan": str(d.get("temuan") or "")[:200]}


def _arena(seed):
    def f(adegan):
        import patokan
        try:
            r = patokan.arena(gagasan(adegan), random.Random(seed))
        except (RuntimeError, ValueError, KeyError, TypeError) as e:
            print("[meja] arena dilewati:", str(e)[:120], flush=True); return None
        return r and {"peringkat": r[0], "nilai": r[1], "auc": patokan.auc(), "syarat": (patokan.auc() or 0) >= AUC_MIN}
    return f


def pilih(bahan, gaya, playbook, seed, revisi=None, wajib=False):
    """Naskah terbaik yang lulus; Tolak bila tidak ada, kecuali `wajib` (2 reel per hari, pemilik 29 Des 2026): calon dengan nilai tertinggi tetap dipakai. Harga wajar memakai struktur tetap: hanya satu calon, lalu revisi."""
    import adu
    import naskah
    ar = _arena(seed); tangan = bool(bahan.get("naskah_tetap")) and not revisi; tetap = bahan["topik"] in ("harga_wajar", "bedah_kilat"); C = []
    t0 = time.monotonic()
    for i in range(1 if tangan or tetap or revisi else len(SUDUT)):
        if C and time.monotonic() - t0 > BATAS_DTK * 0.6:
            break
        try:
            nk = naskah.tulis(bahan, gaya, playbook + ("" if tangan or tetap else "\n" + SUDUT[(i + seed) % len(SUDUT)]), coba=4, revisi=revisi)
        except RuntimeError as e:
            print(f"[meja] calon {i + 1} gagal:", str(e)[:200], flush=True); continue
        nk = nk if tangan else adu.hook(bahan, nk, seed + i)
        h = nilai(nk["adegan"], arena=ar); C.append((h, nk)); _cetak(f"calon {i + 1}", h, nk)
        if h["lulus"] and tangan:
            break
    putaran = 0
    # naskah tulisan tangan tidak ditulis ulang Gemini: judul, label, dan gambar tiap adegan dibuat untuk kalimat aslinya; penulisnya yang memperbaiki
    while C and not tangan and not os.environ.get("TANPA_REVISI") and not any(h["lulus"] for h, _ in C) and putaran < REVISI and time.monotonic() - t0 < BATAS_DTK:
        h, nk = max(C, key=lambda x: x[0]["nilai"]); putaran += 1
        try:
            baru = naskah.tulis({k: v for k, v in bahan.items() if k != "naskah_tetap"}, gaya, playbook, coba=4, revisi={"naskah": nk["adegan"], "catatan": h["catatan"]})
        except RuntimeError as e:
            print(f"[meja] revisi {putaran} gagal:", str(e)[:200], flush=True); continue
        hb = nilai(baru["adegan"], arena=ar); C.append((hb, baru)); _cetak(f"revisi {putaran}", hb, baru)
    L = [x for x in C if x[0]["lulus"]]
    if not L and wajib and C:
        L = C; print("[meja] tidak ada yang lulus: dipakai calon dengan nilai tertinggi supaya slot tetap terisi", flush=True)
    if not L:
        h = max((x[0] for x in C), key=lambda x: x["nilai"], default=None)
        raise Tolak(f"naskah {bahan['topik']} belum cukup kuat ({h['nilai'] if h else 0}): " + "; ".join((h or {}).get("catatan", [])[:3]))
    h, nk = max(L, key=lambda x: x[0]["nilai"])
    nk["meja"] = {"nilai": h["nilai"], "lulus": bool(h["lulus"]), "calon": len(C), "revisi": putaran, "arena": h["arena"], "kirim_ke": [j["kirim_ke"] for j in h["juri"]], "ceritakan": [j["ceritakan"] for j in h["juri"]]}
    return nk


def _cetak(nama, h, nk):
    print(f"[meja] {nama} {'LULUS' if h['lulus'] else 'belum'} {h['nilai']} | juri {[j['nilai'] for j in h['juri']]} | belum: {sorted(k for k, v in h['ya'].items() if not v)} | "
          f"arena {h['arena']} | {baris(nk['adegan'])[0]} | diceritakan: {h['juri'][0]['ceritakan']} | dikirim: {h['juri'][0]['kirim_ke']}", flush=True)
    for c in h["catatan"][:8] if not h["lulus"] else []:
        print("[meja]    -", c[:230], flush=True)
