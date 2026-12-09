// Tokoh kartun datar (digambar dengan SVG, bebas lisensi) dan latar adegan hangat. Tanpa CSS filter (bebas glitch).
import React from 'react';
import {W, H} from './kit';

export type Ekspresi = 'datar' | 'senang' | 'bingung' | 'kaget' | 'sedih';

const KULIT = ['#F2C9A0', '#E8B48A', '#D9A074', '#C68A5E'];
const RAMBUT = ['#2B1D16', '#3B2A20', '#1E1A1A'];

/** Tokoh setengah badan. t = detik, bicara = sedang mengucap (mulut bergerak). */
export const Tokoh: React.FC<{x: number; y: number; s?: number; t: number; eks: Ekspresi; bicara: boolean; baju?: string; kulit?: number;
  rambut?: number; kacamata?: boolean; jilbab?: string; flip?: boolean}> = ({
  x, y, s = 1, t, eks, bicara, baju = '#1F8A70', kulit = 0, rambut = 0, kacamata = false, jilbab, flip = false,
}) => {
  const sk = KULIT[kulit % KULIT.length], hr = RAMBUT[rambut % RAMBUT.length];
  const bob = Math.sin(t * 2.2) * 4;
  const kedip = (t % 3.4) > 3.25 ? 0.12 : 1;
  const mulut = bicara ? 6 + 10 * Math.abs(Math.sin(t * 13)) * (0.6 + 0.4 * Math.sin(t * 5.3)) : 0;
  const miring = bicara ? Math.sin(t * 1.7) * 2 : eks === 'bingung' ? -6 : 0;
  const mata = eks === 'kaget' ? 15 : 11;
  const alisY = eks === 'kaget' ? -14 : eks === 'sedih' ? 4 : 0;
  return (
    <svg width={400 * s} height={520 * s} viewBox="0 0 400 520" style={{position: 'absolute', left: x - 200 * s, top: y - 520 * s + bob,
      transform: flip ? 'scaleX(-1)' : undefined, overflow: 'visible'}}>
      <defs>
        <linearGradient id="bj" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={baju} /><stop offset="1" stopColor={baju} stopOpacity={0.8} /></linearGradient>
      </defs>
      {/* badan */}
      <path d="M70 520 C70 400 110 330 200 330 C290 330 330 400 330 520 Z" fill="url(#bj)" />
      <path d="M170 332 L200 372 L230 332" fill="none" stroke="rgba(0,0,0,0.18)" strokeWidth="6" strokeLinecap="round" />
      <rect x="182" y="300" width="36" height="40" rx="12" fill={sk} />
      <g transform={`rotate(${miring} 200 200)`}>
        {jilbab ? <path d="M70 215 C60 70 340 70 330 215 C335 300 300 350 200 352 C100 350 65 300 70 215 Z" fill={jilbab} /> : null}
        {jilbab ? <ellipse cx="200" cy="208" rx="90" ry="100" fill={sk} /> : <circle cx="200" cy="195" r="108" fill={sk} />}
        <ellipse cx="200" cy="255" rx="88" ry="40" fill="rgba(0,0,0,0.05)" />
        {!jilbab && <>
          <circle cx="92" cy="205" r="18" fill={sk} /><circle cx="308" cy="205" r="18" fill={sk} />
          <path d="M92 175 C88 80 160 70 205 80 C260 70 320 100 308 178 C290 140 250 128 205 132 C160 128 118 140 92 175 Z" fill={hr} />
        </>}
        {jilbab && <path d="M104 176 C120 96 280 96 296 176 C270 136 130 136 104 176 Z" fill={jilbab} />}
        {jilbab && <path d="M104 176 C120 96 280 96 296 176" fill="none" stroke="rgba(0,0,0,0.12)" strokeWidth="5" />}
        {/* alis */}
        <path d={`M140 ${158 + alisY} Q160 ${150 + alisY} 180 ${eks === 'bingung' ? 150 : 158 + alisY}`} stroke="#3A2A20" strokeWidth="6" fill="none" strokeLinecap="round" />
        <path d={`M220 ${158 + alisY} Q240 ${150 + alisY} 260 ${158 + alisY}`} stroke="#3A2A20" strokeWidth="6" fill="none" strokeLinecap="round" />
        {/* mata */}
        {eks === 'kaget' && <><circle cx="160" cy="195" r={mata + 5} fill="#fff" /><circle cx="240" cy="195" r={mata + 5} fill="#fff" /></>}
        <ellipse cx="160" cy="195" rx={mata * 0.7} ry={mata * kedip} fill="#1E1612" />
        <ellipse cx="240" cy="195" rx={mata * 0.7} ry={mata * kedip} fill="#1E1612" />
        <circle cx="163" cy="190" r="3" fill="#fff" opacity={kedip} /><circle cx="243" cy="190" r="3" fill="#fff" opacity={kedip} />
        {kacamata && <><circle cx="160" cy="195" r="26" fill="none" stroke="#2A2A2A" strokeWidth="5" />
          <circle cx="240" cy="195" r="26" fill="none" stroke="#2A2A2A" strokeWidth="5" /><path d="M186 195 L214 195" stroke="#2A2A2A" strokeWidth="5" /></>}
        <circle cx="128" cy="232" r="16" fill="#F08A7E" opacity={0.35} /><circle cx="272" cy="232" r="16" fill="#F08A7E" opacity={0.35} />
        {/* mulut */}
        {mulut > 0 ? <ellipse cx="200" cy="252" rx={16} ry={mulut / 2 + 2} fill="#5A2320" />
          : eks === 'senang' ? <path d="M168 244 Q200 278 232 244" stroke="#5A2320" strokeWidth="7" fill="none" strokeLinecap="round" />
          : eks === 'kaget' ? <ellipse cx="200" cy="256" rx="13" ry="16" fill="#5A2320" />
          : eks === 'sedih' ? <path d="M172 262 Q200 240 228 262" stroke="#5A2320" strokeWidth="7" fill="none" strokeLinecap="round" />
          : eks === 'bingung' ? <path d="M176 254 Q190 246 204 254 Q216 262 226 252" stroke="#5A2320" strokeWidth="6" fill="none" strokeLinecap="round" />
          : <path d="M180 252 L220 252" stroke="#5A2320" strokeWidth="7" strokeLinecap="round" />}
      </g>
      {eks === 'bingung' && <text x="320" y="110" fontSize="64" fontWeight="900" fill="#F4F5F7" fontFamily="Inter">?</text>}
      {eks === 'kaget' && <text x="318" y="110" fontSize="64" fontWeight="900" fill="#F59E0B" fontFamily="Inter">!</text>}
    </svg>
  );
};

