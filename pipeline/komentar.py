"""Balas komentar Instagram @valu.id otomatis (keputusan pemilik 10 Des 2026).

python3 pipeline/komentar.py [--dry]
Tiap run: baca komentar 7 hari terakhir di 25 media terbaru, lewati yang sudah dibalas @valu.id atau sudah ada di
data/komentar.jsonl, minta Gemini memilih aksi (balas / lewati) dan menulis balasan, validasi, lalu kirim.
Tidak pernah menyembunyikan atau menghapus komentar (keputusan pemilik 10 Des 2026).
Pengaman: tanpa saran beli/jual, tanpa janji hasil, tanpa link/promosi, angka hanya yang ada di caption reel,
maksimal 1 balasan per komentar, maksimal 30 balasan per run.
Selektif (21 Des 2026): reel biasa maks 6 balasan (pertanyaan/permintaan + ~35% komentar bermakna, like terbanyak dulu,
satu per orang); reel hype (>= 20 komentar) hanya 5 komentar teratas; komentar remeh (emoji, 'mantap') dilewati. Semua aksi dicatat di data/komentar.jsonl.
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import angka  # noqa: E402
import belajar  # noqa: E402
import gemini  # noqa: E402
import ig  # noqa: E402
import permintaan  # noqa: E402
import topik  # noqa: E402

MINTA = re.compile(r"\b(coba|bahas|hitung|request|req|minta|next|selanjutnya|berikutnya|gimana|kalau|dong|please|tolong)\b", re.I)

LOG = os.path.join(ROOT, "data", "komentar.jsonl")
MAKS = 30
# Kebijakan balas selektif (pemilik 21 Des 2026 20:01: "jangan reply semua, beberapa saja; kalau post hype, top comment saja").
HYPE = 20          # >= 20 komentar di satu reel = hype: hanya komentar teratas (like terbanyak) yang dibalas
TOP_HYPE = 5       # jumlah komentar teratas yang dibalas di reel hype
MAKS_MEDIA = 6     # batas balasan per reel biasa (seluruh waktu, termasuk run sebelumnya)
PORSI_BIASA = 0.35 # komentar biasa (bukan pertanyaan/permintaan) yang dibalas, dipilih dari like terbanyak
LARANG = ["beli saham", "jual saham", "pasti untung", "dijamin", "cuan pasti", "link", "bio", "http", "www.", "wa.me", "dm aku", "transfer",
          "rekomendasi saham", "borong", "valu.id"]


def dibalas_per_media():
    if not os.path.exists(LOG):
        return {}
    c = {}
    for x in open(LOG):
        if x.strip():
            r = json.loads(x)
            if r.get("aksi") == "balas":
                c[r.get("media")] = c.get(r.get("media"), 0) + 1
    return c


def _remeh(t):
    """Komentar pendek tanpa isi (emoji, 'mantap', 'keren') tidak perlu dibalas kecuali termasuk teratas."""
    kata = re.findall(r"[A-Za-z0-9]+", t)
    return len(kata) < 3 and "?" not in t


def saring(baru, total, sudah_media):
    """Pilih komentar yang layak dibalas di satu reel. Permintaan emiten tetap tercatat di antrean walau tidak dibalas."""
    urut = sorted(baru, key=lambda x: -x.get("_suka", 0))
    if total >= HYPE:  # reel ramai: balas top comment saja
        sisa = max(0, TOP_HYPE - sudah_media)
        top = sorted(urut, key=lambda x: -x.get("_suka", 0))[:TOP_HYPE]
        return [x for x in top if x.get("_suka", 0) > 0 or x.get("permintaan")][:sisa]
    sisa = max(0, MAKS_MEDIA - sudah_media)
    penting = [x for x in urut if x.get("permintaan") or "?" in x["teks"]]
    biasa = [x for x in urut if x not in penting and not _remeh(x["teks"])]
    n_biasa = max(1 if biasa and not penting else 0, round(len(biasa) * PORSI_BIASA))
    pilih, satu_orang = [], set()
    for x in penting + biasa[:n_biasa]:
        if x["username"] in satu_orang:  # satu balasan per orang per reel
            continue
        satu_orang.add(x["username"]); pilih.append(x)
    return pilih[:sisa]


def sudah():
    if not os.path.exists(LOG):
        return set()
    return {json.loads(x)["id"] for x in open(LOG) if x.strip()}


def catat(r):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")


def media_terbaru():
    uid = ig.akun()["user_id"]
    return ig._req("GET", f"{uid}/media", {"fields": "id,caption,timestamp,permalink", "limit": 25}).get("data", []), uid


def komentar(mid):
    d = ig._req("GET", f"{mid}/comments", {"fields": "id,text,username,timestamp,like_count,replies{username}", "limit": 50})
    return d.get("data", [])


def _buruk():
    """Balasan yang dihapus pemilik (sinyal_pemilik): contoh yang tidak boleh ditiru gaya/isinya."""
    try:
        import sinyal_pemilik
        c = sinyal_pemilik.contoh_buruk()
    except Exception:  # noqa: BLE001
        c = []
    return ("Balasan berikut pernah DIHAPUS pemilik karena kurang pas; jangan tiru gaya maupun isinya:\n"
            + "\n".join(f"- {x}" for x in c) + "\n\n") if c else ""


def minta(caption, daftar):
    p = f"""Kamu admin akun Instagram edukasi keuangan pribadi Indonesia (tanpa wajah). Tulis balasan komentar.
