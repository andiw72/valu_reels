"""Pustaka pola hook untuk kalimat pertama naskah (permintaan pemilik 16 Des 2026).

Diadaptasi dari rediumvex/viral-hooks-skill (MIT, 100 formula dalam 10 pemicu psikologi) ke bahasa Indonesia sehari-hari
dan ke aturan @valu.id: akun tanpa wajah, jadi tidak ada klaim pengalaman pribadi ("saya sudah coba ..."), angka hanya dari FAKTA,
tanpa kata beli/jual/murah/mahal/rekomendasi, tanpa janji hasil.

Tiap naskah diberi 3 pola: satu penghenti scroll (negasi, data spesifik, pertanyaan), satu penahan (cerita, emosi, pengakuan umum),
satu bebas. Gemini memilih satu dan mengisi [kurung] hanya dengan isi FAKTA, lalu menulis id-nya di "pola_hook" (dicatat di riwayat
supaya performa per pola bisa dipelajari).
"""
import random

# (id, pemicu, kelompok, pola). kelompok: "henti" = penghenti scroll, "tahan" = penahan tonton, "lain" = lainnya.
POLA = [
    ("P01", "penasaran", "lain", "Jarang ada yang bahas [hal tak terduga] soal [topik]."),
    ("P02", "penasaran", "lain", "Ternyata ini alasan [masalah umum] terus terjadi."),
    ("P03", "penasaran", "lain", "Biaya tersembunyi dari [hal populer] yang jarang disadari."),
    ("P04", "penasaran", "lain", "Apa yang terjadi kalau [tindakan] selama [jangka waktu dari FAKTA]?"),
    ("P05", "kontra", "lain", "Berhenti [saran umum], lihat dulu angka ini."),
    ("P06", "kontra", "lain", "Semua orang [kebiasaan], tapi ada satu hal yang kelewat."),
    ("P07", "kontra", "lain", "Kalau kamu masih [kebiasaan], coba cek ini dulu."),
    ("P08", "bukti", "lain", "Dari [jumlah dari FAKTA] [data], polanya cuma satu."),
    ("P09", "bukti", "lain", "Angka [X] jadi [Y] hanya karena [satu hal]."),
    ("P10", "emosi", "tahan", "Ini yang terasa waktu [momen uang sehari-hari]."),
    ("P11", "emosi", "tahan", "Kalau kamu pernah [pengalaman uang umum], ini buat kamu."),
    ("P12", "daftar", "lain", "[Jumlah kecil] tanda [masalah uang] yang sering diabaikan."),
    ("P13", "daftar", "lain", "Satu hitungan yang mengubah cara kamu lihat [topik]."),
    ("P14", "tanya", "henti", "Kamu tahu [angka/fakta mengejutkan] itu artinya apa?"),
    ("P15", "tanya", "henti", "Kenapa [hal umum] padahal [fakta berlawanan]?"),
    ("P16", "tanya", "henti", "Berapa sebenarnya [hal yang sering diremehkan]?"),
    ("P17", "tanya", "henti", "Mana yang lebih untung: [A] atau [B]?"),
    ("P18", "cerita", "tahan", "[Nama fiktif] [melakukan hal biasa]. [Jangka waktu] kemudian, [akibat dari FAKTA]."),
    ("P19", "cerita", "tahan", "Coba bayangkan [orang/tempat] dengan [angka dari FAKTA]."),
    ("P20", "cerita", "tahan", "Semua berawal dari [hal kecil sehari-hari]."),
    ("P21", "negasi", "henti", "[Kepercayaan umum] itu tidak sepenuhnya benar."),
    ("P22", "negasi", "henti", "Jangan [tindakan umum] sebelum tahu ini."),
    ("P23", "negasi", "henti", "Bukan [jawaban yang ditebak], jawabannya [fakta]."),
    ("P24", "spesifik", "henti", "[Angka persis dari FAKTA]. Itu [arti angka] buat kamu."),
    ("P25", "spesifik", "henti", "[Angka kecil] tiap [hari/bulan] jadi [angka besar] dalam [waktu]."),
    ("P26", "spesifik", "henti", "Selisih [angka] antara [A] dan [B]."),
    ("P27", "pengakuan", "tahan", "Banyak orang diam-diam [kebiasaan uang yang relatable]."),
    ("P28", "pengakuan", "tahan", "Hampir semua orang pernah salah soal [topik]."),
]


def pilih(acak=None, gaya=None):
    """Tiga pola berbeda pemicu: satu 'henti', satu 'tahan', satu dari sisanya."""
    r = acak or random.Random()
    henti = [p for p in POLA if p[2] == "henti"]
    tahan = [p for p in POLA if p[2] == "tahan"]
    # gaya hook lama tetap dihormati: 'tanya' -> pola pertanyaan, 'salah' -> negasi, 'angka'/'kontras' -> spesifik
    suka = {"tanya": "tanya", "salah": "negasi", "angka": "spesifik", "kontras": "spesifik"}.get(gaya or "")
    if suka and any(p[1] == suka for p in henti):
        henti = [p for p in henti if p[1] == suka]
    a = r.choice(henti); b = r.choice(tahan)
    sisa = [p for p in POLA if p[1] not in (a[1], b[1])]
    c = r.choice(sisa)
    return [a, b, c]


def blok(acak=None, gaya=None):
    ps = pilih(acak, gaya)
    baris = "\n".join(f"- {i}: {p} (pemicu {m})" for i, m, _, p in ps)
    return ("POLA HOOK (pilih SATU untuk kalimat pertama, isi [kurung] hanya dengan isi FAKTA atau hal sehari-hari tanpa angka baru; "
            "boleh disesuaikan supaya wajar diucapkan, maksimal 12 kata; tulis id-nya di \"pola_hook\"):\n" + baris)
