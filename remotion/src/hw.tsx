// Template harga wajar emiten gaya profesional (keputusan pemilik 10 Des 2026 malam): tanpa tokoh, penuh grafik, elegan,
// penjelasan ringan. Semua angka dari data model (pipeline Python); grafik hanya memvisualkan angka itu (tanpa data karangan).
import React from 'react';
import {interpolate} from 'remotion';
import {C, Cap, CX, FONT, R, VW, Z, fit, fmtAngka, prog, springAt} from './kit';
import type {TplProps} from './tpl';

const at = (caps: Cap[], i: number) => (caps[Math.min(i, caps.length - 1)] ?? {at: 0}).at;
const rp = (v: number) => fmtAngka(Math.round(v), 'rp');
const GOLD = '#E8B54A', TEAL = '#2DD4BF', BLUE = '#6EA8FE', LINE = 'rgba(255,255,255,0.10)';

const Kartu: React.FC<{x: number; y: number; w: number; h: number; k?: number; children?: React.ReactNode; garis?: string}> = ({x, y, w, h, k = 1, children, garis}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: R.lg, background: 'linear-gradient(180deg, rgba(255,255,255,0.075), rgba(255,255,255,0.03))',
    border: `1.5px solid ${garis ?? 'rgba(255,255,255,0.13)'}`, boxShadow: '0 20px 50px rgba(0,0,0,0.35)', opacity: Math.min(1, k * 1.4),
    transform: `translateY(${(1 - k) * 30}px)`}}>{children}</div>
);

const Label: React.FC<{x: number; y: number; w: number; text: string; size?: number; color?: string; align?: 'left' | 'center' | 'right'; weight?: number; o?: number; spacing?: number}> = ({
  x, y, w, text, size = 30, color = C.sub, align = 'center', weight = 700, o = 1, spacing = 0}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: align, fontFamily: FONT, fontSize: size, fontWeight: weight, color, opacity: o,
    letterSpacing: spacing, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums'}}>{text}</div>
);

const Judul: React.FC<{t: number; teks: string; sub?: string}> = ({t, teks, sub}) => (
  <>
    <Label x={Z.x0} y={268} w={VW} text={teks.toUpperCase()} size={fit(teks, VW, 32, 22, 0.86)} weight={800} spacing={3} color={GOLD} o={prog(t, 0, 0.4)} />
    {sub && <Label x={Z.x0} y={312} w={VW} text={sub} size={fit(sub, VW, 34, 28, 0.55)} weight={600} color={C.sub} o={prog(t, 0.15, 0.55)} />}
  </>
);

// ------------------------------------------------------------------ hw_hook: kartu kode saham + penggaris harga dengan tanda tanya
export const HwHook: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const k = springAt(t, at(caps, 0), fps, {damping: 18}); const k2 = springAt(t, at(caps, 1), fps, {damping: 18});
  const pulse = 0.5 + 0.5 * Math.sin(t * 3);
  const x0 = Z.x0 + 40, x1 = Z.x1 - 40, xp = x0 + (x1 - x0) * 0.42;
  return (
    <>
      <Kartu x={Z.x0} y={300} w={VW} h={360} k={k} garis={`${GOLD}66`}>
        <Label x={0} y={36} w={VW} text={d.kode} size={64} weight={900} color={C.text} spacing={10} />
        <Label x={0} y={118} w={VW} text={d.label ?? 'harga saham sekarang'} size={30} />
        <Label x={0} y={168} w={VW} text={d.teks} size={fit(d.teks, VW - 80, 150)} weight={900} color={BLUE} />
      </Kartu>
      <div style={{opacity: Math.min(1, k2 * 1.4)}}>
        <div style={{position: 'absolute', left: x0, top: 840, width: x1 - x0, height: 4, background: LINE, borderRadius: 2}} />
        {Array.from({length: 11}, (_, i) => (
          <div key={i} style={{position: 'absolute', left: x0 + ((x1 - x0) * i) / 10 - 1, top: 828, width: 2, height: i % 5 === 0 ? 28 : 16, background: 'rgba(255,255,255,0.25)'}} />
        ))}
        <div style={{position: 'absolute', left: xp - 14, top: 800, width: 28, height: 28, borderRadius: 14, background: BLUE, boxShadow: `0 0 20px ${BLUE}`}} />
        <Label x={xp - 150} y={870} w={300} text="harga kini" size={30} color={BLUE} />
        <div style={{position: 'absolute', left: x0 + (x1 - x0) * 0.72 - 36, top: 772, width: 72, height: 72, borderRadius: 36, border: `3px dashed ${GOLD}`,
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 44, color: GOLD, opacity: 0.6 + 0.4 * pulse}}>?</div>
        <Label x={x0 + (x1 - x0) * 0.72 - 150} y={870} w={300} text={d.sub ?? 'harga pantas?'} size={30} color={GOLD} />
      </div>
    </>
  );
};