Gaya: ramah, santai, singkat (1-2 kalimat, maksimal 200 karakter), pakai "kamu", boleh 1 emoji. Bahasa mengikuti komentator.

Caption reel (konteks; satu-satunya sumber angka):
{caption[:900]}

Aturan:
- Jangan beri saran membeli/menjual saham atau produk tertentu, jangan janji hasil, jangan menyebut merek, link lain, atau bio.
- Bila komentator bertanya soal saham/emiten lain, harga wajar, atau cara mengecek sendiri: arahkan ke "cek sendiri di bit.ly/valuid-app"
  (tulis persis begitu; satu-satunya alamat yang boleh disebut).
- Pertanyaan pribadi (kondisi keuangan spesifik): beri arahan umum singkat, sarankan hitung sendiri atau konsultasi perencana keuangan.
- Angka hanya dari caption. Jangan membuat angka baru.
- Jawaban atas pertanyaan ajakan di reel: apresiasi jawabannya dan tambahkan satu tips singkat.
- Aksi "lewati" untuk: spam, promosi, judi, link, emoji saja tanpa makna (boleh dibalas singkat bila positif), atau yang tidak perlu dibalas.
- Komentar kasar, SARA, pelecehan, atau penipuan: aksi "lewati" (jangan dibalas).
- Bila komentar punya field "permintaan" (penonton minta emiten dihitung): balas sesuai "status" di field itu, sebut kodenya,
  jangan janji tanggal pasti, jangan bilang masuk antrean bila statusnya belum bisa dihitung. Tanpa field itu, jangan pernah bilang "masuk antrean".

{_buruk()}Komentar:
{json.dumps(daftar, ensure_ascii=False, indent=1)}

