// Panggung 2D (pemilik 24 Des 2026 01:21): "gaboleh background polos", "nampilin data jangan pakai template itu terus", tanpa 3D dulu.
// Latar 2D bergerak (7 tema x 3 palet), ikon berwarna yang MEMPERAGAKAN tiap kalimat (17 gerak), dan banyak bentuk penyajian data.
// Pilihan tema, bentuk, ikon, dan gerak datang dari pipeline/panggung.py. Ikon: Fluent Emoji Flat (Microsoft, MIT).
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile} from 'remotion';
import {Cap, FONT, H, VW, W, Z, fit, prog, revealAt, springAt} from './kit';

export type Aksi = {g: string; a: string; b?: string | null};
export type PAdegan = {aksi: Aksi[]; bentuk: string; ikon?: string[]};
export type PSpec = {tema: string; palet: number; ikon: Record<string, string>; adegan: PAdegan[]};

type Tema = {bg: string[]; ink: string; sub: string; kartu: string; tepi: string; bayang: string; ak: string[]; tebal: number};
const G = (bg: string[], ak: string[], gaya: 'pop' | 'lembut' | 'kertas'): Tema => gaya === 'kertas'
  ? {bg, ak, ink: '#1B1B1F', sub: '#3A3833', kartu: '#FFFDF6', tepi: '#1B1B1F', bayang: '7px 9px 0 rgba(27,27,31,0.85)', tebal: 4}
  : gaya === 'pop' ? {bg, ak, ink: '#FFFFFF', sub: 'rgba(255,255,255,0.86)', kartu: 'rgba(12,12,26,0.88)', tepi: '#0B0B16', bayang: '8px 10px 0 rgba(5,5,14,0.75)', tebal: 5}
  : {bg, ak, ink: '#FFFFFF', sub: 'rgba(255,255,255,0.80)', kartu: 'rgba(8,14,30,0.80)', tepi: 'rgba(255,255,255,0.22)', bayang: '0 18px 44px rgba(0,0,0,0.42)', tebal: 2};
export const TEMA: Record<string, Tema[]> = {
  sinar: [G(['#5B21B6', '#7C3AED', '#4C1D95'], ['#FDE047', '#22D3EE', '#FB7185'], 'pop'), G(['#B4232A', '#D9363E', '#8F1820'], ['#FDE047', '#7DD3FC', '#BBF7D0'], 'pop'),
    G(['#0F766E', '#149488', '#0B5A54'], ['#FDE047', '#FDBA74', '#F9A8D4'], 'pop')],
  kertas: [G(['#F6EFDC', '#E9DFC4', '#D8CBA6'], ['#E4572E', '#2E86AB', '#F2A541'], 'kertas'), G(['#E6F0EA', '#CFE3D7', '#B4D0C0'], ['#D1495B', '#2A6F97', '#EDAE49'], 'kertas'),
    G(['#F9E7E1', '#F1D2C8', '#E3B9AC'], ['#3D5A80', '#EE6C4D', '#5B8E7D'], 'kertas')],
  pita: [G(['#1D3FBB', '#2F57E6', '#142E8C'], ['#FACC15', '#4ADE80', '#F472B6'], 'pop'), G(['#C2410C', '#EA580C', '#8F2F08'], ['#FEF08A', '#67E8F9', '#C4B5FD'], 'pop'),
    G(['#166534', '#1E8A47', '#0F4A26'], ['#FDE047', '#FCA5A5', '#93C5FD'], 'pop')],
  gelombang: [G(['#0B2A4A', '#125B8C', '#1E88B5'], ['#5EEAD4', '#FDE68A', '#FCA5A5'], 'lembut'), G(['#3B0F3F', '#7A1F5C', '#C2416B'], ['#FDE68A', '#A5F3FC', '#D9F99D'], 'lembut'),
    G(['#12302A', '#1F6B52', '#4FA36C'], ['#FEF08A', '#BAE6FD', '#FDBA74'], 'lembut')],
  bauhaus: [G(['#22223B', '#3A3A63', '#17172B'], ['#FFE066', '#F25F5C', '#70C1B3'], 'pop'), G(['#7A1E3A', '#9C2C50', '#571227'], ['#F6BD60', '#84D2C5', '#F7EDE2'], 'pop'),
    G(['#17455C', '#236480', '#0E2F40'], ['#FF9F1C', '#FFD6A5', '#80ED99'], 'pop')],
  kontur: [G(['#10261F', '#1B4236', '#2A6B55'], ['#A3E635', '#FDBA74', '#7DD3FC'], 'lembut'), G(['#2B1B12', '#5A3420', '#8A5530'], ['#FCD34D', '#86EFAC', '#93C5FD'], 'lembut'),
    G(['#1A1A40', '#2D2D73', '#4B4BB0'], ['#F9A8D4', '#FDE047', '#6EE7B7'], 'lembut')],
  kolase: [G(['#FFD166', '#F4A340', '#EF6F6C'], ['#1D7874', '#C8102E', '#26547C'], 'kertas'), G(['#A8DADC', '#73B9C4', '#457B9D'], ['#E63946', '#F4A261', '#2A9D8F'], 'kertas'),
    G(['#CDB4DB', '#B08FC7', '#FFAFCC'], ['#386641', '#BC4749', '#3A506B'], 'kertas')],
};
const temaDari = (s: PSpec): Tema => { const L = TEMA[s.tema] ?? TEMA.sinar; return L[s.palet % L.length]; };
const WARNA: Record<string, string> = {hijau: '#16B36A', merah: '#F04438', biru: '#2E90FA', emas: '#F79009', abu: '#8A94A6'};
const wr = (w?: string) => WARNA[w ?? 'biru'] ?? WARNA.biru;
const acak = (n: number) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const terang = (h: string) => { const n = parseInt(h.slice(1), 16); return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) > 140; };
const J = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

export const Ikon: React.FC<{svg?: string; s: number; st?: React.CSSProperties}> = ({svg, s, st}) => svg ? (
  <svg viewBox="0 0 32 32" width={s} height={s} style={{display: 'block', overflow: 'visible', ...st}} dangerouslySetInnerHTML={{__html: svg}} />) : null;

