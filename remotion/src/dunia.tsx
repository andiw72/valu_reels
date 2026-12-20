// Dunia gerak (20 Des 2026, pemilik: "jangan batasi jadi template, inovasi terus tanpa henti"). Tiap reel memilih SATU dunia
// yang cocok dengan mekanisme topiknya; dunia baru terus ditambah (riset harian wajib menambah jenis). Semua dunia memakai pola
// yang sama: babak = adegan narasi, tiap babak satu kejadian fisik yang terlihat, kata kinetik besar, getar saat benturan, angka dari spec.
//  - tangga : sumbu harga/persen, bola jatuh/naik, lantai pecah, rem darurat (tangga.tsx)
//  - wadah  : gelas berisi uang cair; bocor (pajak/biaya), menguap (inflasi), garis acuan (wadah di bawah)
//  - tumpuk : balok harian bertumpuk sampai menyentuh plafon (bunga harian, cicilan) (tumpuk di bawah)
//  - lomba  : dua pelari (garis bersaldo) berpacu tahun demi tahun dari titik start sama; celah di garis finis (21 Des 2026)
import React from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {FONT, prog} from './kit';
import {TanggaLayer, TgSpec} from './tangga';

const MERAH = '#FF4D5E', EMAS = '#F7B538';
type Kata = {kata?: string; lencana?: {teks: string; warna?: string; mulai?: number}};
export type DuniaSpec = ({jenis: 'tangga'} & TgSpec) | ({jenis: 'wadah'} & WdSpec) | ({jenis: 'tumpuk'} & TpSpec) | ({jenis: 'lomba'} & LbSpec);

const indeks = (starts: number[], t: number, n: number) => { let i = 0; for (let k = 0; k < starts.length; k++) if (t >= starts[k] - 1e-6) i = k; return Math.min(i, n - 1); };

const Latar: React.FC<{children: React.ReactNode; g?: number; t: number}> = ({children, g = 0, t}) => (
  <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 38%, #142238 0%, #0A0F1A 55%, #05070C 100%)', overflow: 'hidden', fontFamily: FONT}}>
    <AbsoluteFill style={{transform: `translate(${Math.sin(t * 91) * 14 * g}px, ${Math.cos(t * 77) * 10 * g}px)`}}>{children}</AbsoluteFill>
    <AbsoluteFill style={{background: 'radial-gradient(100% 70% at 50% 45%, transparent 60%, rgba(0,0,0,0.55) 100%)'}} />
  </AbsoluteFill>
);

const Judul: React.FC<{judul: string; b: Kata; tl: number; aks: string}> = ({judul, b, tl, aks}) => {
  const kk = Math.min(1, prog(tl, 0.05, 0.42, Easing.out(Easing.back(2))));
  return <>
    <div style={{position: 'absolute', top: 250, width: '100%', textAlign: 'center', color: 'rgba(255,255,255,0.55)', fontSize: 30, fontWeight: 700, letterSpacing: 6, textTransform: 'uppercase'}}>{judul}</div>
    {b.kata && <div style={{position: 'absolute', top: 300, left: 80, right: 80, textAlign: 'center', color: '#fff', fontSize: b.kata.length > 14 ? 84 : 110, fontWeight: 900,
      lineHeight: 1, opacity: Math.min(1, kk * 1.6), filter: `blur(${(1 - kk) * 8}px)`, transform: `scale(${1.9 - 0.9 * kk})`, textShadow: `0 0 40px ${aks}55`}}>{b.kata}</div>}
  </>;
};

const Lencana: React.FC<{b: Kata; tl: number; top: number}> = ({b, tl, top}) => {
  if (!b.lencana) return null; const m = b.lencana.mulai ?? 1.4; const k = prog(tl, m, m + 0.35, Easing.out(Easing.back(3))); const col = b.lencana.warna ?? MERAH;
  return <div style={{position: 'absolute', top, width: '100%', textAlign: 'center', transform: `scale(${k})`}}><span style={{color: col, fontSize: 120, fontWeight: 900, letterSpacing: -3,
    textShadow: `0 0 50px ${col}88`, background: 'rgba(5,8,14,0.78)', borderRadius: 18, padding: '0 28px'}}>{b.lencana.teks}</span></div>;
};

