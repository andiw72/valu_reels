"""Lomba sebelum produksi (pemilik 27 Des 2026 18:49): ide dan pembuka diadu dulu di kertas, selagi murah diganti.

- ide(bahan)       satu temuan, siapa yang menyimpan atau mengirimnya, seberapa banyak orang sudah tahu. Ide lemah tidak diproduksi.
- hook(bahan, nk)  enam pembuka baru melawan pembuka asli, dinilai buta dua putaran dengan urutan acak. Yang menang dipakai bila lolos aturan naskah.
Gagal memanggil model = ide dan naskah asli dipakai; penyaring terakhir tetap kurasi.py."""
import json
import random

MIN_IDE = 6.5


def _j(t):
    d = json.loads(t)
    return d[0] if isinstance(d, list) else d


def ide(bahan):
    """(nilai 0-10 atau None, rincian)."""
    import gemini
    p = f"""Calon video 45 detik akun edukasi keuangan. Penonton: pekerja 23-40 tahun, sudah punya aplikasi saham. Nilai IDENYA, bukan bahasanya. Jujur dan pelit nilai.
JUDUL: {bahan.get('judul')}
PENJELASAN: {json.dumps(bahan.get('penjelasan') or {}, ensure_ascii=False)}
FAKTA: {json.dumps(bahan.get('fakta', {}), ensure_ascii=False)[:5000]}
JSON: {{"temuan": "satu kalimat: hal baru yang penonton tahu setelah ini, kosong bila tidak ada", "sudah_tahu": 0-10 (10 = hampir semua penonton sudah tahu),
"simpan": 0-10 (ia akan menyimpannya karena berguna nanti), "kirim": 0-10 (ia akan mengirimnya ke orang tertentu), "siapa": "siapa dan kenapa"}}"""
    try:
        d = _j(gemini.tanya(p, as_json=True, temperature=0.2)[1])
        if not str(d.get("temuan") or "").strip():
            return 0.0, d
        n = max(float(d["simpan"]), float(d["kirim"])) - max(0.0, float(d["sudah_tahu"]) - 5) * 0.5
        return round(n, 1), d
    except (RuntimeError, ValueError, KeyError, TypeError, IndexError) as e:
        print("[adu] ide tidak dinilai:", str(e)[:120], flush=True)
        return None, {}


def hook(bahan, nk, seed=0):
    """Ganti kalimat pertama bila ada yang menang jelas. Mengembalikan nk (diubah di tempat)."""
    import gemini
    import igskill
    import naskah
    try:
        asli = nk["adegan"][0][0]; isi = "\n".join(k for a in nk["adegan"] for k in a)
        p = f"""Naskah video pendek keuangan (kalimat pertama = pembuka):
{isi}

FAKTA (satu-satunya sumber angka): {json.dumps(bahan.get('fakta', {}), ensure_ascii=False)[:5000]}

Tulis 6 pengganti KALIMAT PERTAMA saja, masing-masing dengan cara yang berbeda: akibat yang mengejutkan, hal yang dikira benar ternyata salah, kerugian yang tidak disadari,
pertanyaan yang tidak bisa dijawab spontan, adegan konkret, perbandingan yang janggal. Syarat: satu kalimat, maksimal 12 kata, langsung nyambung ke kalimat kedua,
bisa dipahami tanpa konteks, dijawab oleh isi video, bahasa lisan sehari-hari, tebalkan 1 kata kunci dengan **. Tanpa salam, tanpa menakut-nakuti, tanpa nasihat beli atau jual,
tanpa angka di luar FAKTA. JSON: {{"hook": ["...", "...", "...", "...", "...", "..."]}}"""
        calon = [igskill.bersihkan(str(x)).strip() for x in _j(gemini.tanya(p, as_json=True, temperature=0.9)[1])["hook"]][:6]
        lolos = []
        for c in calon:
            h = json.loads(json.dumps(nk)); h["adegan"][0][0] = c
            if len(c.split()) <= 14 and not naskah.periksa(bahan, h):
                lolos.append(c)
        if not lolos:
            print("[adu] tidak ada pembuka baru yang lolos aturan", flush=True); return nk
        L = [asli] + lolos; poin = [0.0] * len(L); rng = random.Random(seed)
        for putaran in range(2):
            u = list(range(len(L))); rng.shuffle(u)
            q = f"""Kamu sedang menggulir Instagram. Tiap baris adalah kalimat pertama video berbeda tentang topik yang sama. Untuk tiap baris: nilai 0-10 seberapa besar kamu berhenti dan
menonton lanjutannya. Turunkan nilai bila kaku, membingungkan, terdengar seperti iklan, atau sudah sering dipakai.
{chr(10).join(f'{i + 1}. {L[k].replace("**", "")}' for i, k in enumerate(u))}
KALIMAT KEDUA video: {(nk['adegan'][0][1:] or nk['adegan'][1])[0].replace('**', '')}
JSON: {{"nilai": [angka per baris, berurutan]}}"""
            n = _j(gemini.tanya(q, as_json=True, temperature=0.3)[1])["nilai"]
            if len(n) != len(L):
                raise ValueError("jumlah nilai tidak cocok")
            for i, k in enumerate(u):
                poin[k] += float(n[i]) / 2
        j = max(range(len(L)), key=lambda k: poin[k])
        nk["adu_hook"] = [[L[k].replace("**", ""), round(poin[k], 1)] for k in sorted(range(len(L)), key=lambda k: -poin[k])]
        if j and poin[j] >= poin[0] + 0.5:  # selisih tipis = pertahankan yang asli
            nk["adegan"][0][0] = L[j]
        print("[adu] pembuka:", nk["adu_hook"], "| dipakai:", nk["adegan"][0][0], flush=True)
    except (RuntimeError, ValueError, KeyError, TypeError, IndexError) as e:
        print("[adu] pembuka dilewati:", str(e)[:150], flush=True)
    return nk