// =================================================================== latar
export const PanggungLatar: React.FC<{v: PSpec; t: number; idx: number; mulai: number}> = ({v, t, idx, mulai}) => {
  const T = temaDari(v); const [a, b, c] = T.bg; const tl = t - mulai; const pakai = Object.values(v.ikon);
  const ak = T.ak[idx % T.ak.length]; const w = prog(tl, 0, 0.6);
  let isi: React.ReactNode = null;
  if (v.tema === 'sinar') {
    isi = (<svg width={W} height={H} style={{position: 'absolute'}}>
      <g transform={`translate(${W / 2} 560) rotate(${t * 7 + idx * 25 * w})`}>
        {Array.from({length: 14}, (_, i) => <path key={i} d="M0 0 L -190 -1900 L 190 -1900 Z" fill={i % 2 ? b : a} transform={`rotate(${(360 / 14) * i})`} />)}
      </g>
      {Array.from({length: 19 * 11}, (_, i) => { const x = (i % 19) * 60 + ((Math.floor(i / 19) % 2) * 30), y = 1330 + Math.floor(i / 19) * 58;
        return <circle key={i} cx={x} cy={y} r={4 + (y - 1300) / 34 + 3 * Math.sin(t * 2 + x / 130)} fill={c} />; })}
      <circle cx={W / 2} cy={560} r={330 + 14 * Math.sin(t * 2.2)} fill={ak} opacity={0.18} />
    </svg>);
  } else if (v.tema === 'kertas') {
    isi = (<svg width={W} height={H} style={{position: 'absolute'}}>
      {Array.from({length: 34}, (_, i) => <line key={i} x1={0} x2={W} y1={i * 60 + 24} y2={i * 60 + 24} stroke={T.bg[2]} strokeWidth={2} opacity={0.7} />)}
      <line x1={86} x2={86} y1={0} y2={H} stroke={T.ak[0]} strokeWidth={3} opacity={0.55} />
      {/* coretan pulpen yang digambar ulang tiap adegan */}
      <path d={idx % 3 === 0 ? 'M120 1500 q 120 -120 240 0 t 240 0 t 240 0' : idx % 3 === 1 ? 'M160 1620 c 200 -260 520 -220 560 -40 c 30 150 -260 190 -330 60 c -60 -120 180 -260 480 -200' : 'M140 1660 l 170 -150 l 130 90 l 190 -230 l 120 80 l 170 -190'}
        fill="none" stroke={ak} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={2600} strokeDashoffset={2600 * (1 - prog(tl, 0.2, 2.6, Easing.inOut(Easing.quad)))} opacity={0.8} />
      <circle cx={930} cy={190} r={95} fill="none" stroke={ak} strokeWidth={10} strokeDasharray={620} strokeDashoffset={620 * (1 - prog(tl, 0.1, 1.2))} opacity={0.5} />
    </svg>);
  } else if (v.tema === 'pita') {
    // pita miring berisi ikon topik ini sendiri: pola latar ikut isi naskah
    isi = (<div style={{position: 'absolute', left: -500, top: -300, width: 2100, height: 2600, transform: 'rotate(-14deg)'}}>
      {Array.from({length: 11}, (_, r) => {
        const x = ((t * (r % 2 ? 46 : -46) + r * 97) % 210) - 210;
        return (<div key={r} style={{position: 'absolute', left: 0, top: r * 236, width: 2100, height: 236, background: r % 2 ? b : a, overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: x, top: 58, display: 'flex', gap: 90, opacity: 0.26}}>
            {Array.from({length: 13}, (_, i) => <Ikon key={i} svg={pakai[(r * 3 + i) % Math.max(1, pakai.length)]} s={120} st={{transform: `rotate(${10 * Math.sin(t * 1.6 + i + r)}deg)`}} />)}
          </div></div>);
      })}</div>);
  } else if (v.tema === 'gelombang') {
    const gel = (y: number, amp: number, k: number, sp: number) => { let d = `M0 ${H} L0 ${y}`; for (let x = 0; x <= W; x += 40) d += ` L${x} ${y + amp * Math.sin(x / k + t * sp + idx) + amp * 0.4 * Math.sin(x / (k * 0.43) - t * sp * 1.3)}`; return d + ` L${W} ${H} Z`; };
    isi = (<svg width={W} height={H} style={{position: 'absolute'}}>
      <circle cx={820 - 90 * Math.sin(t * 0.2)} cy={330} r={210} fill={ak} opacity={0.32} />
      <path d={gel(760, 60, 260, 0.7)} fill={b} opacity={0.65} /><path d={gel(1080, 54, 200, -0.9)} fill={c} opacity={0.5} />
      <path d={gel(1380, 46, 170, 1.1)} fill={a} opacity={0.8} /><path d={gel(1640, 40, 210, -1.2)} fill={ak} opacity={0.35} />
      {Array.from({length: 16}, (_, i) => { const y = H - ((t * (60 + 50 * acak(i)) + acak(i + 5) * H) % H); return <circle key={i} cx={acak(i + 9) * W + 20 * Math.sin(t + i)} cy={y} r={6 + 14 * acak(i + 2)} fill="none" stroke="#FFF" strokeWidth={3} opacity={0.22} />; })}
    </svg>);
  } else if (v.tema === 'bauhaus') {
    const S = 270; isi = (<svg width={W} height={H} style={{position: 'absolute'}}>
      {Array.from({length: 4 * 8}, (_, i) => {
        const x = (i % 4) * S, y = Math.floor(i / 4) * S - 90; const j = Math.floor(acak(i * 3 + 1) * 5); const fl = Math.floor(acak(i + idx * 13) * 4) * 90; const lama = Math.floor(acak(i + Math.max(0, idx - 1) * 13) * 4) * 90;
        const rot = lama + (fl - lama) * prog(tl, 0.02 * i, 0.02 * i + 0.6, Easing.inOut(Easing.cubic)); const f = [T.bg[1], T.ak[0], T.ak[1], T.ak[2], T.bg[2]][Math.floor(acak(i * 7 + 2) * 5)];
        return (<g key={i} transform={`translate(${x + S / 2} ${y + S / 2}) rotate(${rot})`} opacity={y > 170 && y < 1290 ? 0.30 : 0.62}>
          {j === 0 ? <path d={`M${-S / 2} ${-S / 2} A ${S} ${S} 0 0 1 ${S / 2} ${S / 2} L ${-S / 2} ${S / 2} Z`} fill={f} /> : j === 1 ? <circle r={S * 0.36} fill={f} />
            : j === 2 ? <path d={`M${-S / 2} ${S / 2} L ${S / 2} ${S / 2} L ${S / 2} ${-S / 2} Z`} fill={f} /> : j === 3 ? <rect x={-S / 2} y={-S / 6} width={S} height={S / 3} fill={f} /> : <circle r={S * 0.27} fill="none" stroke={f} strokeWidth={34} />}
        </g>);
      })}</svg>);
  } else if (v.tema === 'kontur') {
    isi = (<svg width={W} height={H} style={{position: 'absolute'}}>
      {[[250, 420], [880, 1180], [240, 1720]].map(([cx, cy], q) => Array.from({length: 11}, (_, r) => {
        let d = ''; for (let k = 0; k <= 48; k++) { const an = (k / 48) * Math.PI * 2; const R0 = 40 + r * 58 + 24 * Math.sin(an * 3 + q + t * 0.35 + r * 0.25) + 18 * Math.cos(an * 2 - t * 0.25 + idx); d += `${k ? 'L' : 'M'}${cx + R0 * Math.cos(an)} ${cy + R0 * 0.82 * Math.sin(an)} `; }
        return <path key={`${q}-${r}`} d={d + 'Z'} fill="none" stroke={r % 5 === 0 ? ak : T.bg[2]} strokeWidth={r % 5 === 0 ? 5 : 3} opacity={r % 5 === 0 ? 0.55 : 0.7} />;
      }))}</svg>);
  } else {
    // kolase: sobekan kertas berlapis yang bergeser tiap adegan
    const sobek = (y: number, h: number, s: number, dx: number) => { let d = `M-80 ${y}`; for (let x = -80; x <= W + 80; x += 36) d += ` L${x} ${y + 26 * acak(x * s + s) + 30 * Math.sin((x + dx) / 210)}`; return d + ` L${W + 80} ${y + h} L-80 ${y + h} Z`; };
    isi = (<svg width={W} height={H} style={{position: 'absolute'}}>
      {[[260, 700, 3, 1], [880, 700, 5, 2], [1400, 700, 7, 0]].map(([y, h, s, k], i) => { const dy = (1 - w) * 60 * (i + 1) * (idx % 2 ? 1 : -1);
        return (<g key={i} transform={`translate(${12 * Math.sin(t * 0.5 + i)} ${dy})`}><path d={sobek(y - 12, h, s, 0)} fill="#FFFFFF" opacity={0.92} /><path d={sobek(y + 6, h, s, 40)} fill={[b, T.ak[(idx + i) % 3], c][k]} /><path d={sobek(y + 6, h, s, 40)} fill="#FFF7EA" opacity={k === 1 ? 0.5 : 0.18} /></g>); })}
      {Array.from({length: 130}, (_, i) => <circle key={i} cx={(i % 13) * 34 + 640} cy={Math.floor(i / 13) * 34 + 40} r={3 + 7 * (1 - Math.floor(i / 13) / 10)} fill={T.ink} opacity={0.16} />)}
    </svg>);
  }
  // sapuan warna saat ganti adegan
  const sp = idx > 0 ? interpolate(tl, [-0.02, 0.42], [-1.25, 1.25], {...J, easing: Easing.inOut(Easing.cubic)}) : 2;
  return (<AbsoluteFill style={{background: `linear-gradient(180deg, ${a}, ${b})`, overflow: 'hidden'}}>
    {isi}
    <Img src={staticFile('grain.png')} style={{position: 'absolute', width: W, height: H, opacity: T.ink === '#FFFFFF' ? 0.4 : 0.22}} />
    {T.ink === '#FFFFFF' && <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.18), rgba(0,0,0,0) 25%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.35))'}} />}
    {Math.abs(sp) < 1.2 && <div style={{position: 'absolute', left: sp * W * 1.1 - 200, top: -200, width: W + 400, height: H + 400, background: ak, transform: `skewX(${idx % 2 ? -14 : 14}deg)`, opacity: 0.9}} />}
  </AbsoluteFill>);
};

