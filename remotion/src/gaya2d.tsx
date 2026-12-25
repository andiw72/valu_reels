// Gaya non-3D (pemilik 20 Des 2026: "tidak semua kategori harus animasi 3D"; referensi reel jadwal dividen bergaya aplikasi bank,
// 16 rb like, dan reel terminal trading neon, 27 rb like). Hanya latar dan bingkai: isi tetap template data (angka, banding, daftar, ...)
// supaya semua angka tetap dari FAKTA. Tanpa merek bank/aplikasi, tanpa nominal hiasan.
//  - ponsel: layar ponsel mode gelap hijau tua, bilah status + judul layar generik, kartu isi di dalam layar, ponsel memudar ke bawah.
//  - terminal: layar terminal gelap, kisi neon perspektif, garis pindai, bilah atas monospace; satu sorot terang di tengah.
//  - kapur (riset harian 23 Des 2026): papan tulis kapur hijau tua berbingkai kayu, bekas hapusan samar, satu sorot lampu kelas.
//    Tiap kalimat "ditulis" kapur dari kiri ke kanan (garis tulis), baris terakhir digaris bawahi kapur kuning. Dasar: dua reel
//    blueprint diarsip pemilik 22 Des 2026 (cacat tampilan berat, kartu teks mepet tepi); reel terbaik pekan ini (pajak_dividen,
//    21 rb views, 404 simpan) bergaya "menjelaskan" yang tenang. Papan tulis = penjelasan langkah demi langkah tanpa kartu UI.
import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';
import {FONT} from './kit';

export type G2 = {jenis: 'ponsel' | 'terminal' | 'kapur'; judul?: string; warna?: string | null; tata?: number; pola?: number; kartu?: number};

// pola latar per reel (variasi.py): 0 polos, 1 titik, 2 garis diagonal
const Pola: React.FC<{p?: number; c: string}> = ({p, c}) => p === 1 ? (
  <AbsoluteFill style={{backgroundImage: `radial-gradient(${c}2A 2px, transparent 2.5px)`, backgroundSize: '44px 44px'}} />
) : p === 2 ? (
  <AbsoluteFill style={{backgroundImage: `repeating-linear-gradient(135deg, ${c}14 0px, ${c}14 2px, transparent 2px, transparent 36px)`}} />
) : null;

const Ponsel: React.FC<{v: G2; t: number}> = ({v, t}) => {
  const masuk = interpolate(t, [0, 0.6], [80, 0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.4))});
  const aksen = v.warna ?? '#22C38E';
  // tata: 0 tegak, 1 miring sedikit, 2 besar terpotong
  const tata = v.tata ?? 0; const rot = tata === 1 ? -2.5 : 0; const sk = tata === 2 ? 1.07 : 1;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 60% at 50% 35%, #12402F 0%, #062218 60%, #03140E 100%)'}}>
      <Pola p={v.pola} c={aksen} />
      {/* satu sorot terang di belakang ponsel */}
      <div style={{position: 'absolute', left: 140, top: 260, width: 800, height: 700, borderRadius: 9999, background: aksen, opacity: 0.18, filter: 'blur(120px)'}} />
      <div style={{position: 'absolute', left: 88, right: 88, top: 70 + masuk, height: 1500, borderRadius: 96, background: '#0A1712',
        transform: `rotate(${rot}deg) scale(${sk})`, transformOrigin: '50% 20%',
        border: '10px solid #1D2B25', boxShadow: '0 40px 120px rgba(0,0,0,0.55), inset 0 0 0 2px rgba(255,255,255,0.06)'}}>
        <div style={{position: 'absolute', top: 22, left: '50%', marginLeft: -90, width: 180, height: 44, borderRadius: 30, background: '#000'}} />
        <div style={{position: 'absolute', top: 30, left: 60, color: '#E9F5EF', fontFamily: FONT, fontSize: 30, fontWeight: 800}}>07:00</div>
        <div style={{position: 'absolute', top: 30, right: 60, display: 'flex', gap: 10, alignItems: 'center'}}>
          {[18, 24, 30].map((h, i) => <div key={i} style={{width: 8, height: h, borderRadius: 3, background: '#E9F5EF', opacity: 0.85}} />)}
          <div style={{width: 46, height: 24, borderRadius: 7, border: '3px solid #E9F5EF', marginLeft: 6}} />
        </div>
        {v.judul && (
          <div style={{position: 'absolute', top: 84, left: 0, right: 0, textAlign: 'center', color: '#9FB8AC', fontFamily: FONT, fontSize: 28, fontWeight: 700,
            letterSpacing: 1}}>{v.judul}</div>
        )}
        <div style={{position: 'absolute', top: 128, left: 40, right: 40, height: 2, background: 'rgba(255,255,255,0.08)'}} />
      </div>
      {/* ponsel memudar ke latar sebelum pita subtitle */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1040, height: 880, background: 'linear-gradient(180deg, rgba(3,20,14,0) 0%, #03140E 38%)'}} />
    </AbsoluteFill>
  );
};