// ------------------------------------------------------------------ hw_roe: cincin ROE + batang modal -> harga pantas
export const HwRoe: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const t0 = at(caps, 0), t1 = at(caps, 1);
  const kRing = prog(t, t0 + 0.2, t0 + 1.4); const roe = d.roe as number; const frac = Math.min(1, roe / 30) * kRing;
  const R = 120, cx = Z.x0 + 190, cy = 560, L = 2 * Math.PI * R;
  const maxv = Math.max(d.bvps, d.hasil) * 1.08; const bx = Z.x0 + 400, bw = Z.x1 - bx;
  const g1 = prog(t, t0 + 0.4, t0 + 1.2), g2 = prog(t, t1, t1 + 1.0);
  const bar = (y: number, v: number, g: number, col: string, lab: string, teks: string, o: number) => (
    <div style={{opacity: o}}>
      <Label x={bx} y={y - 48} w={bw} text={lab} size={30} align="left" />
      <div style={{position: 'absolute', left: bx, top: y, width: bw, height: 54, borderRadius: 12, background: 'rgba(255,255,255,0.05)'}} />
      <div style={{position: 'absolute', left: bx, top: y, width: Math.max(10, (bw * v) / maxv) * g, height: 54, borderRadius: 12,
        background: `linear-gradient(90deg, ${col}AA, ${col})`}} />
      <Label x={bx} y={y + 64} w={bw} text={teks} size={44} align="left" weight={900} color={col} o={prog(g, 0.6, 1)} />
    </div>
  );
  return (
    <>
      <Judul t={t} teks={d.judul ?? 'cara 1: modal x kemampuan cetak laba'} sub={d.sub} />
      <Kartu x={Z.x0} y={380} w={VW} h={620} k={springAt(t, t0, fps, {damping: 18})}>
      </Kartu>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        <circle cx={cx} cy={cy} r={R} stroke="rgba(255,255,255,0.08)" strokeWidth={26} fill="none" />
        <circle cx={cx} cy={cy} r={R} stroke={TEAL} strokeWidth={26} fill="none" strokeLinecap="round"
          strokeDasharray={`${L * frac} ${L}`} transform={`rotate(-90 ${cx} ${cy})`} />
      </svg>
      <Label x={cx - 150} y={cy - 46} w={300} text={`${(roe * kRing).toLocaleString('id-ID', {maximumFractionDigits: 1})}%`} size={64} weight={900} color={C.text} />
      <Label x={cx - 150} y={cy + 30} w={300} text="ROE" size={30} color={TEAL} weight={800} spacing={4} />
      <Label x={cx - 190} y={cy + R + 40} w={380} text={`laba Rp${(roe).toLocaleString('id-ID', {maximumFractionDigits: 1})}`} size={30} color={C.sub} o={kRing} />
      <Label x={cx - 190} y={cy + R + 78} w={380} text="dari tiap Rp100 modal" size={30} color={C.sub} o={kRing} />
      {bar(500, d.bvps, g1, BLUE, 'modal bersih per saham', rp(d.bvps), Math.min(1, g1 * 3))}
      {bar(740, d.hasil, g2, GOLD, 'harga pantas cara 1', rp(d.hasil), Math.min(1, g2 * 3))}
    </>
  );
};