// =================================================================== lakon ikon: memperagakan kalimat
const Lakon: React.FC<{x: Aksi; v: PSpec; t: number; dur: number; w: number; h: number; s: number}> = ({x, v, t, dur, w, h, s}) => {
  const A = v.ikon[x.a], B = v.ikon[x.b ?? ''] ?? A; const k = interpolate(t, [0, 0.4], [0, 1], {...J, easing: Easing.out(Easing.back(1.8))});
  const napas = 1 + 0.025 * Math.sin(t * 3.2); const cx = w / 2, cy = h / 2; const lantai = h - s;
  const T = (svg: string | undefined, px: number, py: number, sz = s, tr = '', op = 1, key?: string | number, ex: React.CSSProperties = {}) => (
    <div key={key} style={{position: 'absolute', left: px - sz / 2, top: py - sz / 2, width: sz, height: sz, transform: tr, opacity: op, filter: 'drop-shadow(0 10px 10px rgba(0,0,0,0.28))', ...ex}}><Ikon svg={svg} s={sz} /></div>);
  const L = Math.max(1.2, dur);
  switch (x.g) {
    case 'jatuh': { const p = interpolate(t, [0, 0.85], [0, 1], {...J, easing: Easing.bounce}); const g = t > 0.85 ? 6 * Math.sin((t - 0.85) * 9) * Math.exp(-(t - 0.85) * 1.6) : 0;
      return <>{T(A, cx, -s + (lantai + s / 2 + s) * p, s, `rotate(${-24 * (1 - p) + g}deg)`)}{t > 0.3 && Array.from({length: 6}, (_, i) => { const q = prog(t, 0.32, 0.95); return <div key={i} style={{position: 'absolute', left: cx + (i - 2.5) * 46 * (0.6 + q), top: h - 14 - 60 * Math.sin(q * Math.PI) * acak(i + 1), width: 14, height: 14, borderRadius: 7, background: '#FFF', opacity: 0.85 * (1 - q)}} />; })}</>; }
    case 'terbang': return <>{Array.from({length: 5}, (_, i) => { const u = ((t * 0.55 + i * 0.21) % 1.05); const mulai = t > i * 0.18; return mulai ? T(A, cx - w * 0.3 + w * 0.72 * u, h * 0.84 - h * 0.66 * u - 18 * Math.sin(u * 9 + i), s * (0.72 - 0.25 * u), `rotate(${14 * Math.sin(t * 7 + i)}deg)`, interpolate(u, [0, 0.12, 0.85, 1], [0, 1, 1, 0], J), i) : null; })}</>;
    case 'pecah': { const p = prog(t, 0.55, 0.95); const gt = t < 0.55 ? 5 * Math.sin(t * 60) : 0; return <>
      {T(A, cx - 74 * p + gt, cy + 26 * p, s, `rotate(${-20 * p}deg) scale(${k})`, 1, 'l', {clipPath: 'polygon(-20% -20%, 52% -20%, 42% 28%, 56% 50%, 43% 74%, 50% 120%, -20% 120%)'})}
      {T(A, cx + 74 * p + gt, cy + 26 * p, s, `rotate(${20 * p}deg) scale(${k})`, 1, 'r', {clipPath: 'polygon(52% -20%, 120% -20%, 120% 120%, 50% 120%, 43% 74%, 56% 50%, 42% 28%)'})}
      {p > 0 && Array.from({length: 9}, (_, i) => <div key={i} style={{position: 'absolute', left: cx + Math.cos(i * 0.7) * 190 * p, top: cy + Math.sin(i * 0.7) * 130 * p + 90 * p * p, width: 18, height: 18, background: ['#F04438', '#FDE047', '#FFF'][i % 3], transform: `rotate(${t * 300 + i * 40}deg)`, opacity: 1 - 0.8 * p}} />)}</>; }
    case 'tumbuh': { const p = prog(t, 0.2, Math.min(L * 0.7, 1.6)); return T(A, cx, h - s * (0.35 + 0.75 * p) / 2 - 6, s, `scale(${(0.45 + 0.75 * p) * napas})`); }
    case 'susut': { const p = prog(t, 0.35, Math.min(L * 0.75, 1.8), Easing.inOut(Easing.cubic)); return <>{T(A, cx, cy, s, `scale(${1.1 * k})`, 0.22, 'j')}{T(A, cx, cy + s * 0.2 * p, s, `scale(${(1.1 - 0.62 * p) * k})`)}</>; }
    case 'goyang': return T(A, cx, cy, s * 1.05, `rotate(${10 * Math.sin(t * 16) * (0.35 + 0.65 * Math.exp(-((t % 1.6)) * 2.2))}deg) scale(${k})`);
    case 'putar': { const c = Math.cos(t * 4.2); return T(A, cx, cy - 16 * Math.abs(Math.sin(t * 2.1)), s * 1.05, `scale(${k}) scaleX(${Math.abs(c) < 0.12 ? 0.12 : c})`); }
    case 'bocor': return <>{Array.from({length: 7}, (_, i) => { const u = ((t * 0.8 + i / 7) % 1); return t > 0.35 ? T(B, cx + (acak(i + 3) - 0.5) * 150, cy + s * 0.25 + (h * 0.62) * u * u, s * 0.3, `rotate(${200 * u + i * 40}deg)`, interpolate(u, [0, 0.1, 0.8, 1], [0, 1, 1, 0], J), i) : null; })}{T(A, cx, cy - s * 0.14, s * 0.95, `rotate(${-12 + 5 * Math.sin(t * 5)}deg) scale(${k})`)}</>;
    case 'hujan': return <>{Array.from({length: 13}, (_, i) => { const u = ((t * (0.42 + 0.25 * acak(i)) + acak(i + 20)) % 1); return T(i % 3 ? A : B, 40 + acak(i + 7) * (w - 80), 30 + (h - 40) * u, s * (0.28 + 0.2 * acak(i + 2)), `rotate(${t * 60 * (i % 2 ? 1 : -1) + i * 50}deg)`, interpolate(u, [0, 0.08, 0.86, 1], [0, 1, 1, 0], J) * k, i); })}</>;
    case 'kejar': { const u = prog(t, 0, L, Easing.linear); const y = lantai + s * 0.55; const lp = (f: number) => -18 * Math.abs(Math.sin(t * f)); return <>{T(B, w * (0.38 + 0.54 * u), y + lp(9), s * 0.72, `rotate(${6 * Math.sin(t * 11)}deg)`, k, 'b')}{T(A, w * (0.06 + 0.62 * u * u + 0.1 * u), y + lp(7), s * 0.86, `rotate(${5 * Math.sin(t * 9)}deg)`, k, 'a')}</>; }
    case 'timbang': { s = Math.min(s, h * 0.72); const m = interpolate(t, [0.6, 1.15], [0, 1], {...J, easing: Easing.out(Easing.back(2))}); const r = 10 * m; const y0 = h * 0.74, lb = Math.min(230, w * 0.36); const rad = (r * Math.PI) / 180;
      return <><svg width={w} height={h} style={{position: 'absolute'}}><path d={`M${cx} ${y0} l-52 ${h - y0} l104 0 z`} fill="#FFF" stroke="#0B0B16" strokeWidth={6} strokeLinejoin="round" /><line x1={cx - lb * Math.cos(rad)} y1={y0 - lb * Math.sin(rad)} x2={cx + lb * Math.cos(rad)} y2={y0 + lb * Math.sin(rad)} stroke="#0B0B16" strokeWidth={24} strokeLinecap="round" /><line x1={cx - lb * Math.cos(rad)} y1={y0 - lb * Math.sin(rad)} x2={cx + lb * Math.cos(rad)} y2={y0 + lb * Math.sin(rad)} stroke="#FDE047" strokeWidth={13} strokeLinecap="round" /></svg>
        {T(A, cx - lb * 0.86, y0 - lb * 0.86 * Math.sin(rad) - s * 0.36, s * 0.66, `rotate(${r}deg)`, k, 'a')}{t > 0.4 && T(B, cx + lb * 0.86, y0 + lb * 0.86 * Math.sin(rad) - s * 0.46 - 160 * (1 - prog(t, 0.4, 0.62, Easing.in(Easing.quad))), s * 0.86, `rotate(${r}deg)`, 1, 'b')}</>; }
    case 'tukar': { const p = prog(t, Math.min(L * 0.42, 1.1), Math.min(L * 0.42, 1.1) + 0.45, Easing.inOut(Easing.cubic)); const q = p < 0.5; return T(q ? A : B, cx, cy, s * 1.08, `scale(${k * napas}) scaleX(${Math.max(0.05, Math.abs(1 - 2 * p))}) rotate(${q ? 0 : 6 * Math.sin(t * 4)}deg)`); }
    case 'tumpuk': s = h * 0.62; return <>{Array.from({length: 5}, (_, i) => { const a = 0.12 + i * Math.min(0.24, L / 8); const p = interpolate(t, [a, a + 0.3], [0, 1], {...J, easing: Easing.out(Easing.back(1.4))}); return t > a ? T(A, cx + (i % 2 ? 9 : -9), h - s * 0.34 - i * s * 0.2 - 60 * (1 - p), s * 0.68, `rotate(${(i % 2 ? 4 : -4)}deg)`, 1, i) : null; })}</>;
    case 'dorong': { const p = prog(t, 0.3, Math.min(L, 2.2), Easing.inOut(Easing.quad)); const y = lantai + s * 0.52; return <>{T(B, w * (0.52 + 0.4 * p), y + (p > 0.85 ? (p - 0.85) * 500 : 0), s * 0.8, `rotate(${70 * Math.max(0, p - 0.7) * 3}deg)`, k, 'b')}{T(A, w * (0.24 + 0.42 * p), y - 8 * Math.abs(Math.sin(t * 10)), s * 0.86, 'rotate(9deg)', k, 'a')}</>; }
    case 'bagi': { const p = interpolate(t, [0.45, 1.1], [0, 1], {...J, easing: Easing.out(Easing.back(1.3))}); return <>{Array.from({length: 5}, (_, i) => { const an = Math.PI * (1.08 + 0.21 * i) ; return p > 0 ? T(B, cx + Math.cos(an) * w * 0.4 * p, cy + 40 + Math.sin(an) * h * 0.3 * p, s * 0.36, `rotate(${8 * Math.sin(t * 4 + i)}deg)`, Math.min(1, p * 2), i) : null; })}{T(A, cx, h - s * 0.42, s * (0.95 - 0.2 * p), `scale(${k * napas})`)}</>; }
    case 'masuk': return <>{Array.from({length: 6}, (_, i) => { const u = ((t * 0.7 + i / 6) % 1); const an = Math.PI * (1.05 + 0.18 * i); return T(B, cx + Math.cos(an) * w * 0.44 * (1 - u), cy + Math.sin(an) * h * 0.36 * (1 - u) + s * 0.1 * u, s * 0.34 * (1 - 0.5 * u), `rotate(${u * 180}deg)`, interpolate(u, [0, 0.12, 0.85, 1], [0, 1, 1, 0], J), i); })}{T(A, cx, h - s * 0.46, s * 0.92, `scale(${k * (1 + 0.05 * Math.abs(Math.sin(t * 7)))})`)}</>;
    case 'tutup': { const p = interpolate(t, [0.5, 0.95], [0, 1], {...J, easing: Easing.bounce}); return <>{T(A, cx, cy + 10, s, `scale(${k * (1 - 0.06 * p)})`, 1, 'a')}{t > 0.5 && T(B, cx + s * 0.22, cy - 220 * (1 - p) + s * 0.22, s * 0.62, `rotate(${-10 * (1 - p)}deg)`, 1, 'b')}</>; }
    case 'pungut': { // a lewat palang berkali-kali; tiap lewat satu b terpotong dan jatuh ke tumpukan (riset harian 24 Des 2026)
      const per = 0.7, t0 = 0.1, u = t < t0 ? 0 : ((t - t0) % per) / per, c = Math.max(0, Math.min(6, Math.floor((t - t0) / per + 0.5)));
      const yA = h * 0.34, px = w * (0.08 + 0.84 * u), dekat = Math.max(0, 1 - Math.abs(px - cx) / (s * 0.6));
      return <>
        <div style={{position: 'absolute', left: cx - 9, top: yA - s * 0.45, width: 18, height: s * 0.95, borderRadius: 9, background: 'rgba(10,12,24,0.55)', transform: `rotate(${-14 * dekat}deg)`, transformOrigin: '50% 0%'}} />
        {Array.from({length: c}, (_, i) => { const ti = t0 + (i + 0.5) * per; const p = interpolate(t, [ti, ti + 0.32], [0, 1], {...J, easing: Easing.bounce});
          const yi = h - s * 0.22 - i * s * 0.15; return T(B, cx + s * 0.55 * p + (i % 2 ? 16 : -16), yA + (yi - yA) * p, s * 0.34, `rotate(${(i % 2 ? 1 : -1) * (12 + 30 * (1 - p))}deg)`, 1, `p${i}`); })}
        {T(A, px, yA - 10 * Math.abs(Math.sin(t * 9)), s * 0.78, `scale(${k}) rotate(${-6 * dekat}deg)`, interpolate(u, [0, 0.06, 0.94, 1], [0, 1, 1, 0], J), 'a')}
      </>; }
    default: return T(A, cx, cy, s, `scale(${k * napas}) rotate(${4 * Math.sin(t * 2.4)}deg)`);
  }
};

