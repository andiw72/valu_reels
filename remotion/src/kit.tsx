// Komponen bersama reel @valu.id. Aturan tampilan: docs/checklist-tampilan.md (area aman Instagram, teks minimal 28 px,
// tanpa CSS filter supaya bebas glitch, angka besar dibatasi lebar 780 px).
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export const C = {
  bg: '#0A0E14', text: '#F4F5F7', sub: '#B4BCC6', dim: '#6B7280', line: 'rgba(255,255,255,0.05)',
  hijau: '#10B981', emas: '#F59E0B', biru: '#5B8FD6', merah: '#EF4444', card: 'rgba(255,255,255,0.05)', cardBorder: 'rgba(255,255,255,0.12)',
};
/** Token DESIGN.md (13 Des 2026): sudut hanya 8/12/18/bulat; panel data navy semi-transparan. */
export const R = {sm: 8, md: 12, lg: 18, full: 9999};
export const PANEL = {bg: 'rgba(8,22,44,0.82)', bgPekat: 'rgba(8,22,44,0.88)', border: 'rgba(255,255,255,0.14)'};
export type Warna = 'hijau' | 'emas' | 'biru' | 'merah' | 'abu';
export const warna = (w?: string) => (w === 'emas' ? C.emas : w === 'biru' ? C.biru : w === 'merah' ? C.merah : w === 'abu' ? C.dim : C.hijau);

export const W = 1080, H = 1920;
// Area kerja aman (HP 19,5:9 memotong ~96 px kiri-kanan; tombol IG di kanan y 1040-1480; UI bawah dari y 1380)
export const Z = {x0: 120, x1: 960, y0: 250, y1: 1040, capY0: 1080, capY1: 1340, capX1: 850};
export const CX = (Z.x0 + Z.x1) / 2; // 540
export const VW = Z.x1 - Z.x0; // 840
export const FONT = 'Inter, system-ui, sans-serif';
export const MAXW = 780; // lebar maksimal angka/judul besar

export type Cap = {at: number; dur: number; sp: number; show: string};