Jawab JSON saja: [{{"id": "...", "aksi": "balas|lewati", "balasan": "..."}}]"""
    _, t = gemini.tanya(p, as_json=True, temperature=0.6)
    return json.loads(t)


def aman(teks, caption):
    t = teks.strip()
    if not t or len(t) > 220:
        return False, "panjang"
    tl = t.lower().replace("bit.ly/valuid-app", "")
    if any(w in tl for w in LARANG):
        return False, "kata terlarang"
    if re.search(r"[a-z0-9-]+\.(ly|com|id|co|net|me|io|app)\b", tl):
        return False, "alamat lain"
    izin = set(angka.angka_dalam(caption))
    if angka.angka_sah(t, izin):
        return False, "angka di luar caption"
    return True, ""


def kirim_tertunda(dry=False):
    """Balasan susulan dari antrean permintaan (mis. koreksi janji antrean yang tidak bisa ditepati)."""
    for r in permintaan.tertunda():
        print("balasan tertunda:", r["kode"], r["comment_id"], r["balas_tertunda"][:80])
        if dry:
            continue
        try:
            permintaan.tandai_terkirim(r["comment_id"], ig._req("POST", f"{r['comment_id']}/replies", {"message": r["balas_tertunda"]}).get("id"))
        except RuntimeError as e:
            print("gagal:", str(e)[:150])


def pulihkan_media_id(dry=False):
    """Riwayat yang terbit tapi media_id kosong (commit riwayat sempat bentrok): cocokkan permalink dengan daftar media IG."""
    rows = belajar.riwayat(); kosong = [r for r in rows if r.get("permalink") and not r.get("media_id")]
    if not kosong:
        return
    media = ig._req("GET", f"{ig.IG_USER_ID}/media", {"fields": "id,permalink", "limit": 50}).get("data", [])
    peta = {m.get("permalink", "").rstrip("/"): m["id"] for m in media}
    for r in kosong:
        mid = peta.get(r["permalink"].rstrip("/"))
        if mid:
            r["media_id"] = mid; print("media_id dipulihkan:", r["id"], mid)
    if not dry:
        belajar.tulis_riwayat(rows)


def main(dry=False):
    ok = sudah(); n = 0
    try:  # reel diarsip / balasan dihapus pemilik = sinyal "kurang" (pemilik 21 Des 2026), bukan galat
        import sinyal_pemilik
        sinyal_pemilik.periksa(dry)
    except Exception as e:  # noqa: BLE001
        print("sinyal pemilik gagal:", str(e)[:150])
    kirim_tertunda(dry)
    try:
        pulihkan_media_id(dry)
    except Exception as e:  # noqa: BLE001
        print("pulihkan media_id gagal:", str(e)[:150])
    try:  # data model emiten untuk mengenali permintaan "coba AADI" (pipeline/permintaan.py)
        db = topik.emiten_db(); kode_ada = set(db); valid = set(topik.calon_wajar(db))
    except Exception as e:  # noqa: BLE001
        print("data emiten gagal dibaca:", str(e)[:150]); db, kode_ada, valid = {}, set(), set()
    batas = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)
    media, uid = media_terbaru()
    akun_kami = ig.akun().get("username", "valu.id"); per_media = dibalas_per_media()
    for m in media:
        if n >= MAKS:
            break
        cap = m.get("caption") or ""
        baru = []; semua = komentar(m["id"])
        total = len([c for c in semua if c.get("username") != akun_kami])
        sudah_media = per_media.get(m["id"], 0) + sum(1 for c in semua if any(r.get("username") == akun_kami for r in (c.get("replies") or {}).get("data", [])))
        for c in semua:
            t = dt.datetime.fromisoformat(c["timestamp"].replace("+0000", "+00:00"))
            dibalas = any(r.get("username") == akun_kami for r in (c.get("replies") or {}).get("data", []))
            if c.get("username") == akun_kami or dibalas or c["id"] in ok or t < batas:
                continue
            item = {"id": c["id"], "username": c.get("username"), "teks": c.get("text", "")[:500]}
            teks = c.get("text", "")
            # kode emiten disebut: huruf besar semua, atau ada kata permintaan ("coba", "bahas", "hitung", ...)
            kode = [k for k in permintaan.deteksi(teks, kode_ada) if re.search(rf"\b{k}\b", teks) or MINTA.search(teks)]
            if kode:
                item["permintaan"] = ([permintaan.catat(k, c.get("username"), c["id"], m["id"], valid, db, suka=c.get("like_count", 0)) for k in kode] if not dry
                                      else [{"kode": k, "status": "antre (dry)" if k in valid else "tidak bisa (dry)"} for k in kode])
            item["_suka"] = c.get("like_count", 0)
            baru.append(item)
        if not baru:
            continue
        # skill ig-reply (20 Des 2026): yang paling layak dibalas dulu (permintaan emiten, pertanyaan, lalu like), karena kuota per run terbatas
        baru = saring(baru, total, sudah_media)  # balas selektif: beberapa saja, reel hype hanya top comment
        if not baru:
            continue
        print(f"[komentar] {m['id']}: {total} komentar, sudah dibalas {sudah_media}, pilih {len(baru)}", flush=True)
        baru.sort(key=lambda x: (not x.get("permintaan"), "?" not in x["teks"], -x.get("_suka", 0)))
        for x in baru:
            x.pop("_suka", None)
        try:
            keputusan = {x["id"]: x for x in minta(cap, baru[:MAKS - n])}
        except Exception as e:  # noqa: BLE001
            print("Gemini gagal:", str(e)[:200]); continue
        for c in baru[:MAKS - n]:
            k = keputusan.get(c["id"], {"aksi": "lewati"}); aksi = k.get("aksi", "lewati"); bal = (k.get("balasan") or "").strip()
            rec = {"id": c["id"], "media": m["id"], "username": c["username"], "komentar": c["teks"], "aksi": aksi,
                   "waktu": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
            if aksi == "balas":
                lolos, sebab = aman(bal, cap)
                if not lolos:
                    rec.update(aksi="lewati", sebab=f"balasan ditolak: {sebab}", draf=bal)
                else:
                    rec["balasan"] = bal
                    if not dry:
                        try:
                            rec["reply_id"] = ig._req("POST", f"{c['id']}/replies", {"message": bal}).get("id")
                        except RuntimeError as e:
                            rec.update(aksi="gagal", sebab=str(e)[:200])
                    n += 1
            elif aksi != "lewati":
                rec["aksi"] = "lewati"  # keputusan pemilik 10 Des 2026: tidak ada komentar yang disembunyikan atau dihapus
            print(json.dumps(rec, ensure_ascii=False)[:300])
            if not dry:
                catat(rec)
    print(f"selesai: {n} balasan{' (dry, tidak dikirim)' if dry else ''}")


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