export const Peraga: React.FC<{v: PSpec; a: PAdegan; caps: Cap[]; t: number; dur: number; x: number; y: number; w: number; h: number; s: number}> = ({v, a, caps, t, dur, x, y, w, h, s}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h}}>
    {caps.map((c, i) => {
      const L = a.aksi[Math.min(i, a.aksi.length - 1)]; if (!L) return null; const mul = i === 0 ? 0 : c.at - 0.08, akh = i + 1 < caps.length ? caps[i + 1].at - 0.08 : dur + 1;
      if (t < mul || t > akh + 0.18) return null; const o = interpolate(t, [akh, akh + 0.16], [1, 0], J);
      return <div key={i} style={{position: 'absolute', inset: 0, opacity: o, transform: `scale(${0.85 + 0.15 * o})`}}><Lakon x={L} v={v} t={t - mul} dur={akh - mul} w={w} h={h} s={s} /></div>;
    })}
  </div>);

// =================================================================== penyajian data
type P = {d: any; caps: Cap[]; t: number; fps: number; T: Tema; v: PSpec; a: PAdegan};
const X0 = Z.x0, Y1 = 1040;
const kotak = (T: Tema, ex: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', boxSizing: 'border-box', background: T.kartu, border: `${T.tebal}px solid ${T.tepi}`, borderRadius: 18, boxShadow: T.bayang, fontFamily: FONT, color: T.ink, ...ex});
const Teks: React.FC<{x: number; y: number; w: number; s: number; c: string; b?: number; al?: any; o?: number; children: React.ReactNode; ex?: React.CSSProperties}> = ({x, y, w, s, c, b = 800, al = 'center', o = 1, children, ex}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: al, fontFamily: FONT, fontSize: s, fontWeight: b, color: c, lineHeight: 1.14, opacity: o, fontVariantNumeric: 'tabular-nums', ...ex}}>{children}</div>);
const Pil: React.FC<{y: number; text: string; T: Tema; k?: number}> = ({y, text, T, k = 1}) => (
  <div style={{position: 'absolute', left: X0, width: VW, top: y, display: 'flex', justifyContent: 'center'}}><div style={{fontFamily: FONT, fontWeight: 900, fontSize: fit(text, VW - 80, 38, 28, 0.6), color: terang(T.ak[1]) ? '#14141C' : '#FFFFFF', background: T.ak[1], padding: '10px 26px', borderRadius: 12, transform: `rotate(-1.5deg) scale(${k})`, border: `${T.tebal > 2 ? 4 : 0}px solid ${T.tepi}`, whiteSpace: 'nowrap'}}>{text}</div></div>);

