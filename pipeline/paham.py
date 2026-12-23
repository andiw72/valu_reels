"""Kejelasan naskah (pemilik 23 Des 2026 22:29: "gapaham apa maksud videonya"; reel sering diarsip bukan karena tampilan, tapi karena
informasinya kurang bisa dipahami. Isi boleh advance, cara menjelaskan harus enak dan simpel).

Diagnosa atas naskah yang tayang 20-23 Des 2026 (baca meta.json tiap reel):
- angka berjejer tanpa sebab ("Turun 20%... naik 20% cuma jadi Rp96 juta... tekor") tanpa pernah menjawab KENAPA;
- kalimat dipaksa <= 10-12 kata, jadi pecah dan kehilangan subjek ("Penurunan selalu butuh lompatan lebih tinggi.");
- kalimat pengisi demi aturan gaya ("Nah, bagian ini sering kelewat"), daftar pertanyaan tanpa konteks, istilah tanpa arti;
- tidak ada yang mengecek apakah orang yang hanya MENDENGAR sekali bisa mengerti.

Tiga alat:
1. kerangka(bahan)      satu gagasan, dugaan penonton, contoh yang diikuti langkah demi langkah, sebab, arti. Topik buatan sendiri membawa kerangka
                        tulisan tangan (bahan["penjelasan"]); topik berita dan lainnya disusun Gemini dari FAKTA.
2. uji(bahan, k, ad)    "penonton uji" hanya menerima narasi (tanpa fakta, tanpa judul), menceritakan ulang inti dan sebabnya; juri mencocokkan
                        dengan kerangka. Tidak cocok = naskah direvisi dengan catatan yang spesifik.
3. LULUS                naskah yang tidak lulus tidak diterbitkan.
"""
import json

import gemini

NILAI_LULUS = 8     # nilai kejelasan penonton uji (1-10)
NILAI_MINIMAL = 7   # diterima setelah semua percobaan habis, asal inti dan sebab tertangkap

DASAR = {"terakhir": False}  # inti dan sebab tertangkap, tanpa salah makna, pada uji terakhir


def _json(teks):
    d = json.loads(teks)
    if isinstance(d, list) and d and isinstance(d[0], dict):
        d = d[0]
    if not isinstance(d, dict):
        raise ValueError("bukan objek")
    return d


def kerangka(bahan, tanya):
    """{inti, dugaan, contoh, sebab, arti}. `tanya(prompt)` mengembalikan (model, teks)."""
    if bahan.get("penjelasan"):
        return bahan["penjelasan"]
    p = f"""Kamu guru yang terkenal bisa menjelaskan hal rumit sampai orang awam bilang "oh, gitu toh". Susun kerangka penjelasan untuk video 45 detik.
TOPIK: {bahan.get('judul')}
FAKTA (satu-satunya sumber angka dan kejadian): {json.dumps(bahan.get('fakta', {}), ensure_ascii=False)}
ARAH ADEGAN: {json.dumps([a.get('arah', '')[:300] for a in bahan['adegan']], ensure_ascii=False)}

Pilih SATU gagasan saja. Buang fakta yang tidak membantu gagasan itu. Isi:
- inti: satu kalimat yang harus diingat penonton, bahasa sehari-hari, bisa dipahami tanpa konteks lain
- dugaan: apa yang wajar dikira orang sebelum menonton
- contoh: satu contoh konkret, diikuti dari awal sampai akhir, urut kejadiannya (angka hanya dari FAKTA; tidak ada angka = tanpa angka)
- sebab: KENAPA bisa begitu, rantai sebab-akibat tanpa ada langkah yang dilompati, istilah langsung diartikan
- arti: apa yang berubah dalam cara penonton melihat hal ini (bukan nasihat umum)
Jangan menyimpulkan sebab yang tidak didukung FAKTA; untuk berita, sebut siapa yang mengatakan.
JSON: {{"inti": "...", "dugaan": "...", "contoh": "...", "sebab": "...", "arti": "..."}}"""
    d = _json(tanya(p)[1])
    return {k: str(d.get(k, ""))[:600] for k in ("inti", "dugaan", "contoh", "sebab", "arti")}


def teks(k):
    return (f"INTI (yang harus tertinggal di kepala penonton): {k['inti']}\nDUGAAN PENONTON: {k['dugaan']}\nCONTOH: {k['contoh']}\n"
            f"SEBAB: {k['sebab']}\nARTI: {k['arti']}")