const Terminal: React.FC<{v: G2; t: number}> = ({v, t}) => {
  const aksen = v.warna ?? '#29E3FF';
  const geser = (t * 40) % 80;
  return (
    <AbsoluteFill style={{background: '#04060C', overflow: 'hidden'}}>
      <Pola p={v.pola} c={aksen} />
      {/* kisi lantai perspektif */}
      <div style={{position: 'absolute', left: -540, right: -540, top: 980, height: 1200, transform: 'perspective(700px) rotateX(62deg)', transformOrigin: '50% 0%',
        backgroundImage: `linear-gradient(${aksen}33 2px, transparent 2px), linear-gradient(90deg, ${aksen}33 2px, transparent 2px)`,
        backgroundSize: '80px 80px', backgroundPosition: `0 ${geser}px`}} />
      {/* kisi dinding samar */}
      <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)',
        backgroundSize: '54px 54px'}} />
      {/* satu sorot terang */}
      <div style={{position: 'absolute', left: 190, top: 330, width: 700, height: 620, borderRadius: 9999, background: aksen, opacity: 0.16, filter: 'blur(130px)'}} />
      {/* bilah atas monospace */}
      <div style={{position: 'absolute', top: 160, left: 90, right: 90, height: 64, borderRadius: 12, border: `2px solid ${aksen}55`, background: 'rgba(8,14,26,0.85)',
        display: 'flex', alignItems: 'center', gap: 18, padding: '0 24px', fontFamily: 'ui-monospace, Menlo, Consolas, monospace', fontSize: 26, color: '#C9F6FF'}}>
        <div style={{width: 14, height: 14, borderRadius: 9999, background: '#FF4D6D', boxShadow: '0 0 12px #FF4D6D', opacity: Math.floor(t * 2) % 2 ? 1 : 0.35}} />
        <span style={{letterSpacing: 2}}>{(v.judul ?? 'ANALISIS').toUpperCase()}</span>
      </div>
      {/* garis pindai */}
      <AbsoluteFill style={{background: 'repeating-linear-gradient(180deg, rgba(255,255,255,0.025) 0px, rgba(255,255,255,0.025) 2px, transparent 2px, transparent 5px)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 70% at 50% 40%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%)'}} />
    </AbsoluteFill>
  );
};