const barisData = (d: any) => (d.rows ?? []).filter((r: any) => r && r.teks != null) as any[];
const BENTUK_ANGKA: Record<string, React.FC<P>> = {
  tegak: ({d, caps, t, fps, T, v, a}) => { const R = barisData(d), n = R.length, max = Math.max(...R.map((r) => r.nilai), 1); const cw = VW / n, bw = Math.min(190, cw - 34), dasar = 960, tm = 260;
    return <>{<div style={{position: 'absolute', left: X0, width: VW, top: dasar, height: 8, borderRadius: 4, background: T.ink, opacity: 0.85}} />}{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta, fps, {damping: 11}); const hh = Math.max(16, (tm * r.nilai) / max) * k; const cx = X0 + cw * (i + 0.5); const ik = v.ikon[a.ikon?.[i] ?? ''];
      return <React.Fragment key={i}><div style={{position: 'absolute', left: cx - bw / 2, top: dasar - hh, width: bw, height: hh, background: wr(r.warna), borderRadius: '14px 14px 0 0', border: `${T.tebal}px solid ${T.tepi}`, borderBottom: 'none', boxSizing: 'border-box'}} />
        {ik && <div style={{position: 'absolute', left: cx - 34, top: dasar - Math.min(hh - 8, 82), opacity: hh > 90 ? 1 : 0}}><Ikon svg={ik} s={68} /></div>}
        <Teks x={cx - cw / 2} y={dasar - hh - 58} w={cw} s={fit(r.teks, cw - 8, 48, 28, 0.6)} c={T.ink} b={900} ex={{textShadow: T.ink === '#FFFFFF' ? '0 3px 8px rgba(0,0,0,0.5)' : undefined}}>{r.teks}</Teks><Teks x={cx - cw / 2 + 4} y={dasar + 18} w={cw - 8} s={fit(r.label, (cw - 8) * 1.8, 32, 26, 0.56)} c={T.sub}>{r.label}</Teks></React.Fragment>; })}</>; },
  lingkar: ({d, caps, t, fps, T}) => { const R = barisData(d), n = R.length, max = Math.max(...R.map((r) => r.nilai), 1); const cw = VW / n; const rm = Math.min(cw / 2 - 10, 165);
    return <>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta, fps, {damping: 9}); const rr = Math.max(44, rm * Math.sqrt(r.nilai / max)); const cx = X0 + cw * (i + 0.5), cy = 740 + 8 * Math.sin(t * 1.8 + i); const dalam = rr > 92;
      return <React.Fragment key={i}><div style={{position: 'absolute', left: cx - rr, top: cy - rr, width: rr * 2, height: rr * 2, borderRadius: rr, background: wr(r.warna), border: `${T.tebal + 2}px solid ${T.tepi}`, boxSizing: 'border-box', transform: `scale(${k})`, boxShadow: T.bayang}} />
        <Teks x={cx - (dalam ? rr : cw / 2)} y={dalam ? cy - 26 : cy - rr - 62} w={dalam ? rr * 2 : cw} s={fit(r.teks, dalam ? rr * 1.7 : cw - 6, 54, 28, 0.6)} c={dalam ? '#FFF' : T.ink} b={900} o={k}>{r.teks}</Teks><Teks x={cx - cw / 2 + 4} y={966} w={cw - 8} s={fit(r.label, (cw - 8) * 1.8, 34, 27, 0.56)} c={T.ink} o={k}>{r.label}</Teks></React.Fragment>; })}</>; },
  tumpukan: ({d, caps, t, T, v, a}) => { const R = barisData(d), n = R.length, max = Math.max(...R.map((r) => r.nilai), 1); const cw = VW / n; const bw = Math.min(210, cw - 30);
    return <>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const m = Math.max(1, Math.round((r.nilai / max) * 12)); const cx = X0 + cw * (i + 0.5); const tampil = Math.min(m, Math.floor((t - ta) / 0.06) + 1); const ik = v.ikon[a.ikon?.[i] ?? ''];
      return <React.Fragment key={i}>{Array.from({length: tampil}, (_, j) => { const p = interpolate(t - ta - j * 0.06, [0, 0.16], [0, 1], J); return <div key={j} style={{position: 'absolute', left: cx - bw / 2 + (j % 2 ? 5 : -5), top: 926 - j * 23 - 70 * (1 - p), width: bw, height: 30, borderRadius: 8, background: wr(r.warna), border: `4px solid ${T.tebal > 2 ? T.tepi : 'rgba(0,0,0,0.45)'}`, boxSizing: 'border-box'}}><div style={{position: 'absolute', left: '42%', top: 3, width: '16%', height: 16, borderRadius: 8, background: 'rgba(255,255,255,0.65)'}} /></div>; })}
        <Teks x={cx - cw / 2} y={868 - m * 23} w={cw} s={fit(r.teks, cw - 8, 48, 28, 0.6)} c={T.ink} b={900} o={prog(t, ta + m * 0.05, ta + m * 0.05 + 0.2)} ex={{textShadow: T.ink === '#FFFFFF' ? '0 3px 8px rgba(0,0,0,0.5)' : undefined}}>{r.teks}</Teks><Teks x={cx - cw / 2 + 4} y={970} w={cw - 8} s={fit(r.label, (cw - 8) * 1.8, 32, 26, 0.56)} c={T.ink}>{r.label}</Teks>{ik && n < 4 && <div style={{position: 'absolute', left: cx + bw / 2 - 34, top: 880}}><Ikon svg={ik} s={62} /></div>}</React.Fragment>; })}</>; },
  tabung: ({d, caps, t, fps, T}) => { const R = barisData(d), n = R.length, max = Math.max(...R.map((r) => r.nilai), 1); const cw = VW / n, bw = Math.min(200, cw - 40), hh = 330, y0 = 600;
    return <>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta, fps); const q = prog(t, ta + 0.2, ta + 1.2, Easing.out(Easing.back(1.2))) * (r.nilai / max) * 0.9; const cx = X0 + cw * (i + 0.5); const ly = hh * (1 - q);
      let g = `M0 ${hh}`; for (let x = 0; x <= bw; x += 10) g += ` L${x} ${ly + 7 * Math.sin(x / 22 + t * 4 + i)}`; g += ` L${bw} ${hh} Z`;
      return <React.Fragment key={i}><div style={{position: 'absolute', left: cx - bw / 2, top: y0, width: bw, height: hh, borderRadius: '14px 14px 44px 44px', overflow: 'hidden', background: 'rgba(255,255,255,0.22)', border: `7px solid ${T.ink}`, borderTop: 'none', boxSizing: 'border-box', opacity: k}}><svg width={bw} height={hh}><path d={g} fill={wr(r.warna)} />{Array.from({length: 5}, (_, j) => { const u = (t * 0.5 + j / 5) % 1; return <circle key={j} cx={bw * (0.2 + 0.6 * acak(i * 7 + j))} cy={hh - (hh - ly) * u} r={7} fill="#FFF" opacity={0.4 * (1 - u)} />; })}</svg></div>
        <Teks x={cx - cw / 2} y={y0 - 62} w={cw} s={fit(r.teks, cw - 8, 48, 28, 0.6)} c={T.ink} b={900} o={k}>{r.teks}</Teks><Teks x={cx - cw / 2 + 4} y={y0 + hh + 16} w={cw - 8} s={fit(r.label, (cw - 8) * 1.8, 32, 26, 0.56)} c={T.ink} o={k}>{r.label}</Teks></React.Fragment>; })}</>; },
  jalur: ({d, caps, t, T, v, a}) => { const R = barisData(d), n = R.length; const mn = Math.min(...R.map((r) => r.nilai)), mx = Math.max(...R.map((r) => r.nilai)); const px = (i: number) => X0 + 132 + ((VW - 264) * i) / Math.max(1, n - 1), py = (r: any) => 890 - 220 * ((r.nilai - mn) / Math.max(1e-9, mx - mn));
    const kepala = R.reduce((p, r, i) => (i && t >= revealAt(caps, i, n) ? i - 1 + prog(t, revealAt(caps, i, n), revealAt(caps, i, n) + 0.9, Easing.inOut(Easing.cubic)) : p), 0); const i0 = Math.min(n - 1, Math.floor(kepala)), f = kepala - i0; const hx = px(i0) + (px(Math.min(n - 1, i0 + 1)) - px(i0)) * f, hy = py(R[i0]) + (py(R[Math.min(n - 1, i0 + 1)]) - py(R[i0])) * f;
    const ttk = R.slice(0, i0 + 1).map((r, i) => `${px(i)} ${py(r)}`).concat(f > 0 ? [`${hx} ${hy}`] : []); const naik = i0 + 1 < n && f > 0 ? R[i0 + 1].nilai >= R[i0].nilai : i0 > 0 ? R[i0].nilai >= R[i0 - 1].nilai : true; const ik = v.ikon[a.ikon?.[0] ?? ''] ?? v.ikon[a.aksi[0]?.a ?? ''];
    return <><div style={kotak(T, {left: X0, top: 545, width: VW, height: 490})} /><svg width={W} height={H} style={{position: 'absolute'}}><path d={`M${ttk.join(' L')} L${hx} 950 L${px(0)} 950 Z`} fill={naik ? WARNA.hijau : WARNA.merah} opacity={0.22} /><path d={`M${ttk.join(' L')}`} fill="none" stroke={naik ? WARNA.hijau : WARNA.merah} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" /></svg>
      {R.map((r, i) => (i <= kepala + 0.02 ? <React.Fragment key={i}><div style={{position: 'absolute', left: px(i) - 15, top: py(r) - 15, width: 30, height: 30, borderRadius: 15, background: wr(r.warna), border: `5px solid ${T.ink}`, boxSizing: 'border-box'}} /><Teks x={px(i) - 125} y={i === 0 && n > 1 && R[1].nilai > r.nilai ? py(r) + 22 : py(r) - (i === i0 && f === 0 ? 134 : 80)} w={250} s={fit(r.teks, n > 3 ? 190 : 240, 42, 28, 0.6)} c={T.ink} b={900}>{r.teks}</Teks><Teks x={px(i) - VW / n / 2 + 4} y={966} w={VW / n - 8} s={fit(r.label, VW / n + 20, 30, 24, 0.56)} c={T.sub}>{r.label}</Teks></React.Fragment> : null))}
      <div style={{position: 'absolute', left: hx - 36, top: hy - 74, transform: `rotate(${f > 0 ? (naik ? -14 : 18) : 5 * Math.sin(t * 5)}deg)`}}><Ikon svg={ik} s={72} /></div></>; },
  struk: ({d, caps, t, fps, T}) => { const R = barisData(d), n = R.length; const rh = Math.min(104, 400 / n); const k = R.reduce((p, _, i) => p + prog(t, revealAt(caps, i, n), revealAt(caps, i, n) + 0.4), 0); const hh = 60 + rh * k; const w = 700, x = (W - w) / 2;
    let gg = `M0 0 L${w} 0 L${w} ${hh}`; for (let i = 0; i <= 28; i++) gg += ` L${w - (w / 28) * i} ${hh + (i % 2 ? 16 : 0)}`; 
    return <><div style={{position: 'absolute', left: x - 34, top: 548, width: w + 68, height: 34, borderRadius: 17, background: '#14141C', border: '5px solid #0B0B16', boxSizing: 'border-box'}} /><svg width={w} height={hh + 30} style={{position: 'absolute', left: x, top: 566, overflow: 'visible'}}><path d={gg + ' Z'} fill="#FFFDF5" /></svg>
      {R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const o = prog(t, ta + 0.2, ta + 0.45); const y = 600 + rh * i; const sz = fit(r.label, 330, 36, 27, 0.56); return <React.Fragment key={i}>{r.sorot && <div style={{position: 'absolute', left: x + 24, top: y - 2, width: (w - 48) * o, height: rh - 12, background: '#FDE68A'}} />}<Teks x={x + 40} y={y + rh / 2 - sz * 0.75} w={340} s={sz} c="#2B2B33" al="left" o={o}>{r.label}</Teks><Teks x={x + 360} y={y + rh / 2 - 32} w={w - 400} s={fit(r.teks, w - 410, 50, 30, 0.6)} c={wr(r.warna)} b={900} al="right" o={o} ex={{transform: `scale(${0.8 + 0.2 * springAt(t, ta + 0.2, fps)})`, transformOrigin: '100% 50%'}}>{r.teks}</Teks><div style={{position: 'absolute', left: x + 40, top: y + rh - 8, width: w - 80, borderTop: '4px dotted #C9C2AE', opacity: o}} /></React.Fragment>; })}</>; },
  lomba: ({d, caps, t, T, v, a}) => { const R = barisData(d), n = R.length, max = Math.max(...R.map((r) => r.nilai), 1); const rh = Math.min(158, 480 / n);
    return <>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const p = prog(t, ta + 0.1, ta + 1.1, Easing.inOut(Easing.cubic)); const y = 550 + i * rh; const w = 96 + (VW - 330) * (r.nilai / max) * p; const ik = v.ikon[a.ikon?.[i] ?? ''] ?? v.ikon[a.aksi[Math.min(i, a.aksi.length - 1)]?.a ?? ''];
      return <React.Fragment key={i}><Teks x={X0} y={y} w={VW} s={fit(r.label, VW, 34, 28, 0.56)} c={T.ink} al="left">{r.label}</Teks><div style={{position: 'absolute', left: X0, top: y + 48, width: VW, height: 52, borderRadius: 26, background: T.ink === '#FFFFFF' ? 'rgba(0,0,0,0.30)' : 'rgba(0,0,0,0.10)'}} /><div style={{position: 'absolute', left: X0, top: y + 48, width: w, height: 52, borderRadius: 26, background: wr(r.warna), border: `${T.tebal}px solid ${T.tepi}`, boxSizing: 'border-box'}} />
        <div style={{position: 'absolute', left: X0 + w - 62, top: y + 34 - (p < 1 ? 10 * Math.abs(Math.sin(t * 14)) : 0)}}><Ikon svg={ik} s={82} /></div><Teks x={X0 + w + 30} y={y + 50} w={260} s={fit(r.teks, 215, 44, 28, 0.6)} c={T.ink} b={900} al="left" o={prog(t, ta + 0.8, ta + 1.1)}>{r.teks}</Teks></React.Fragment>; })}</>; },
};