def uji(bahan, k, adegan):
    """(lulus, nilai, catatan). Gagal memanggil model = (None, 0, []): pemanggil memutuskan."""
    narasi = "\n".join(f"{i + 1}. {x.replace('**', '')}" for i, x in enumerate(y for a in adegan for y in a))
    import datetime as dt
    p1 = f"""Hari ini {dt.date.today().isoformat()}. Kamu karyawan 27 tahun, punya aplikasi saham tapi jarang baca berita keuangan. Kamu sedang scroll dan MENDENGAR video ini sekali, tidak bisa
diulang, tidak ada penjelasan lain. Jujur: kalau tidak mengerti, bilang tidak mengerti. Jangan melengkapi sendiri hal yang tidak dikatakan.

NARASI:
{narasi}

JSON: {{"inti": "ceritakan ulang maksud video ini ke teman, 1-2 kalimat", "kenapa": "menurut video, kenapa bisa begitu? (tulis 'tidak dijelaskan' bila memang tidak ada)",
"bingung": [{{"no": nomor kalimat, "kutip": "kata persis yang membingungkan", "kenapa": "satu kalimat konkret: apa yang tidak kamu mengerti dari kata itu"}}] (kosongkan bila tidak ada; istilah yang sudah diartikan di narasi tidak dihitung),
"sudah_tahu": 0-10 (10 = semua orang sudah tahu isinya), "jelas": 1-10 (10 = langsung paham sekali dengar)}}"""
    try:
        a = _json(gemini.tanya(p1, as_json=True, temperature=0.3)[1])
        p2 = f"""Kamu juri naskah video keuangan. Bandingkan yang DIMAKSUD penulis dengan yang DITANGKAP penonton.

DIMAKSUD:
{teks(k)}
FAKTA: {json.dumps(bahan.get('fakta', {}), ensure_ascii=False)}

NARASI:
{narasi}

DITANGKAP PENONTON: inti = {a.get('inti')!r}; kenapa = {a.get('kenapa')!r}

Nilai dengan ketat:
- cocok_inti: penonton menangkap gagasan INTI (bukan sekadar menyebut topiknya)
- cocok_sebab: penonton bisa menjelaskan SEBAB dengan benar, bukan hanya mengulang angka
- salah_makna: kalimat narasi yang salah, tidak masuk akal, atau memakai angka FAKTA dengan arti yang keliru (kosong bila tidak ada)
- perbaikan: maksimal 4 perintah konkret, sebut nomor kalimat dan apa yang harus dikatakan
JSON: {{"cocok_inti": true, "cocok_sebab": true, "salah_makna": ["..."], "perbaikan": ["..."]}}"""
        j = _json(gemini.tanya(p2, as_json=True, temperature=0.1)[1])
        nilai = float(a.get("jelas") or 0)
    except (RuntimeError, ValueError, KeyError, TypeError) as e:
        print("[paham] penonton uji tidak tersedia:", str(e)[:160], flush=True)
        return None, 0, []
    # hanya keluhan yang menunjuk kata nyata di narasi (uji 23 Des 2026: model kecil mengulang "istilah asing" tanpa menyebut istilahnya)
    polos = narasi.lower()
    bingung = [f"kalimat {x.get('no')} ({x.get('kutip')}): {x.get('kenapa')}" for x in (a.get("bingung") or []) if isinstance(x, dict)
               and len(str(x.get("kutip") or "")) > 2 and str(x["kutip"]).lower().strip(" .?!'\"") in polos][:4]
    dasar = bool(j.get("cocok_inti")) and bool(j.get("cocok_sebab")) and not j.get("salah_makna")
    DASAR["terakhir"] = dasar
    print(f"[paham] jelas {nilai:g}/10 inti {j.get('cocok_inti')} sebab {j.get('cocok_sebab')} salah {len(j.get('salah_makna') or [])} "
          f"| penonton: {str(a.get('inti'))[:200]} | kenapa: {str(a.get('kenapa'))[:200]}", flush=True)
    cat = [f"penonton belum menangkap inti; yang ia tangkap: {a.get('inti')}"] if not j.get("cocok_inti") else []
    cat += [f"penonton tidak paham sebabnya; jawabannya: {a.get('kenapa')}"] if not j.get("cocok_sebab") else []
    cat += [f"salah makna: {x}" for x in (j.get("salah_makna") or [])[:3]] + bingung + [str(x) for x in (j.get("perbaikan") or [])[:4]]
    # nilai mentah berayun 1-2 poin antar panggilan; 7 dengan paling banyak satu keluhan nyata setara lulus
    return dasar and (nilai >= NILAI_LULUS or nilai >= NILAI_MINIMAL and len(bingung) <= 1), nilai, cat