const Kapur: React.FC<{v: G2; t: number}> = ({v, t}) => {
  const aksen = v.warna ?? '#F2D45C';
  // tata: 0 papan penuh, 1 papan sedikit miring (difoto dari samping), 2 papan lebih dekat
  const tata = v.tata ?? 0; const rot = tata === 1 ? -1.2 : 0; const sk = tata === 2 ? 1.05 : 1;
  const napas = 1 + 0.006 * Math.sin(t * 0.7);  // kamera bernapas pelan, bukan diam
  return (
    <AbsoluteFill style={{background: '#14100C', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 40, right: 40, top: 236, height: 830, transform: `rotate(${rot}deg) scale(${sk * napas})`, transformOrigin: '50% 40%',
        borderRadius: 12, border: '26px solid #6B4A2E', boxShadow: '0 30px 90px rgba(0,0,0,0.6), inset 0 0 0 3px rgba(0,0,0,0.35)',
        background: 'radial-gradient(ellipse 90% 70% at 45% 35%, #2F4A3D 0%, #243B31 55%, #1A2C24 100%)', overflow: 'hidden'}}>
        {/* bekas hapusan kapur: sapuan lebar samar, posisinya tetap (deterministik) */}
        {[[60, 120, 520, -8], [380, 380, 600, 6], [120, 620, 700, -3]].map(([x, y, w, r], i) => (
          <div key={i} style={{position: 'absolute', left: x, top: y, width: w, height: 150, borderRadius: 9999, transform: `rotate(${r}deg)`,
            background: 'rgba(235,240,230,0.05)', filter: 'blur(26px)'}} />
        ))}
        <Pola p={v.pola === 2 ? 0 : v.pola} c="#E8EFE6" />
        {v.judul && (
          <div style={{position: 'absolute', top: 40, left: 60, fontFamily: FONT, fontSize: 30, fontWeight: 700, letterSpacing: 3, color: 'rgba(240,244,236,0.7)',
            textShadow: '0 0 3px rgba(240,244,236,0.5)'}}>{v.judul.toUpperCase()}</div>
        )}
        {v.judul && <div style={{position: 'absolute', top: 92, left: 60, width: 260, height: 4, borderRadius: 4, background: aksen, opacity: 0.7}} />}
      </div>
      {/* satu sorot lampu kelas dari kiri atas, sisanya gelap */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 55% at 35% 30%, rgba(255,244,214,0.10) 0%, rgba(0,0,0,0) 60%)'}} />
      {/* papan berakhir di y 1066 (atas zona subtitle 1080-1340, bar atas IG sampai y 220): subtitle di dinding gelap, tanpa tumpang tindih */}
    </AbsoluteFill>
  );
};

export const Gaya2D: React.FC<{v: G2; t: number}> = ({v, t}) => (v.jenis === 'terminal' ? <Terminal v={v} t={t} /> : v.jenis === 'kapur' ? <Kapur v={v} t={t} /> : <Ponsel v={v} t={t} />);