const BENTUK_DAFTAR: Record<string, React.FC<P>> = {
  tempel: ({d, caps, t, fps, T, v, a}) => { const L = d.items ?? [], n = L.length; const c2 = n > 2 ? 2 : n; const cw = VW / c2, ch = n > 2 ? 235 : 330; return <>{L.map((it: any, i: number) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta, fps, {damping: 10}); const akhir = n % 2 && i === n - 1 && n > 2; const x = akhir ? X0 + VW / 4 : X0 + (i % c2) * cw, y = 545 + Math.floor(i / c2) * (ch + 14);
      return <div key={i} style={{position: 'absolute', left: x + 8, top: y, width: cw - 16, height: ch, background: [T.ak[1], '#FFF6D6', T.ak[2], '#E8F7EE'][i % 4], color: '#17171F', transform: `rotate(${[-3, 2.4, 1.8, -2][i % 4]}deg) scale(${1.4 - 0.4 * k})`, opacity: Math.min(1, k * 2), boxShadow: '8px 12px 18px rgba(0,0,0,0.32)', fontFamily: FONT, padding: '18px 20px', boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8, textAlign: 'center'}}><div style={{position: 'absolute', top: -16, left: '38%', width: '24%', height: 32, background: 'rgba(255,255,255,0.65)', transform: 'rotate(-2deg)'}} /><Ikon svg={v.ikon[a.ikon?.[i] ?? '']} s={n > 2 ? 72 : 110} st={{transform: `rotate(${6 * Math.sin(t * 3 + i)}deg)`}} /><div style={{fontSize: fit(it.t, (cw - 60) * 2, 38, 27, 0.6), fontWeight: 900, lineHeight: 1.12}}>{it.t}</div>{it.s && <div style={{fontSize: 27, fontWeight: 600, lineHeight: 1.12}}>{it.s}</div>}</div>; })}</>; },
  tangga: ({d, caps, t, fps, T, v, a}) => { const L = d.items ?? [], n = L.length; const rh = Math.min(158, 490 / n); return <>{L.map((it: any, i: number) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta, fps); const x = X0 + i * Math.min(70, 210 / n); return <React.Fragment key={i}><div style={kotak(T, {left: x, top: 548 + i * rh, width: X0 + VW - x, height: rh - 16, transform: `translateX(${(1 - k) * 300}px)`, opacity: Math.min(1, k * 1.5), display: 'flex', alignItems: 'center', gap: 20, padding: '0 22px'})}><Ikon svg={v.ikon[a.ikon?.[i] ?? '']} s={Math.min(92, rh - 48)} st={{flexShrink: 0, transform: `rotate(${7 * Math.sin(t * 3 + i)}deg)`}} /><div style={{minWidth: 0}}><div style={{fontSize: fit(it.t, (X0 + VW - x - 170) * 1.75, 42, 28, 0.58), fontWeight: 900, lineHeight: 1.1}}>{it.t}</div>{it.s && rh > 120 && <div style={{fontSize: 28, color: T.sub, fontWeight: 600}}>{it.s}</div>}</div></div></React.Fragment>; })}</>; },
  obrolan: ({d, caps, t, fps, T, v, a}) => { const L = d.items ?? [], n = L.length; const rh = Math.min(170, 495 / n); return <>{L.map((it: any, i: number) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta, fps, {damping: 11}); const kn = i % 2 === 1; const w = VW - 130; const y = 545 + i * rh; return <React.Fragment key={i}><div style={{position: 'absolute', left: kn ? X0 + VW - 96 : X0, top: y + rh / 2 - 60, transform: `scale(${k})`}}><Ikon svg={v.ikon[a.ikon?.[i] ?? '']} s={96} /></div><div style={{position: 'absolute', left: kn ? X0 : X0 + 122, top: y, width: w, height: rh - 18, borderRadius: kn ? '34px 34px 8px 34px' : '34px 34px 34px 8px', background: kn ? T.ak[1] : '#FFFFFF', color: '#17171F', fontFamily: FONT, transform: `scale(${k})`, transformOrigin: kn ? '100% 100%' : '0 100%', display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: '0 30px', boxSizing: 'border-box', boxShadow: '0 10px 22px rgba(0,0,0,0.3)'}}><div style={{fontSize: fit(it.t, (w - 60) * 1.8, 42, 28, 0.58), fontWeight: 900, lineHeight: 1.1}}>{it.t}</div>{it.s && rh > 120 && <div style={{fontSize: 28, fontWeight: 600}}>{it.s}</div>}</div></React.Fragment>; })}</>; },
  jalan: ({d, caps, t, fps, T, v, a}) => { const L = d.items ?? [], n = L.length; const rh = Math.min(170, 495 / n); const p = L.reduce((q: number, _: any, i: number) => (t >= revealAt(caps, i, n) ? i + prog(t, revealAt(caps, i, n), revealAt(caps, i, n) + 0.5) - 1 : q), 0); return <><div style={{position: 'absolute', left: X0 + 52, top: 545 + rh / 2, width: 12, height: rh * (n - 1), borderRadius: 6, background: T.ink, opacity: 0.25}} /><div style={{position: 'absolute', left: X0 + 52, top: 545 + rh / 2, width: 12, height: Math.max(0, rh * p), borderRadius: 6, background: T.ak[0]}} />{L.map((it: any, i: number) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = springAt(t, ta + 0.15, fps, {damping: 10}); const y = 545 + i * rh; return <React.Fragment key={i}><div style={{position: 'absolute', left: X0, top: y + rh / 2 - 58, width: 116, height: 116, borderRadius: 58, background: '#FFF', border: `7px solid ${T.ak[i % 3]}`, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${k})`}}><Ikon svg={v.ikon[a.ikon?.[i] ?? '']} s={70} /></div><Teks x={X0 + 142} y={y + rh / 2 - (it.s && rh > 120 ? 46 : 28)} w={VW - 142} s={fit(it.t, (VW - 142) * 1.7, 44, 30, 0.58)} c={T.ink} b={900} al="left" o={k} ex={{textShadow: T.ink === '#FFFFFF' ? '0 3px 10px rgba(0,0,0,0.6)' : undefined}}>{it.t}{it.s && rh > 120 && <div style={{fontSize: 30, fontWeight: 700, color: T.sub}}>{it.s}</div>}</Teks></React.Fragment>; })}</>; },
};

const BENTUK_SATU: Record<string, React.FC<P>> = {
  mesin: ({d, t, T, caps}) => { const s = String(d.teks ?? ''); const t0 = caps[0]?.at ?? 0; const L = [...s]; const cw = Math.min(92, VW / Math.max(1, L.length)); const w = cw * L.length; return <>{d.label && <Pil y={560} text={d.label} T={T} />}<div style={kotak(T, {left: W / 2 - w / 2 - 22, top: 650, width: w + 44, height: 190, overflow: 'hidden'})} />{L.map((c, i) => { const dg = /\d/.test(c); const p = prog(t, t0 + 0.05 * i, t0 + 0.7 + 0.12 * i); const x = W / 2 - w / 2 + i * cw; return <div key={i} style={{position: 'absolute', left: x, top: 668, width: cw, height: 154, overflow: 'hidden', textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: cw * 1.28, lineHeight: '154px', color: T.ink === '#FFFFFF' ? T.ak[0] : '#C8102E'}}>{dg ? <div style={{transform: `translateY(${-154 * (10 + Number(c)) * p}px)`}}>{Array.from({length: 20}, (_, j) => <div key={j} style={{height: 154}}>{j % 10}</div>)}</div> : c}</div>; })}{d.sub && <Teks x={X0} y={878} w={VW} s={fit(d.sub, VW * 1.7, 46, 32, 0.58)} c={T.ink} o={prog(t, t0 + 1, t0 + 1.3)}>{d.sub}</Teks>}</>; },
  label: ({d, t, T, fps, caps}) => { const t0 = caps[0]?.at ?? 0; const k = springAt(t, t0, fps, {damping: 8}); const r = 9 * Math.sin(t * 2.6) * Math.exp(-t * 0.25); return <div style={{position: 'absolute', left: X0 + 40, top: 545, width: VW - 80, height: 440, transform: `rotate(${r - 3}deg) translateY(${-120 * (1 - k)}px)`, opacity: Math.min(1, k * 2), transformOrigin: '50% -30px'}}><svg width={VW - 80} height={440} style={{position: 'absolute', overflow: 'visible'}}><line x1={(VW - 80) / 2} y1={-34} x2={(VW - 80) / 2} y2={46} stroke={T.ink} strokeWidth={6} /><path d={`M${(VW - 80) / 2} 0 L${VW - 90} 110 L${VW - 90} 430 L10 430 L10 110 Z`} fill="#FFFDF5" stroke="#17171F" strokeWidth={7} strokeLinejoin="round" /><circle cx={(VW - 80) / 2} cy={60} r={17} fill="#17171F" /></svg><Teks x={30} y={138} w={VW - 140} s={fit(d.label ?? '', VW - 150, 38, 27, 0.56)} c="#55524C">{d.label}</Teks><Teks x={30} y={196} w={VW - 140} s={fit(String(d.teks), VW - 170, 118, 48, 0.6)} c="#C8102E" b={900}>{d.teks}</Teks>{d.sub && <Teks x={40} y={344} w={VW - 160} s={fit(d.sub, (VW - 160) * 1.6, 38, 27, 0.56)} c="#17171F">{d.sub}</Teks>}</div>; },
  sorot: ({d, t, T, fps, caps}) => { const t0 = caps[0]?.at ?? 0; const k = springAt(t, t0, fps, {damping: 9}); const s = fit(String(d.teks), VW - 60, 170, 60, 0.6); return <>{d.label && <Pil y={556} text={d.label} T={T} />}<div style={{position: 'absolute', left: X0, top: 650, width: VW * prog(t, t0, t0 + 0.4), height: s * 1.35, background: T.ak[0], transform: 'skewX(-8deg)', border: `${T.tebal > 2 ? 6 : 0}px solid ${T.tepi}`, boxSizing: 'border-box'}} /><Teks x={X0} y={650 + s * 0.1} w={VW} s={s} c={T.ink === '#FFFFFF' ? '#14141C' : '#FFFFFF'} b={900} ex={{transform: `scale(${k})`}}>{d.teks}</Teks>{d.sub && <Teks x={X0} y={680 + s * 1.35} w={VW} s={fit(d.sub, VW * 1.7, 48, 32, 0.58)} c={T.ink} o={prog(t, t0 + 0.6, t0 + 0.9)} ex={{textShadow: T.ink === '#FFFFFF' ? '0 3px 10px rgba(0,0,0,0.6)' : undefined}}>{d.sub}</Teks>}</>; },
};

const Mitos2: React.FC<P> = ({d, caps, t, fps, T}) => { const tb = caps[Math.max(1, caps.length - 1)]?.at ?? 2; const k = springAt(t, caps[0]?.at ?? 0, fps); const c = prog(t, tb - 0.35, tb); const k2 = springAt(t, tb, fps, {damping: 11}); return <>
  <div style={{position: 'absolute', left: X0, top: 540, width: VW, height: 210, background: '#FFFDF5', color: '#17171F', transform: `rotate(-2deg) scale(${k})`, boxShadow: '8px 12px 18px rgba(0,0,0,0.35)', fontFamily: FONT, padding: '18px 34px', boxSizing: 'border-box'}}><div style={{fontSize: 28, fontWeight: 800, borderBottom: '4px double #17171F', paddingBottom: 6}}>Yang sering dikira</div><div style={{fontSize: fit(d.mitos, (VW - 70) * 1.8, 48, 32, 0.56), fontWeight: 900, lineHeight: 1.12, marginTop: 14}}>{d.mitos}</div></div>
  <svg width={W} height={H} style={{position: 'absolute'}}><path d={`M${X0 + 30} 730 L${X0 + VW - 30} 570`} stroke="#E11D2E" strokeWidth={13} strokeLinecap="round" strokeDasharray={900} strokeDashoffset={900 * (1 - c)} opacity={c > 0 ? 0.9 : 0} /></svg>
  {t >= tb && <div style={kotak(T, {left: X0, top: 790, width: VW, height: 240, background: '#0E9F5E', color: '#FFF', transform: `rotate(1deg) scale(${1.3 - 0.3 * k2})`, opacity: Math.min(1, k2 * 2), padding: '22px 34px'})}><div style={{fontSize: 28, fontWeight: 800}}>Sebenarnya</div><div style={{fontSize: fit(d.fakta, (VW - 70) * 2.3, 50, 32, 0.56), fontWeight: 900, lineHeight: 1.12, marginTop: 8}}>{d.fakta}</div></div>}</>; };

const Hook2: React.FC<P & {first: boolean}> = ({d, caps, t, fps, T, a}) => {
  const besar = String(d.big ?? ''); const pj = besar.length > 14; const t2 = caps[1]?.at ?? 1.2; const k = 0.7 + 0.3 * springAt(t, 0, fps, {damping: 9}); const o2 = prog(t, t2, t2 + 0.3);
  const s = pj ? fit(besar, (VW - 40) * (besar.length > 28 ? 2.3 : 1.7), 112, 50, 0.62) : fit(besar, VW - 60, 176, 70, 0.6); const y = 725;
  const baris = pj ? Math.max(1, Math.ceil((besar.length * 0.6 * s) / (VW - 30))) : 1;
  const miring = a.bentuk === 'miring', kata = a.bentuk === 'kata';
  return <>{d.kicker && <Pil y={y - 72} text={d.kicker} T={T} />}
    {miring ? <div style={{position: 'absolute', left: X0 - 10, top: y, width: VW + 20, minHeight: s * 1.2, background: T.ak[0], color: T.ink === '#FFFFFF' ? '#14141C' : '#FFF', border: `${T.tebal > 2 ? 6 : 0}px solid ${T.tepi}`, boxSizing: 'border-box', transform: `rotate(-3deg) scale(${k})`, fontFamily: FONT, fontWeight: 900, fontSize: s, lineHeight: 1.12, textAlign: 'center', padding: '4px 16px'}}>{besar}</div>
      : <Teks x={X0} y={y} w={VW} s={s} c={T.ink === '#FFFFFF' ? T.ak[0] : '#C8102E'} b={900} ex={{transform: kata ? undefined : `scale(${k})`, WebkitTextStroke: T.ink === '#FFFFFF' ? '10px #0B0B16' : '0', paintOrder: 'stroke fill'}}>{kata ? besar.split(' ').map((w, i) => { const p = interpolate(t, [i * 0.12, i * 0.12 + 0.22], [0, 1], {...J, easing: Easing.out(Easing.back(2))}); return <span key={i} style={{display: 'inline-block', transform: `translateY(${60 * (1 - p)}px) scale(${0.5 + 0.5 * p})`, opacity: i ? p : 1, marginRight: '0.24em'}}>{w}</span>; }) : besar}</Teks>}
    {d.sub && <Teks x={X0} y={y + s * (pj ? 1.16 * baris + 0.14 : 1.28) + (miring ? 22 : 0)} w={VW} s={fit(d.sub, VW * 1.7, 54, 34, 0.58)} c={T.ink} b={900} o={o2} ex={{transform: `translateY(${20 * (1 - o2)}px)`, textShadow: T.ink === '#FFFFFF' ? '0 3px 10px rgba(0,0,0,0.7)' : undefined}}>{d.sub}</Teks>}</>;
};

const Cta2: React.FC<P> = ({d, t, fps, T}) => { const k = springAt(t, 0.05, fps); const op = String(d.ketik ?? '').split('/').map((x) => x.trim()).filter(Boolean); const dua = op.length === 2; return <>
  <div style={{position: 'absolute', left: X0, top: 545, width: VW, minHeight: 230, borderRadius: '44px 44px 44px 10px', background: '#FFFFFF', color: '#17171F', fontFamily: FONT, fontWeight: 900, fontSize: fit(d.tanya ?? '', (VW - 90) * 2.6, 66, 42, 0.56), lineHeight: 1.14, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '20px 44px', boxSizing: 'border-box', transform: `scale(${k})`, transformOrigin: '10% 100%', boxShadow: '0 16px 34px rgba(0,0,0,0.35)'}}>{d.tanya}</div>
  {dua ? op.map((o, i) => { const kk = springAt(t, 0.5 + i * 0.2, fps, {damping: 9}); return <div key={i} style={{position: 'absolute', left: X0 + i * (VW / 2 + 8), top: 822, width: VW / 2 - 8, height: 150, borderRadius: 30, background: [WARNA.hijau, WARNA.merah][i], color: '#FFF', border: `${T.tebal > 2 ? 6 : 0}px solid ${T.tepi}`, boxSizing: 'border-box', fontFamily: FONT, fontWeight: 900, fontSize: fit(o, VW / 2 - 60, 62, 32, 0.6), display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${kk * (1 + 0.03 * Math.sin(t * 6 + i * 3))}) rotate(${i ? 1.5 : -1.5}deg)`}}>{o}</div>; })
    : <div style={kotak(T, {left: X0 + 60, top: 830, width: VW - 120, height: 120, borderRadius: 60, display: 'flex', alignItems: 'center', padding: '0 40px', fontSize: 42, fontWeight: 800, transform: `scale(${springAt(t, 0.5, fps)})`})}>{String(d.ketik ?? 'tulis di komen').slice(0, Math.floor(interpolate(t, [0.9, 2], [0, String(d.ketik ?? 'tulis di komen').length], J)))}<span style={{opacity: Math.floor(t * 2.5) % 2 ? 0 : 1, color: T.ak[0]}}>|</span></div>}</>; };