export const useT = () => useCurrentFrame() / useVideoConfig().fps;
export const prog = (t: number, a: number, b: number, ease = Easing.out(Easing.cubic)) =>
  interpolate(t, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
export const springAt = (t: number, at: number, fps: number, cfg: {damping?: number; stiffness?: number; mass?: number} = {}) =>
  spring({frame: Math.round((t - at) * fps), fps, config: {damping: 14, mass: 0.8, stiffness: 140, ...cfg}});

/** Ukuran huruf supaya teks satu baris muat di lebar w (perkiraan lebar glyph Inter tebal). */
export const fit = (s: string, w: number, max: number, min = 28, k = 0.6) =>
  Math.max(min, Math.min(max, Math.floor(w / Math.max(1, [...s].length * k))));

/** Saat elemen ke-i dari n muncul, disebar merata ke kalimat adegan. */
export const revealAt = (caps: Cap[], i: number, n: number) => {
  if (!caps.length) return 0;
  const k = Math.min(caps.length - 1, Math.floor((i * caps.length) / Math.max(1, n)));
  return caps[k].at + (n > caps.length ? ((i * caps.length) / n - k) * caps[k].sp : 0);
};

export const Background: React.FC<{glow: string; glow2?: string}> = ({glow, glow2 = C.hijau}) => {
  const t = useT();
  const drift = (t * 6) % 90;
  const gx = 50 + 18 * Math.sin(t * 0.25), gy = 30 + 8 * Math.cos(t * 0.2);
  const hx = 50 - 20 * Math.sin(t * 0.18 + 1), hy = 70 + 6 * Math.sin(t * 0.22);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, #0B1220 0%, ${C.bg} 55%, #07090D 100%)`}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 55% 35% at ${gx}% ${gy}%, ${glow}26 0%, ${glow}00 70%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 50% 30% at ${hx}% ${hy}%, ${glow2}18 0%, ${glow2}00 70%)`}} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <pattern id="grid" width="90" height="90" patternUnits="userSpaceOnUse" patternTransform={`translate(0 ${drift})`}>
            <path d="M 90 0 L 0 0 0 90" fill="none" stroke={C.line} strokeWidth="1.2" />
          </pattern>
        </defs>
        <rect width={W} height={H} fill="url(#grid)" />
      </svg>
      <Img src={staticFile('grain.png')} style={{position: 'absolute', width: W, height: H, opacity: 0.85}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 65% at 50% 40%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.7) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Teks satu baris di tengah area kerja; ukuran otomatis supaya tidak terpotong. */
export const Big: React.FC<{y: number; text: string; max: number; color?: string; weight?: number; opacity?: number; scale?: number;
  glow?: boolean; spacing?: number; w?: number; strike?: number; size?: number}> = ({
  y, text, max, color = C.text, weight = 900, opacity = 1, scale = 1, glow = false, spacing = 0, w = MAXW, strike = 0, size: sz,
}) => {
  const size = sz ?? fit(text, w, max);
  return (
    <div style={{position: 'absolute', left: CX - w / 2, width: w, top: y - size * 0.6, textAlign: 'center', fontFamily: FONT, fontSize: size,
      fontWeight: weight, color, opacity, letterSpacing: spacing, lineHeight: 1.2, whiteSpace: 'nowrap', transform: `scale(${scale})`,
      transformOrigin: '50% 60%', textShadow: glow ? `0 0 ${size * 0.3}px ${color}66` : undefined, fontVariantNumeric: 'tabular-nums'}}>
      <span style={{position: 'relative', display: 'inline-block'}}>
        {text}
        {strike > 0 && <span style={{position: 'absolute', left: '-4%', top: '52%', height: Math.max(6, size * 0.07), width: `${108 * strike}%`,
          background: C.emas, borderRadius: 6, transform: 'rotate(-4deg)', transformOrigin: 'left center'}} />}
      </span>
    </div>
  );
};

/** Label kecil berhuruf kapital (minimal 30 px). */
export const Kicker: React.FC<{y: number; text: string; color?: string; opacity?: number}> = ({y, text, color = C.sub, opacity = 1}) => (
  <div style={{position: 'absolute', left: Z.x0, width: VW, top: y - 20, textAlign: 'center', fontFamily: FONT, fontSize: fit(text, VW, 34, 28, 0.72),
    fontWeight: 800, letterSpacing: 4, color, opacity}}>{text.toUpperCase()}</div>
);

/** Paragraf pendek di tengah, maksimal 2 baris. */
export const Para: React.FC<{y: number; text: string; size?: number; color?: string; weight?: number; opacity?: number; w?: number}> = ({
  y, text, size = 56, color = C.text, weight = 800, opacity = 1, w = VW,
}) => {
  const s = Math.max(34, Math.min(size, Math.floor((w * 2) / Math.max(1, text.length * 0.55))));
  return (
    <div style={{position: 'absolute', left: CX - w / 2, width: w, top: y, textAlign: 'center', fontFamily: FONT, fontSize: s, fontWeight: weight,
      color, opacity, lineHeight: 1.18}}>{text}</div>
  );
};

export const Stamp: React.FC<{x: number; y: number; k: number; color: string; children: React.ReactNode; rot?: number; size?: number}> = ({x, y, k, color, children, rot = -8, size = 46}) => {
  if (k <= 0) return null;
  const s = interpolate(k, [0, 1], [2.0, 1]);
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${s})`, opacity: Math.min(1, k * 1.6),
      border: `5px solid ${color}`, color, borderRadius: 14, padding: '6px 22px', fontFamily: FONT, fontWeight: 900, fontSize: size, letterSpacing: 4,
      background: `${color}1f`, whiteSpace: 'nowrap'}}>{children}</div>
  );
};

/** Subtitle potongan pendek (1-3 kata) seperti referensi pemilik 9 Des 2026: besar, putih, berganti mengikuti ucapan.
 *  Pita aman x 120-850, y 1080-1340. Kata kunci (**tebal**) berwarna aksen. */
// Panjang ucapan (huruf) satu kata tampilan: angka dieja seperti narasi ("Rp9.125" = "sembilan ribu seratus dua puluh lima rupiah").
// Dipakai untuk waktu potongan subtitle supaya selaras dengan audio (pemilik 13 Des 2026: subtitle mendahului suara saat ada angka).
const SATUAN = ['', 'satu', 'dua', 'tiga', 'empat', 'lima', 'enam', 'tujuh', 'delapan', 'sembilan', 'sepuluh', 'sebelas'];
const eja = (n: number): string => {
  n = Math.floor(n);
  if (n < 12) return SATUAN[n];
  if (n < 20) return eja(n - 10) + ' belas';
  if (n < 100) return eja(Math.floor(n / 10)) + ' puluh ' + eja(n % 10);
  if (n < 200) return 'seratus ' + eja(n - 100);
  if (n < 1000) return eja(Math.floor(n / 100)) + ' ratus ' + eja(n % 100);
  if (n < 2000) return 'seribu ' + eja(n - 1000);
  if (n < 1e6) return eja(Math.floor(n / 1000)) + ' ribu ' + eja(n % 1000);
  if (n < 1e9) return eja(Math.floor(n / 1e6)) + ' juta ' + eja(n % 1e6);
  if (n < 1e12) return eja(Math.floor(n / 1e9)) + ' miliar ' + eja(n % 1e9);
  return eja(Math.floor(n / 1e12)) + ' triliun ' + eja(n % 1e12);
};
export const ucapLen = (w: string): number => {
  const m = w.match(/\d[\d.]*(,\d+)?/);
  if (!m) return w.length;
  const [bulat, desimal] = m[0].replace(/\./g, '').split(',');
  let t = eja(parseInt(bulat, 10) || 0) || 'nol';
  if (desimal) t += ' koma ' + desimal.split('').map((c) => SATUAN[+c] || 'nol').join(' ');
  if (/rp/i.test(w)) t += ' rupiah';
  if (w.includes('%')) t += ' persen';
  const sisa = w.replace(/rp/i, '').replace(m[0], '').replace(/[%.,!?:;]/g, '').trim();
  return t.replace(/\s+/g, ' ').trim().length + (sisa ? sisa.length + 1 : 0);
};

export const Captions: React.FC<{caps: Cap[]; accent: string}> = ({caps, accent}) => {
  const t = useT();
  const cap = caps.find((c) => t >= c.at && t < c.at + c.dur);
  if (!cap) return null;
  const words: {w: string; k: boolean}[] = [];
  cap.show.split('**').forEach((part, i) => part.split(' ').filter(Boolean).forEach((w) => {
    if (/^[.,!?:;)]+$/.test(w) && words.length && part[0] !== ' ') words[words.length - 1].w += w;
    // satuan menempel ke angka sebelumnya ("Rp147,5 juta", "10 tahun") supaya tidak terpisah ke potongan lain
    else if (/^(juta|ribu|miliar|triliun|tahun|bulan|hari|persen|jt|rb)[.,!?]*$/i.test(w) && words.length && /\d/.test(words[words.length - 1].w))
      words[words.length - 1].w += ' ' + w;
    else words.push({w, k: i % 2 === 1});
  }));
  // potong jadi kelompok maksimal 3 kata, putus setelah tanda baca; kata kunci panjang (angka) boleh sendiri
  const chunks: {w: string; k: boolean}[][] = []; let cur: {w: string; k: boolean}[] = [];
  words.forEach((o) => {
    // putus sebelum kata yang membuat potongan terlalu panjang (> 15 huruf), supaya tetap satu baris
    if (cur.length && cur.map((x) => x.w).join(' ').length + 1 + o.w.length > 15) { chunks.push(cur); cur = []; }
    cur.push(o);
    if (cur.length >= 3 || /[.,!?:;]$/.test(o.w)) { chunks.push(cur); cur = []; }
  });
  if (cur.length) chunks.push(cur);
  const lens = chunks.map((c) => c.reduce((a, x) => a + ucapLen(x.w) + 1, 0) + 2); const tot = lens.reduce((a, b) => a + b, 0);
  let acc = 0; const at = lens.map((l) => { const v = cap.at + (acc / tot) * cap.sp; acc += l; return v; });
  let idx = 0; at.forEach((v, i) => { if (t >= v - 0.02) idx = i; });
  const ch = chunks[idx]; const k = interpolate(t, [at[idx], at[idx] + 0.08], [0.85, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const txt = ch.map((x) => x.w).join(' ');
  const bw = Z.capX1 - Z.x0; const size = Math.max(52, Math.min(84, Math.floor(bw / Math.max(1, txt.length * 0.56))));
  const out = interpolate(t, [cap.at + cap.dur - 0.06, cap.at + cap.dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: Z.x0, width: bw, top: Z.capY0, height: Z.capY1 - Z.capY0, display: 'flex', flexWrap: 'wrap',
      justifyContent: 'center', alignContent: 'center', gap: '0 16px', fontFamily: FONT, fontSize: size, fontWeight: 900, lineHeight: 1.1,
      opacity: out, transform: `scale(${k})`, transformOrigin: '50% 50%'}}>
      {ch.map((o, i) => (
        o.k
          // kata kunci: kotak berwarna di belakang teks (pola referensi viral 10 Des 2026)
          ? <span key={i} style={{color: accent === C.merah ? '#FFFFFF' : '#0A0E14', background: accent, padding: '0 14px', borderRadius: 12, boxShadow: '0 6px 18px rgba(0,0,0,0.45)'}}>{o.w}</span>
          : <span key={i} style={{color: C.text, textShadow: '0 0 2px #000, 0 3px 0 #000, 0 6px 18px rgba(0,0,0,0.8)',
            WebkitTextStroke: '2px rgba(0,0,0,0.55)', paintOrder: 'stroke fill'}}>{o.w}</span>
      ))}
    </div>
  );
};

export const XFADE = 0.25;
export const SceneShell: React.FC<{dur: number; last?: boolean; first?: boolean; children: React.ReactNode}> = ({dur, last = false, first = false, children}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const end = dur * fps, x = XFADE * fps;
  const inK = first ? 1 : interpolate(f, [0, x], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const outK = last ? interpolate(f, [end - 12, end], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
    : interpolate(f, [end, end + x], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const zoom = interpolate(f, [0, end + x], [1.0, 1.025]);
  return (
    <AbsoluteFill style={{opacity: inK * outK, transform: `translateY(${(1 - inK) * 24}px) scale(${zoom})`, transformOrigin: '50% 35%'}}>
      {children}
    </AbsoluteFill>
  );
};

export const fmtAngka = (v: number, fmt: string, dec = 0) => {
  const s = v.toLocaleString('id-ID', {minimumFractionDigits: dec, maximumFractionDigits: dec});
  return fmt === 'rp' ? 'Rp' + s : fmt === 'pct' ? s + '%' : s;
};
