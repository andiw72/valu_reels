"""Cek koneksi: Gemini teks, Gemini TTS, Instagram (akun dan izin), Supabase (baca data harga wajar, token tersimpan).
Tidak menulis apa pun dan tidak memposting. python3 pipeline/cek.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
hasil = {}
try:
    import gemini
    m, t = gemini.tanya("Balas satu kata: siap")
    hasil["gemini_teks"] = f"OK ({m}: {t.strip()[:20]})"
except Exception as e:  # noqa: BLE001
    hasil["gemini_teks"] = f"GAGAL {str(e)[:300]}"
try:
    import suara
    y, sr, m = suara.tts("Halo, ini uji suara.")
    hasil["gemini_tts"] = f"OK ({m}, {len(y) / sr:.1f} dtk)"
except Exception as e:  # noqa: BLE001
    hasil["gemini_tts"] = f"GAGAL {str(e)[:400]}"
try:
    import ig
    if not ig.aktif():
        hasil["instagram"] = "IG_TOKEN kosong"
    else:
        a = ig.akun(); hasil["instagram"] = f"OK ({ig.jenis()}) @{a.get('username')} id {a.get('user_id')}"
        try:
            lim = ig._req("GET", f"{a['user_id']}/content_publishing_limit", {"fields": "quota_usage,config"})
            hasil["instagram_posting"] = f"OK {lim}"
        except Exception as e:  # noqa: BLE001
            hasil["instagram_posting"] = f"GAGAL {str(e)[:300]}"
        try:
            hasil["instagram_insight"] = "OK " + str(ig.insight("18141228748630706"))[:200]
        except Exception as e:  # noqa: BLE001
            hasil["instagram_insight"] = f"GAGAL {str(e)[:300]}"
except Exception as e:  # noqa: BLE001
    hasil["instagram"] = f"GAGAL {str(e)[:300]}"
try:
    import topik
    hasil["data_harga_wajar"] = f"OK {len(topik.calon_wajar(topik.emiten_db()))} emiten"
except Exception as e:  # noqa: BLE001
    hasil["data_harga_wajar"] = f"GAGAL {str(e)[:200]}"
hasil["arsip_token"] = "ada" if os.environ.get("ARSIP_TOKEN") else "kosong"
for k, v in hasil.items():
    print(f"{k}: {v}")