// ------------------------------------------------------------------ hw_per: menara blok laba setahun x PER = harga pantas
export const HwPer: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const t0 = at(caps, 0); const n = Math.max(1, Math.round(d.per)); const show = Math.min(n, 20);
  const blokH = Math.min(46, 520 / show); const x = Z.x0 + 80, w = 300, yb = 960;
  const tEnd = t0 + Math.min(2.2, 0.18 * show + 0.4); const kTot = prog(t, tEnd - 0.2, tEnd + 0.4);
  return (
    <>
      <Judul t={t} teks={d.judul ?? 'cara 2: laba setahun x pengali'} sub={d.sub} />
      <Kartu x={Z.x0} y={380} w={VW} h={620} k={springAt(t, t0, fps, {damping: 18})} />
      {Array.from({length: show}, (_, i) => {
        const ti = t0 + 0.25 + i * 0.16; const k = springAt(t, ti, fps, {damping: 13, stiffness: 180});
        if (t < ti - 0.02) return null;
        return <div key={i} style={{position: 'absolute', left: x, top: yb - (i + 1) * blokH - (1 - k) * 60, width: w, height: blokH - 6, borderRadius: 8,
          background: i % 2 ? `${TEAL}CC` : TEAL, opacity: Math.min(1, k * 1.5), boxShadow: `0 0 18px ${TEAL}33`}} />;
      })}
      <Label x={x} y={yb + 14} w={w} text={`${n} x laba setahun`} size={32} weight={800} color={TEAL} />
      {n > show && <Label x={x} y={yb - show * blokH - 50} w={w} text={`(${show} dari ${n} blok)`} size={28} />}
      <div style={{opacity: prog(t, t0 + 0.2, t0 + 0.6)}}>
        <Label x={Z.x0 + 430} y={470} w={400} text="laba per saham setahun" size={30} align="left" />
        <Label x={Z.x0 + 430} y={512} w={400} text={rp(d.eps)} size={58} weight={900} color={TEAL} align="left" />
        <Label x={Z.x0 + 430} y={610} w={400} text="dihargai" size={30} align="left" />
        <Label x={Z.x0 + 430} y={652} w={400} text={`${n}x laba`} size={58} weight={900} color={C.text} align="left" />
      </div>
      <div style={{opacity: kTot, transform: `scale(${0.9 + 0.1 * kTot})`, transformOrigin: 'left center'}}>
        <Label x={Z.x0 + 430} y={770} w={400} text="harga pantas cara 2" size={30} align="left" color={GOLD} />
        <Label x={Z.x0 + 430} y={812} w={400} text={rp(d.hasil)} size={fit(rp(d.hasil), 400, 78)} weight={900} color={GOLD} align="left" />
      </div>
    </>
  );
};

// ------------------------------------------------------------------ hw_bar: satu cara dengan batang (dipakai FCFE bank)
export const HwBar: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const t0 = at(caps, 0); const g = prog(t, t0 + 0.3, t0 + 1.3);
  return (
    <>
      <Judul t={t} teks={d.judul} sub={d.sub} />
      <Kartu x={Z.x0} y={380} w={VW} h={620} k={springAt(t, t0, fps, {damping: 18})} />
      <Label x={Z.x0} y={470} w={VW} text={d.ket ?? ''} size={fit(d.ket ?? '', VW - 80, 32, 24, 0.56)} />
      <div style={{position: 'absolute', left: Z.x0 + 80, top: 600, width: (VW - 160) * g, height: 90, borderRadius: 16, background: `linear-gradient(90deg, ${TEAL}99, ${TEAL})`}} />
      <Label x={Z.x0} y={760} w={VW} text={rp(d.hasil * g)} size={110} weight={900} color={GOLD} o={Math.min(1, g * 2)} />
    </>
  );
};