// Adegan cerita di gaya 2D (tanpa tokoh/dunia 3D): tiap kalimat muncul sebagai kartu notifikasi (ponsel) atau baris log (terminal).
// Isinya frasa tebal dari kalimat narasi itu sendiri (sudah lolos cek angka), jadi tidak ada teks baru yang dikarang.
const inti = (s: string) => {
  const b = [...s.matchAll(/\*\*(.+?)\*\*/g)].map((m) => m[1]);
  if (b.length) return b.join(' · ');
  const w = s.replace(/\*\*/g, '').split(/\s+/); return w.slice(0, 5).join(' ') + (w.length > 5 ? '…' : '');
};
export const Notif: React.FC<{caps: {at: number; show?: string; text?: string}[]; t: number; jenis: 'ponsel' | 'terminal' | 'kapur'; accent: string; kartu?: number}> = ({caps, t, jenis, accent, kartu}) => {
  const list = caps.slice(0, 3);
  if (jenis === 'kapur') return <TulisKapur list={list} t={t} accent={accent} />;
  return (
    <AbsoluteFill>
      {list.map((c, i) => {
        const k = interpolate(t, [c.at - 0.05, c.at + 0.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.6))});
        if (k <= 0) return null;
        const teks = inti(String(c.show ?? c.text ?? ''));
        const y = 300 + i * 190;
        if (jenis === 'ponsel' && kartu === 1) {  // gelembung chat bergantian kiri-kanan
          const kanan = i % 2 === 1;
          return (
            <div key={i} style={{position: 'absolute', top: y, [kanan ? 'right' : 'left']: 130, maxWidth: 680, opacity: k,
              transform: `scale(${0.85 + 0.15 * k})`, transformOrigin: kanan ? '100% 50%' : '0% 50%', borderRadius: kanan ? '34px 34px 8px 34px' : '34px 34px 34px 8px',
              background: kanan ? accent : 'rgba(40,58,50,0.95)', color: kanan ? '#04140D' : '#F2FBF6', padding: '22px 30px', fontFamily: FONT, fontSize: 40, fontWeight: 800}}>{teks}</div>
          );
        }
        return jenis === 'terminal' ? (
          <div key={i} style={{position: 'absolute', left: 120, right: 120, top: y, opacity: k, transform: `translateX(${(1 - k) * -40}px)`,
            fontFamily: 'ui-monospace, Menlo, Consolas, monospace', fontSize: 46, fontWeight: 700, color: i === list.length - 1 ? accent : '#C9F6FF',
            textShadow: `0 0 18px ${accent}66`}}>{'> '}{teks}</div>
        ) : (
          <div key={i} style={{position: 'absolute', left: 130, right: 130, top: y, opacity: k, transform: `translateY(${(1 - k) * -30}px) scale(${0.92 + 0.08 * k})`,
            borderRadius: 34, background: 'rgba(40,58,50,0.92)', border: '2px solid rgba(255,255,255,0.08)', padding: '24px 28px', display: 'flex', gap: 22,
            alignItems: 'center', boxShadow: '0 18px 40px rgba(0,0,0,0.35)'}}>
            <div style={{width: 72, height: 72, borderRadius: 20, background: accent, flexShrink: 0}} />
            <div style={{fontFamily: FONT, color: '#F2FBF6', fontSize: 40, fontWeight: 800, lineHeight: 1.15}}>{teks}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// Papan angka per babak (variasi papan=1, referensi cerita bertokoh 20 Des 2026): angka berhuruf tebal pertama di narasi adegan
// (sudah lolos cek angka FAKTA) tampil besar di papan atas dengan nomor babak. Adegan tanpa angka tebal: tanpa papan.
export const Papan: React.FC<{caps: {at: number; show?: string}[]; t: number; babak: number; accent: string; label?: string | null; sub?: string | null; big?: string | null}> = ({caps, t, accent, label, sub, big}) => {
  let angka = '';
  for (const c of caps) {
    const m = [...String(c.show ?? '').matchAll(/\*\*(.+?)\*\*/g)].map((x) => x[1]).find((x) => /\d/.test(x));
    if (m) { angka = m; break; }
  }
  if (!angka) return null;
  const k = interpolate(t, [0.05, 0.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.5))});
  // label dan sub hanya tampil bila angka yang diucapkan memang angka milik label itu
  const digit = (x?: string | null) => String(x ?? '').replace(/[^\d,]/g, '');
  const cocok = digit(big) !== '' && digit(big) === digit(angka);
  const s2 = cocok && sub && caps[1] ? interpolate(t, [caps[1].at, caps[1].at + 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  const fs = angka.length <= 6 ? 120 : angka.length <= 10 ? 92 : 68;
  return (
    <div style={{position: 'absolute', left: 170, right: 170, top: 270, transform: `translateY(${(1 - k) * -60}px)`, opacity: k, textAlign: 'center',
      background: 'rgba(10,14,24,0.86)', border: `4px solid ${accent}`, borderRadius: 18, padding: '16px 20px 22px', boxShadow: '0 20px 50px rgba(0,0,0,0.45)'}}>
      {/* 23 Des 2026: "BABAK n" tidak berarti apa-apa bagi penonton; diganti arti angkanya */}
      {cocok && label && <div style={{fontFamily: FONT, fontSize: 34, fontWeight: 800, letterSpacing: 1, color: '#D5DAE1'}}>{label}</div>}
      <div style={{fontFamily: FONT, fontSize: fs, fontWeight: 900, lineHeight: 1.05, color: accent, fontVariantNumeric: 'tabular-nums'}}>{angka}</div>
      {s2 > 0 && <div style={{fontFamily: FONT, fontSize: 38, fontWeight: 800, color: '#FFFFFF', opacity: s2, marginTop: 6}}>{sub}</div>}
    </div>
  );
};

// Papan pembuka di atas cuplikan nyata (24 Des 2026): label, angka/kata besar, lalu kalimat kedua. Cuplikan tetap terlihat di bawahnya.
export const PapanHook: React.FC<{d: any; caps: {at: number}[]; t: number; accent: string}> = ({d, caps, t, accent}) => {
  const k = interpolate(t, [0, 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.4))});
  const t2 = caps[1]?.at ?? 1; const s2 = interpolate(t, [t2, t2 + 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const besar = String(d.big ?? ''); const fs = besar.length <= 6 ? 130 : besar.length <= 12 ? 92 : 64;
  return (
    <div style={{position: 'absolute', left: 130, right: 130, top: 270, transform: `scale(${0.9 + 0.1 * k})`, textAlign: 'center',
      background: 'rgba(10,14,24,0.88)', borderRadius: 18, padding: '20px 24px 26px', boxShadow: '0 20px 50px rgba(0,0,0,0.45)'}}>
      {d.kicker && <div style={{fontFamily: FONT, fontSize: 36, fontWeight: 800, color: '#D5DAE1'}}>{d.kicker}</div>}
      {/* kalimat panjang (mis. judul berita) putih dengan garis aksen: biru di latar gelap sulit terbaca (audit reel BMRI 25 Des 2026) */}
      <div style={{fontFamily: FONT, fontSize: fs, fontWeight: 900, lineHeight: 1.08, color: besar.length > 12 ? '#FFFFFF' : accent, fontVariantNumeric: 'tabular-nums', ...(besar.length > 12 ? {borderBottom: `5px solid ${accent}`, paddingBottom: 6, display: 'inline-block'} : {})}}>{besar}</div>
      {d.sub && <div style={{fontFamily: FONT, fontSize: 42, fontWeight: 800, color: '#FFFFFF', opacity: s2, marginTop: 8}}>{d.sub}</div>}
    </div>
  );
};

// Tulisan kapur: tiap baris terbuka dari kiri ke kanan selama ~0,6 dtk (seperti ditulis), nomor langkah di kiri, baris terakhir
// digaris bawahi kapur aksen. Lebar baris dibatasi 760 px dan maksimal 2 baris per kalimat supaya tidak mepet bingkai (cacat blueprint).
const TulisKapur: React.FC<{list: {at: number; show?: string; text?: string}[]; t: number; accent: string}> = ({list, t, accent}) => (
  <AbsoluteFill>
    {list.map((c, i) => {
      const tulis = interpolate(t, [c.at - 0.05, c.at + 0.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
      if (tulis <= 0) return null;
      const teks = inti(String(c.show ?? c.text ?? ''));
      const akhir = i === list.length - 1;
      const garis = interpolate(t, [c.at + 0.6, c.at + 0.95], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
      const y = 405 + i * 200;
      return (
        <div key={i} style={{position: 'absolute', left: 130, top: y, width: 740, display: 'flex', gap: 26, alignItems: 'flex-start'}}>
          <div style={{fontFamily: FONT, fontSize: 44, fontWeight: 800, color: accent, opacity: Math.min(1, tulis * 3), lineHeight: 1.15,
            textShadow: `0 0 4px ${accent}88`, fontVariantNumeric: 'tabular-nums'}}>{i + 1}.</div>
          <div style={{position: 'relative', maxWidth: 660}}>
            <div style={{fontFamily: FONT, fontSize: 46, fontWeight: 800, lineHeight: 1.15, color: '#F1F4EC', letterSpacing: 0.5,
              textShadow: '0 0 3px rgba(241,244,236,0.65), 1px 1px 0 rgba(241,244,236,0.18)', clipPath: `inset(-10px ${(1 - tulis) * 100}% -10px -10px)`,
              display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'}}>{teks}</div>
            {akhir && garis > 0 && (
              <div style={{position: 'absolute', left: 0, bottom: -16, height: 6, width: `${garis * 100}%`, borderRadius: 6, background: accent, opacity: 0.85,
                transform: 'rotate(-0.8deg)', boxShadow: `0 0 6px ${accent}88`}} />
            )}
          </div>
        </div>
      );
    })}
  </AbsoluteFill>
);