// ================================================================== wadah
type WdBabak = Kata & {isi: number; mulai?: number; lama?: number; nilai?: string; bocor?: string; uap?: string; garis?: {isi: number; label: string}[]; tuang?: boolean};
export type WdSpec = {judul: string; babak: WdBabak[]; aksen?: string; warnaCair?: string};
const GX = 290, GY = 600, GW = 500, GH = 440;   // gelas

const WadahLayer: React.FC<{v: WdSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, t}) => {
  const i = indeks(starts, t, v.babak.length); const b = v.babak[i]; const tl = t - starts[i]; const aks = v.aksen ?? EMAS;
  const dari = i === 0 ? (b.tuang ? 0 : b.isi) : v.babak[i - 1].isi; const m = b.mulai ?? 0.6; const L = b.lama ?? 1.6;
  const isi = dari + (b.isi - dari) * interpolate(tl, [m, m + L], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const cair = v.warnaCair ?? '#21D19F'; const yS = GY + GH * (1 - isi);
  const gelombang = Array.from({length: 21}, (_, k) => { const x = (k / 20) * GW; return `${x},${8 * Math.sin(k * 0.9 + t * 5) + (isi > dari ? 4 : 0)}`; }).join(' L ');
  const aktif = tl > m && tl < m + L;
  return (
    <Latar t={t}>
      <Judul judul={v.judul} b={b} tl={tl} aks={aks} />
      {/* garis acuan */}
      {(b.garis ?? []).map((g, k) => { const yy = GY + GH * (1 - g.isi); const o = prog(tl, 0.2 + k * 0.3, 0.5 + k * 0.3);
        return <React.Fragment key={k}><div style={{position: 'absolute', left: GX - 40, width: GW + 80, top: yy - 2, borderTop: '4px dashed rgba(255,255,255,0.55)', opacity: o}} />
          <div style={{position: 'absolute', left: GX, width: GW, textAlign: 'center', top: yy - 50, color: 'rgba(255,255,255,0.8)', fontSize: 34, fontWeight: 800, opacity: o}}>{g.label}</div></React.Fragment>; })}
      {/* cairan */}
      <svg width={GW} height={GH} style={{position: 'absolute', left: GX, top: GY, overflow: 'visible'}}>
        <defs><linearGradient id="cr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={cair} stopOpacity={0.95} /><stop offset="1" stopColor={cair} stopOpacity={0.55} /></linearGradient>
          <clipPath id="gl"><rect x={0} y={0} width={GW} height={GH} rx={40} /></clipPath></defs>
        <g clipPath="url(#gl)"><path d={`M 0,${yS - GY} L ${gelombang.split(' L ').map((p) => { const [x, y] = p.split(','); return `${x},${+y + yS - GY}`; }).join(' L ')} L ${GW},${GH} L 0,${GH} Z`} fill="url(#cr)" />
          {Array.from({length: 14}, (_, k) => { const yy = ((k * 97 + t * 120) % GH); return yy > yS - GY + 20 ? <circle key={k} cx={(k * 61) % GW} cy={GH - yy + (yS - GY) * 0} r={5 + (k % 3) * 3} fill="#fff" opacity={0.18} /> : null; })}
        </g>
        <rect x={0} y={0} width={GW} height={GH} rx={40} fill="none" stroke="rgba(255,255,255,0.55)" strokeWidth={8} />
        <rect x={24} y={30} width={18} height={GH - 80} rx={9} fill="rgba(255,255,255,0.12)" />
      </svg>
      {/* bocor: pancuran dari samping bawah + label */}
      {b.bocor && (() => { const o = aktif ? 1 : prog(tl, m - 0.2, m) * (tl < m + L + 0.4 ? 1 : 0);
        return <>{Array.from({length: 16}, (_, k) => { const p = ((t * 2.2 + k / 16) % 1); return <div key={k} style={{position: 'absolute', left: GX + GW + 6 + 160 * p, top: GY + GH - 60 + 420 * p * p,
          width: 16, height: 16, borderRadius: 8, background: cair, opacity: o * (1 - p)}} />; })}
          <div style={{position: 'absolute', left: 120, width: GX - 10, textAlign: 'right', whiteSpace: 'nowrap', top: GY + GH - 90, color: MERAH, fontSize: 44, fontWeight: 900, opacity: prog(tl, m, m + 0.3)}}>{b.bocor}</div></>; })()}
      {/* uap: partikel naik dari permukaan */}
      {b.uap && <>{Array.from({length: 18}, (_, k) => { const p = ((t * 0.9 + k / 18) % 1); return <div key={k} style={{position: 'absolute', left: GX + 40 + ((k * 53) % (GW - 80)) + 20 * Math.sin(t * 3 + k),
        top: yS - 30 - 260 * p, width: 26 - 14 * p, height: 26 - 14 * p, borderRadius: 20, background: 'rgba(255,255,255,0.6)', filter: 'blur(3px)', opacity: (aktif ? 0.8 : 0.25) * (1 - p)}} />; })}
        <div style={{position: 'absolute', left: 0, width: GX - 30, textAlign: 'right', top: yS - 200, color: '#B9C7DA', fontSize: 48, fontWeight: 900, opacity: prog(tl, m, m + 0.3)}}>{b.uap}</div></>}
      {/* nilai */}
      {b.nilai && <div style={{position: 'absolute', left: GX, width: GW, textAlign: 'center', top: Math.min(yS + 30, GY + GH - 110), color: '#fff', fontSize: 76, fontWeight: 900,
        textShadow: '0 4px 20px rgba(0,0,0,0.6)', opacity: prog(tl, 0.1, 0.4)}}>{b.nilai}</div>}
      <Lencana b={b} tl={tl} top={GY + 60} />
    </Latar>
  );
};

// ================================================================== tumpuk
type TpBabak = Kata & {n: number; mulai?: number; lama?: number; label?: string; plafon?: {n: number; label: string}; skala?: number};
export type TpSpec = {judul: string; babak: TpBabak[]; kolom?: number; aksen?: string; satuan?: string};
const TX0 = 150, TX1 = 930, TYB = 1030;

const TumpukLayer: React.FC<{v: TpSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, t}) => {
  const i = indeks(starts, t, v.babak.length); const b = v.babak[i]; const tl = t - starts[i]; const aks = v.aksen ?? EMAS;
  const kol = v.kolom ?? 20; const sz = (TX1 - TX0) / kol;
  const dari = i === 0 ? 0 : v.babak[i - 1].n; const m = b.mulai ?? 0.5; const L = b.lama ?? 1.8;
  const nMaks = Math.max(...v.babak.map((x) => x.n)); const baris = Math.ceil(nMaks / kol); const s = Math.min(sz, (TYB - 560) / Math.max(1, baris));
  const nNow = dari + (b.n - dari) * interpolate(tl, [m, m + L], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const plafonY = b.plafon ? TYB - Math.ceil(b.plafon.n / kol) * s : 0;
  const nabrak = b.plafon && b.n >= b.plafon.n ? m + L : -1; const g = nabrak > 0 && tl > nabrak && tl < nabrak + 0.4 ? 1 - (tl - nabrak) / 0.4 : 0;
  return (
    <Latar t={t} g={g}>
      <Judul judul={v.judul} b={b} tl={tl} aks={aks} />
      {Array.from({length: Math.ceil(nNow)}, (_, k) => {
        const r = Math.floor(k / kol), c = k % kol; const turun = Math.min(1, Math.max(0, nNow - k) * 1.2);
        const yy = TYB - (r + 1) * s - (1 - Easing.out(Easing.bounce)(turun)) * 260; const lama = k < dari;
        return <div key={k} style={{position: 'absolute', left: TX0 + c * sz + 2, top: yy + 2, width: Math.min(sz, s) - 4, height: s - 4, borderRadius: Math.min(6, s / 5),
          background: lama ? `${aks}AA` : aks, boxShadow: lama ? 'none' : `0 0 12px ${aks}88`, opacity: Math.min(1, turun * 3)}} />;
      })}
      {b.plafon && <><div style={{position: 'absolute', left: TX0 - 20, width: TX1 - TX0 + 40, top: plafonY - 6, height: 12, background: `repeating-linear-gradient(90deg, ${MERAH} 0 34px, #3A0A10 34px 54px)`,
        boxShadow: `0 0 18px ${MERAH}99`, opacity: prog(tl, 0.2, 0.5)}} />
        <div style={{position: 'absolute', right: 150, top: plafonY - 64, color: MERAH, fontSize: 42, fontWeight: 900, opacity: prog(tl, 0.2, 0.5)}}>{b.plafon.label}</div></>}
      <div style={{position: 'absolute', left: TX0, top: TYB + 14, color: 'rgba(255,255,255,0.75)', fontSize: 34, fontWeight: 800}}>
        {Math.round(nNow)} {v.satuan ?? ''}</div>
      {b.label && <div style={{position: 'absolute', right: 150, top: TYB + 14, color: aks, fontSize: 40, fontWeight: 900, opacity: prog(tl, m + L * 0.8, m + L)}}>{b.label}</div>}
      <Lencana b={b} tl={tl} top={640} />
    </Latar>
  );
};

// ================================================================== lomba (21 Des 2026)
// Dua jalur berangkat dari saldo yang sama. Tiap babak membuka titik (tahun) berikutnya: kepala jalur melaju dengan ease, garis jejak
// tertinggal di belakang, label saldo muncul setelah kepala berhenti (nilai persis dari spec, hasil rumus pipeline). `hentak` = benturan
// (layar bergetar + bunyi dum di produksi.peristiwa_tangga). `celah` = kurung merah di antara dua kepala dengan label selisih.
type LbJalur = {label: string; warna: string; nilai: number[]; teks: string[]};
type LbBabak = Kata & {sampai: number; mulai?: number; lama?: number; celah?: string; hentak?: boolean};
export type LbSpec = {judul: string; sumbu: string[]; jalur: LbJalur[]; babak: LbBabak[]; aksen?: string; acuan?: {nilai: number; label: string}};
const LX0 = 150, LX1 = 860, LY0 = 740, LY1 = 1100;   // plot di bawah lencana (560-700), label tahun di atas subtitle

const LombaLayer: React.FC<{v: LbSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, t}) => {
  const i = indeks(starts, t, v.babak.length); const b = v.babak[i]; const tl = t - starts[i]; const aks = v.aksen ?? EMAS;
  const dari = i === 0 ? 0 : v.babak[i - 1].sampai; const m = b.mulai ?? 0.5; const L = b.lama ?? Math.max(0.9, 0.7 * Math.abs(b.sampai - dari));
  const pos = dari + (b.sampai - dari) * interpolate(tl, [m, m + L], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const semua = v.jalur.flatMap((j) => j.nilai).concat(v.acuan ? [v.acuan.nilai] : []);
  const lo = Math.min(...semua), hi = Math.max(...semua); const pad = (hi - lo) * 0.12 || hi * 0.1; const padB = pad * 2.2;  // bawah lebih lega: label jalur bawah tidak menabrak label tahun
  const n = v.sumbu.length - 1;
  const X = (k: number) => LX0 + (LX1 - LX0) * k / Math.max(1, n);
  const Y = (val: number) => LY1 - (LY1 - LY0) * (val - (lo - padB)) / (hi + pad - (lo - padB));
  const nilaiDi = (j: LbJalur, x: number) => { const k = Math.min(n - 1, Math.floor(x)); const f = x - k; return n === 0 ? j.nilai[0] : j.nilai[k] + (j.nilai[k + 1] - j.nilai[k]) * f; };
  const diam = tl >= m + L || b.sampai === dari; const kLabel = Math.round(pos);
  const g = b.hentak && tl > m + L && tl < m + L + 0.4 ? 1 - (tl - m - L) / 0.4 : 0;
  const kepala = v.jalur.map((j) => ({x: X(pos), y: Y(nilaiDi(j, pos))}));
  const atas = kepala.length > 1 && kepala[0].y <= kepala[1].y ? 0 : 1;
  return (
    <Latar t={t} g={g}>
      <Judul judul={v.judul} b={b} tl={tl} aks={aks} />
      {/* legenda */}
      <div style={{position: 'absolute', top: 500, width: '100%', display: 'flex', justifyContent: 'center', gap: 44}}>
        {v.jalur.map((j, k) => <div key={k} style={{display: 'flex', alignItems: 'center', gap: 12, color: 'rgba(255,255,255,0.85)', fontSize: 30, fontWeight: 800}}>
          <div style={{width: 22, height: 22, borderRadius: 11, background: j.warna, boxShadow: `0 0 12px ${j.warna}`}} />{j.label}</div>)}
      </div>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        {/* lintasan: garis tahun */}
        {v.sumbu.map((s, k) => <g key={k}><line x1={X(k)} x2={X(k)} y1={LY0 - 10} y2={LY1 + 6} stroke="rgba(255,255,255,0.08)" strokeWidth={2} />
          <text x={X(k)} y={LY1 + 44} fill={k <= pos + 1e-6 ? 'rgba(255,255,255,0.8)' : 'rgba(255,255,255,0.3)'} fontSize={28} fontWeight={800} textAnchor="middle" fontFamily={FONT}>{s}</text></g>)}
        {v.acuan && !b.celah && <><line x1={LX0 - 20} x2={LX1 + 20} y1={Y(v.acuan.nilai)} y2={Y(v.acuan.nilai)} stroke="rgba(255,255,255,0.45)" strokeWidth={3} strokeDasharray="14 10" />
          <text x={LX1 + 20} y={Y(v.acuan.nilai) - 12} fill="rgba(255,255,255,0.6)" fontSize={26} fontWeight={800} textAnchor="end" fontFamily={FONT}>{v.acuan.label}</text></>}
        {/* jejak */}
        {v.jalur.map((j, k) => { const pts: string[] = []; for (let q = 0; q <= Math.floor(pos); q++) pts.push(`${X(q)},${Y(j.nilai[q])}`); pts.push(`${X(pos)},${Y(nilaiDi(j, pos))}`);
          return <polyline key={k} points={pts.join(' ')} fill="none" stroke={j.warna} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" opacity={0.9} style={{filter: `drop-shadow(0 0 10px ${j.warna}88)`}} />; })}
        {/* celah */}
        {b.celah && kepala.length > 1 && (() => { const o = prog(tl, diam ? Math.max(0.2, m + L) : 99, (diam ? Math.max(0.2, m + L) : 99) + 0.4); const x = X(pos) + 52;
          const y0 = Math.min(kepala[0].y, kepala[1].y), y1 = Math.max(kepala[0].y, kepala[1].y);
          const w = b.celah.length * 23 + 30; const yc = y1 - y0 >= 100 ? (y0 + y1) / 2 : y0 - 120;   // celah sempit: badge di atas label jalur atas
          return <g opacity={o}><path d={`M ${x - 14},${y0} L ${x},${y0} L ${x},${y1} L ${x - 14},${y1}`} fill="none" stroke={MERAH} strokeWidth={6} />
            <rect x={x - 20 - w} y={yc - 36} width={w} height={70} rx={12} fill="rgba(5,8,14,0.88)" stroke={MERAH} strokeWidth={3} />
            <text x={x - 20 - w / 2} y={yc + 14} fill={MERAH} fontSize={40} fontWeight={900} textAnchor="middle" fontFamily={FONT}>{b.celah}</text></g>; })()}
        {/* kepala pelari + label saldo */}
        {v.jalur.map((j, k) => { const h = kepala[k]; const kembar = k > 0 && j.teks[kLabel] === v.jalur[0].teks[kLabel]; const o = kembar ? 0 : diam ? prog(tl, b.sampai === dari ? 0.1 : m + L, (b.sampai === dari ? 0.1 : m + L) + 0.3) : 0;
          const dy = k === atas ? -40 : 66; const kanan = h.x > 700;
          return <g key={k}><circle cx={h.x} cy={h.y} r={24} fill={j.warna} stroke="#fff" strokeWidth={5} style={{filter: `drop-shadow(0 0 16px ${j.warna})`}} />
            <text x={kanan ? h.x - 34 : h.x + 34} y={h.y + dy} fill="#fff" opacity={o} fontSize={40} fontWeight={900} textAnchor={kanan ? 'end' : 'start'} fontFamily={FONT}
              style={{paintOrder: 'stroke', stroke: 'rgba(5,8,14,0.9)', strokeWidth: 10}}>{j.teks[kLabel]}</text></g>; })}
      </svg>
      <Lencana b={b} tl={tl} top={560} />
    </Latar>
  );
};

export const DuniaLayer: React.FC<{v: DuniaSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, durs, t}) => {
  if (v.jenis === 'wadah') return <WadahLayer v={v} starts={starts} durs={durs} t={t} />;
  if (v.jenis === 'tumpuk') return <TumpukLayer v={v} starts={starts} durs={durs} t={t} />;
  if (v.jenis === 'lomba') return <LombaLayer v={v} starts={starts} durs={durs} t={t} />;
  return <TanggaLayer v={v as TgSpec} starts={starts} durs={durs} t={t} />;
};