// ------------------------------------------------------------------ hw_garis: garis bilangan, harga kini vs cara 1/2 vs wajar, pita selisih
export const HwGaris: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const t0 = at(caps, 0), t1 = at(caps, 1);
  const vals = [d.harga, d.cara1, d.cara2, d.wajar]; const lo = Math.min(...vals) * 0.85, hi = Math.max(...vals) * 1.12;
  const x0 = Z.x0 + 50, x1 = Z.x1 - 50; const X = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  const kLine = prog(t, t0, t0 + 0.6); const kW = springAt(t, t0 + 0.9, fps); const kBand = prog(t, t1, t1 + 0.8);
  const y = 700; const xa = X(d.harga), xb = X(d.wajar); const bawah = d.wajar > d.harga;
  // label dua titik yang berdekatan disebar: yang kiri rata kanan ke titiknya, yang kanan rata kiri
  const sisi = (v: number, lain: number): 'kiri' | 'kanan' | 'tengah' => (Math.abs(X(v) - X(lain)) > 300 ? 'tengah' : v <= lain ? 'kiri' : 'kanan');
  const lx = (v: number, s: string) => (s === 'kiri' ? X(v) - 300 + 24 : s === 'kanan' ? X(v) - 24 : X(v) - 160);
  const pin = (v: number, col: string, lab: string, teks: string, k: number, atas: boolean, besar = false, s: 'kiri' | 'kanan' | 'tengah' = 'tengah') => (
    <div style={{opacity: Math.min(1, k * 1.5)}}>
      <div style={{position: 'absolute', left: X(v) - (besar ? 18 : 11), top: y - (besar ? 18 : 11), width: besar ? 36 : 22, height: besar ? 36 : 22,
        borderRadius: besar ? 6 : 11, transform: besar ? 'rotate(45deg)' : undefined, background: col, boxShadow: `0 0 ${besar ? 26 : 12}px ${col}`}} />
      <Label x={s === 'tengah' ? lx(v, s) : lx(v, s)} y={atas ? y - (besar ? 150 : 120) : y + 40} w={s === 'tengah' ? 320 : 300} text={lab} size={28}
        align={s === 'kiri' ? 'right' : s === 'kanan' ? 'left' : 'center'} color={col === C.dim ? C.sub : col} />
      <Label x={lx(v, s)} y={atas ? y - (besar ? 112 : 84) : y + 76} w={s === 'tengah' ? 320 : 300} text={teks} size={besar ? 46 : 36} weight={900}
        align={s === 'kiri' ? 'right' : s === 'kanan' ? 'left' : 'center'} color={col === C.dim ? C.sub : col} />
    </div>
  );
  const pct = Math.round(Math.abs(1 - d.harga / d.wajar) * 100);
  return (
    <>
      <Judul t={t} teks={d.judul} sub={d.sub} />
      <Kartu x={Z.x0} y={380} w={VW} h={620} k={springAt(t, t0, fps, {damping: 18})} />
      <div style={{position: 'absolute', left: Math.min(xa, xb), top: y - 60, width: Math.abs(xb - xa) * kBand, height: 120, borderRadius: 14,
        background: bawah ? 'rgba(45,212,191,0.14)' : 'rgba(232,181,74,0.14)', transformOrigin: 'left'}} />
      <div style={{position: 'absolute', left: x0, top: y - 2, width: (x1 - x0) * kLine, height: 4, background: 'rgba(255,255,255,0.22)', borderRadius: 2}} />
      {pin(d.cara1, C.dim, d.lab1 ?? 'cara 1', rp(d.cara1), prog(t, t0 + 0.3, t0 + 0.6), false, false, sisi(d.cara1, d.cara2))}
      {pin(d.cara2, C.dim, d.lab2 ?? 'cara 2', rp(d.cara2), prog(t, t0 + 0.5, t0 + 0.8), false, false, sisi(d.cara2, d.cara1))}
      {pin(d.harga, BLUE, 'harga kini', rp(d.harga), prog(t, t0 + 0.1, t0 + 0.4), true, false, sisi(d.harga, d.wajar))}
      {pin(d.wajar, bawah ? TEAL : GOLD, 'harga wajar', rp(d.wajar), kW, true, true, sisi(d.wajar, d.harga))}
      <div style={{position: 'absolute', left: Z.x0, top: 900, width: VW, textAlign: 'center', fontFamily: FONT, opacity: kBand,
        transform: `scale(${interpolate(kBand, [0, 1], [0.9, 1])})`}}>
        <span style={{fontSize: 44, fontWeight: 900, color: bawah ? TEAL : GOLD}}>{pct}%</span>
        <span style={{fontSize: 36, fontWeight: 700, color: C.text}}>{bawah ? ' di bawah harga wajar' : ' di atas harga wajar'}</span>
      </div>
    </>
  );
};

export const HW = {hw_hook: HwHook, hw_roe: HwRoe, hw_per: HwPer, hw_bar: HwBar, hw_garis: HwGaris};
export const CXHW = CX;