const pilih = <X,>(peta: Record<string, X>, nama: string): X => peta[nama] ?? Object.values(peta)[0];

/** Satu adegan panggung. null = template ini tidak ditangani (dipakai komponen lama). */
export const PanggungAdegan: React.FC<{v: PSpec; i: number; tpl: string; d: any; caps: Cap[]; t: number; dur: number; fps: number}> = ({v, i, tpl, d, caps, t, dur, fps}) => {
  const T = temaDari(v); const a = v.adegan[Math.min(i, v.adegan.length - 1)]; const p = {d, caps, t, fps, T, v, a};
  if (tpl === 'hook') return <><Peraga v={v} a={a} caps={caps} t={t} dur={dur} x={X0} y={215} w={VW} h={425} s={330} /><Hook2 {...p} first={i === 0} /></>;
  const isi = tpl === 'banding' ? React.createElement(pilih(BENTUK_ANGKA, a.bentuk), p) : tpl === 'daftar' ? React.createElement(pilih(BENTUK_DAFTAR, a.bentuk), p)
    : tpl === 'angka' ? React.createElement(pilih(BENTUK_SATU, a.bentuk), p) : tpl === 'mitos' ? <Mitos2 {...p} /> : tpl === 'cta' ? <Cta2 {...p} /> : null;
  if (!isi) return null;
  return <><Peraga v={v} a={a} caps={caps} t={t} dur={dur} x={X0} y={d.judul ? 285 : 215} w={VW} h={d.judul ? 222 : 285} s={d.judul ? 200 : 235} />{d.judul && <Pil y={205} text={d.judul} T={T} k={prog(t, 0, 0.3)} />}{isi}</>;
};
export const PANGGUNG_TPL = new Set(['hook', 'banding', 'daftar', 'angka', 'mitos', 'cta']);