/** Latar adegan hangat. Area visual y 250-1040; meja/lantai mulai sekitar y 900. */
export const Latar: React.FC<{jenis: string; t: number; redup?: number}> = ({jenis, t, redup = 0}) => {
  const lampu = (cx: number, cy: number, r: number, c: string, o: number) => (
    <circle cx={cx} cy={cy} r={r} fill={`url(#g-${c.slice(1)})`} opacity={o} />
  );
  const warna = jenis === 'kantor' ? ['#1D4744', '#123230'] : jenis === 'kedai' ? ['#4A2C1C', '#2A1810'] : ['#3A2418', '#1F130C'];
  const flick = 0.85 + 0.15 * Math.sin(t * 1.3);
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <defs>
        <linearGradient id="dinding" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={warna[0]} /><stop offset="1" stopColor={warna[1]} /></linearGradient>
        <linearGradient id="malam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0B1A3A" /><stop offset="1" stopColor="#1E3A6E" /></linearGradient>
        <linearGradient id="siang" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#9CC8E8" /><stop offset="1" stopColor="#D8ECF7" /></linearGradient>
        <linearGradient id="kayu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#7A4A2A" /><stop offset="1" stopColor="#3E2414" /></linearGradient>
        {['FFC46B', 'FF9F45', 'FFE2A8', '6FD3B8'].map((c) => (
          <radialGradient key={c} id={`g-${c}`}><stop offset="0" stopColor={`#${c}`} stopOpacity={0.9} /><stop offset="1" stopColor={`#${c}`} stopOpacity={0} /></radialGradient>
        ))}
        <radialGradient id="vign" cx="50%" cy="38%" r="75%"><stop offset="0.55" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={0.7} /></radialGradient>
        <pattern id="bata" width="120" height="60" patternUnits="userSpaceOnUse">
          <rect width="120" height="60" fill="none" />
          <path d="M0 30 H120 M60 0 V30 M0 30 V60 M120 30 V60" stroke="rgba(0,0,0,0.22)" strokeWidth="4" />
        </pattern>
      </defs>
      <rect width={W} height={H} fill="url(#dinding)" />
      {jenis === 'kedai' && <rect width={W} height={900} fill="url(#bata)" />}
      {/* jendela */}
      {jenis !== 'kedai' && (
        <g>
          <rect x="560" y="300" width="420" height="470" rx="10" fill={jenis === 'kantor' ? 'url(#siang)' : 'url(#malam)'} />
          {jenis === 'kamar' && Array.from({length: 7}).map((_, i) => {
            const bx = 575 + i * 58, bh = 120 + ((i * 53) % 170);
            return <g key={i}><rect x={bx} y={770 - bh} width={50} height={bh} fill="#0A1428" />
              {Array.from({length: Math.floor(bh / 34)}).map((__, j) => (
                <rect key={j} x={bx + 10 + (j % 2) * 18} y={770 - bh + 12 + j * 30} width={9} height={12} fill="#FFD27A" opacity={(i + j) % 3 ? 0.75 : 0.2} />))}</g>;
          })}
          {jenis === 'kantor' && <><rect x="590" y="600" width="90" height="170" fill="#8FB7CF" /><rect x="700" y="540" width="110" height="230" fill="#7FA9C4" />
            <rect x="830" y="620" width="120" height="150" fill="#93BCD3" /></>}
          <path d="M770 300 V770 M560 535 H980" stroke={warna[1]} strokeWidth="14" />
          <rect x="560" y="300" width="420" height="470" rx="10" fill="none" stroke={warna[1]} strokeWidth="16" />
        </g>
      )}
      {/* lampu gantung / lampu tali */}
      {jenis === 'kedai' && [250, 620, 900].map((cx, i) => (
        <g key={i}><path d={`M${cx} 0 V250`} stroke="#1A0F0A" strokeWidth="4" />
          <path d={`M${cx - 50} 300 L${cx - 20} 250 H${cx + 20} L${cx + 50} 300 Z`} fill="#22160F" />
          {lampu(cx, 320, 210, '#FFC46B', 0.55 * flick)}</g>
      ))}
      {jenis === 'kamar' && Array.from({length: 11}).map((_, i) => {
        const cx = 40 + i * 100, cy = 270 + 26 * Math.sin(i * 1.1);
        return <g key={i}>{lampu(cx, cy, 40, '#FFC46B', 0.6 * (0.75 + 0.25 * Math.sin(t * 2 + i)))}<circle cx={cx} cy={cy} r="7" fill="#FFE2A8" /></g>;
      })}
      {jenis === 'kantor' && <>{lampu(300, 420, 320, '#6FD3B8', 0.18)}
        <rect x="120" y="640" width="70" height="130" rx="10" fill="#C77B4A" />
        {[0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={155 + (i - 2) * 26} cy={600 - (i % 2) * 40} rx="26" ry="60" fill="#2F8A5A" transform={`rotate(${(i - 2) * 18} 155 640)`} />)}</>}
      {jenis === 'kamar' && <>{/* rak buku */}
        <rect x="80" y="420" width="300" height="16" fill="#2A170E" /><rect x="80" y="560" width="300" height="16" fill="#2A170E" />
        {[0, 1, 2, 3, 4, 5, 6].map((i) => <rect key={i} x={95 + i * 38} y={330 + (i % 3) * 12} width={30} height={90 - (i % 3) * 12} fill={['#9C4A2F', '#2F6E8C', '#C9A24A', '#4F7A3A'][i % 4]} />)}
        {lampu(200, 700, 260, '#FF9F45', 0.35)}</>}
      {/* bokeh */}
      {Array.from({length: 9}).map((_, i) => lampu(80 + ((i * 137) % 940), 330 + ((i * 211) % 560) + 10 * Math.sin(t * 0.6 + i), 26 + (i % 3) * 14, '#FFE2A8', 0.16))}
      {/* meja / konter */}
      <rect x="0" y="900" width={W} height={H - 900} fill="url(#kayu)" />
      <rect x="0" y="900" width={W} height="14" fill="rgba(255,255,255,0.12)" />
      <rect width={W} height={H} fill="#070A0F" opacity={redup} />
      <rect width={W} height={H} fill="url(#vign)" />
    </svg>
  );
};
