// "Tangga harga" (20 Des 2026, pemilik: video aturan bursa terasa slideshow, "gitu-gitu aja, nggak bakal viral").
// Satu dunia gerak yang menyambung dari awal sampai akhir (bukan panel ganti panel): sumbu harga/persen vertikal, bola harga yang
// jatuh/naik dengan pantulan, lantai yang pecah, rem darurat, anak tangga yang melebar, zona warna, lencana angka, dan kata kinetik
// besar per babak. Kamera (rentang sumbu) bergerak di antara babak. Benturan menggetarkan layar. Semua angka dari spec (FAKTA).
import React from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {FONT, prog} from './kit';

type Lantai = {nilai: number; label: string; pecah?: boolean; warna?: string};
type Zona = {dari: number; ke: number; label: string; warna: string; langkah?: string};
type Anak = {dari: number; ke: number; anak: number};
type Bola2 = {dari: number; ke: number; label: string; lencana?: string; warna?: string};
export type TgBabak = {
  lihat: [number, number];           // rentang sumbu yang terlihat (bawah, atas)
  ke?: number;                       // posisi bola di akhir gerak babak ini
  gerak?: 'jatuh' | 'halus' | 'tangga';
  mulai?: number; lama?: number;     // detik relatif awal babak
  dari?: number;                     // posisi awal bola babak ini (bila tidak menyambung dari babak sebelumnya)
  lantai?: Lantai[]; rem?: Lantai[]; zona?: Zona[]; anak?: Anak[];
  kata?: string;                     // kata kinetik besar
  lencana?: {teks: string; warna?: string; mulai?: number};
  tahan?: {teks: string; mulai?: number; lama?: number};   // overlay jeda (cincin berputar + teks)
  kembar?: Bola2;                    // bola pembanding di kolom kanan
  rata?: Zona[];                     // daftar zona sama tinggi (kategori), bola disembunyikan
};
export type TgSpec = {judul: string; fmt: 'rp' | 'pct' | 'jt'; dari: number; babak: TgBabak[]; aksen?: string; label?: string};

const Y0 = 540, Y1 = 1010;           // area sumbu (di atas subtitle, di bawah kata kinetik)
const XB = 470, XK = 800;
const BR = 54;                       // jari-jari bola            // kolom bola utama dan pembanding
const MERAH = '#FF4D5E', HIJAU = '#21D19F', EMAS = '#F7B538';

const rp = (v: number) => 'Rp' + Math.round(v).toLocaleString('id-ID');
const fmtV = (fmt: string, v: number) => fmt === 'jt' ? 'Rp' + (Math.round(v / 1e5) / 10).toLocaleString('id-ID') + ' jt' : (fmt === 'pct' ? (v === 0 ? '0%' : `${v > 0 ? '+' : ''}${(Math.round(v * 10) / 10).toString().replace('.', ',')}%`) : rp(v));

function posisi(v: TgSpec, i: number, tl: number) {
  const b = v.babak[i]; const dari = b.dari ?? (i === 0 ? v.dari : (v.babak.slice(0, i).reverse().find((x) => x.ke !== undefined)?.ke ?? v.dari));
  const ke = b.ke ?? dari; const m = b.mulai ?? 0.5; const L = b.lama ?? 1.3;
  if (ke === dari || tl <= m) return {val: dari, mendarat: -1};
  if (b.gerak === 'tangga') {  // naik/turun per anak tangga: tiap langkah melompat cepat lalu diam sebentar
    const st = (b.anak?.[0]?.anak ?? 1); const n = Math.max(1, Math.round(Math.abs(ke - dari) / st));
    const f = Math.min(1, (tl - m) / L) * n; const k = Math.min(n, Math.floor(f)); const sub = k >= n ? 0 : Easing.out(Easing.back(1.6))(Math.min(1, (f - k) / 0.4));
    return {val: Math.min(n, k + sub) * st * Math.sign(ke - dari) + dari, mendarat: m + L};
  }
  const e = b.gerak === 'jatuh' ? Easing.bounce : Easing.inOut(Easing.cubic);
  const p = interpolate(tl, [m, m + L], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
  return {val: dari + (ke - dari) * p, mendarat: b.gerak === 'jatuh' ? m + L * 0.36 : m + L};
}

function rentang(v: TgSpec, i: number, tl: number): [number, number] {
  const a = i === 0 ? v.babak[0].lihat : v.babak[i - 1].lihat; const b = v.babak[i].lihat;
  const p = interpolate(tl, [0, 0.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  return [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p];
}

export const TanggaLayer: React.FC<{v: TgSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, durs, t}) => {
  let i = 0; for (let k = 0; k < starts.length; k++) if (t >= starts[k] - 1e-6) i = k;
  i = Math.min(i, v.babak.length - 1);
  const b = v.babak[i]; const tl = t - starts[i]; const dur = durs[i] ?? 3;
  const aks = v.aksen ?? EMAS;
  const [lo, hi] = rentang(v, i, tl); const bola = !b.rata;
  const y = (x: number) => Y1 - ((x - lo) / (hi - lo || 1)) * (Y1 - Y0);
  const {val, mendarat} = posisi(v, i, tl);
  // getar layar: lantai pecah dan bola mendarat
  const pecahT = (b.mulai ?? 0.5) - 0.05;
  const kejut = (x: number) => (tl >= x && tl < x + 0.4 ? (1 - (tl - x) / 0.4) : 0);
  const g = Math.max(b.lantai?.some((l) => l.pecah) ? kejut(pecahT) : 0, mendarat > 0 ? kejut(mendarat) * 0.8 : 0, b.tahan ? kejut(b.tahan.mulai ?? 1.6) * 0.6 : 0);
  const sx = Math.sin(t * 91) * 14 * g, sy = Math.cos(t * 77) * 10 * g;
  const kk = prog(tl, 0.05, 0.42, Easing.out(Easing.back(2)));
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 38%, #142238 0%, #0A0F1A 55%, #05070C 100%)', overflow: 'hidden', fontFamily: FONT}}>
      {/* kisi halus bergerak pelan ikut kamera */}
      <AbsoluteFill style={{opacity: 0.18, backgroundImage: 'linear-gradient(rgba(255,255,255,0.08) 1px, transparent 1px)',
        backgroundSize: '100% 60px', backgroundPositionY: `${(lo * 37) % 60}px`}} />
      {!b.rata && <div style={{position: 'absolute', top: 600, width: '100%', textAlign: 'center', color: '#fff', opacity: 0.05, fontSize: Math.min(300, 1500 / Math.max(3, fmtV(v.fmt, val).length)), fontWeight: 900,
        letterSpacing: -12, fontVariantNumeric: 'tabular-nums'}}>{fmtV(v.fmt, val)}</div>}
      <AbsoluteFill style={{transform: `translate(${sx}px, ${sy}px) scale(${1 + 0.035 * Math.min(1, tl / Math.max(1, dur))})`}}>
        {/* judul kecil + kata kinetik */}
        <div style={{position: 'absolute', top: 250, width: '100%', textAlign: 'center', color: 'rgba(255,255,255,0.55)', fontSize: 30, fontWeight: 700,
          letterSpacing: 6, textTransform: 'uppercase'}}>{v.judul}</div>
        {b.kata && <div style={{position: 'absolute', top: 300, left: 90, right: 90, textAlign: 'center', color: '#fff', fontSize: b.kata.length > 14 ? 84 : 110,
          fontWeight: 900, lineHeight: 1.0, letterSpacing: -1, opacity: Math.min(1, kk * 1.6), filter: `blur(${(1 - Math.min(1, kk)) * 8}px)`,
          transform: `scale(${1.9 - 0.9 * Math.min(1, kk)})`, textShadow: `0 0 40px ${aks}55`}}>{b.kata}</div>}
        {/* zona warna */}
        {(b.zona ?? []).map((z, k) => {
          const ya = y(z.ke), yb = y(z.dari); const top = Math.max(Y0 - 30, Math.min(ya, yb)), bot = Math.min(Y1 + 30, Math.max(ya, yb));
          if (bot <= top) return null; const o = prog(tl, 0.3 + k * 0.25, 0.7 + k * 0.25);
          return <React.Fragment key={'z' + k}>
            <div style={{position: 'absolute', left: 150, right: 150, top, height: bot - top, background: z.warna + '26', borderTop: `2px solid ${z.warna}88`, opacity: o}} />
            <div style={{position: 'absolute', left: 160, top: (top + bot) / 2 - 22, color: z.warna, fontSize: 34, fontWeight: 800, opacity: o}}>{z.label}</div>
          </React.Fragment>;
        })}
        {/* anak tangga */}
        {(b.anak ?? []).flatMap((a, k) => {
          const n = Math.floor((a.ke - a.dari) / a.anak); if (n > 80 || n < 1) return [];
          return Array.from({length: n + 1}, (_, j) => {
            const vv = a.dari + j * a.anak; const yy = y(vv); if (yy < Y0 - 40 || yy > Y1 + 40) return null;
            const o = prog(tl, 0.2 + j * 0.02, 0.5 + j * 0.02);
            return <div key={`a${k}-${j}`} style={{position: 'absolute', left: XB - 230, width: 460, top: yy - 4, height: 8, borderRadius: 4,
              background: `linear-gradient(90deg, transparent, ${aks}, transparent)`, opacity: o * 0.85}} />;
          });
        })}
        {/* rel sumbu */}
        <div style={{position: 'absolute', left: XB - 3, top: Y0 - 60, width: 6, height: Y1 - Y0 + 120, background: 'linear-gradient(transparent, rgba(255,255,255,0.18), transparent)'}} />
        {/* lantai (bisa pecah) */}
        {(b.lantai ?? []).map((l, k) => {
          const yy = y(l.nilai); const col = l.warna ?? aks; const p = l.pecah ? prog(tl, pecahT, pecahT + 0.9, Easing.in(Easing.quad)) : 0;
          const half = (sgn: number) => <div style={{position: 'absolute', left: sgn < 0 ? 110 : XB, width: sgn < 0 ? XB - 110 : 970 - XB, top: yy - 9, height: 18, borderRadius: 9,
            background: col, boxShadow: `0 0 26px ${col}`, opacity: 1 - p,
            transform: `translate(${sgn * 120 * p}px, ${420 * p * p}px) rotate(${sgn * 28 * p}deg)`}} />;
          return <React.Fragment key={'l' + k}>
            {half(-1)}{half(1)}
            <div style={{position: 'absolute', right: 110, top: yy - 66, color: col, fontSize: 44, fontWeight: 900, opacity: 1 - p}}>{l.label}</div>
            {l.pecah && p > 0 && p < 1 && Array.from({length: 10}, (_, j) => (
              <div key={j} style={{position: 'absolute', left: XB - 20 + Math.sin(j * 7.3) * 200 * p, top: yy + 300 * p * p * (0.5 + (j % 3) / 3) - Math.cos(j) * 60 * p,
                width: 14, height: 14, borderRadius: 3, background: col, opacity: 1 - p, transform: `rotate(${j * 40 + 300 * p}deg)`}} />))}
          </React.Fragment>;
        })}
        {/* rem darurat */}
        {b.rata && b.rata.map((z, k) => {
          const h = (Y1 - Y0 + 60) / b.rata!.length; const top = Y1 + 30 - (k + 1) * h; const o = prog(tl, 0.2 + k * 0.22, 0.5 + k * 0.22);
          return <div key={'q' + k} style={{position: 'absolute', left: 110, right: 110, top: top + 6, height: h - 12, borderRadius: 12, background: z.warna + '30',
            border: `2px solid ${z.warna}AA`, opacity: o, transform: `translateX(${(1 - o) * -80}px)`, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 34px'}}>
            <span style={{color: 'rgba(255,255,255,0.85)', fontSize: 34, fontWeight: 700}}>{z.label}</span>
            <span style={{color: z.warna, fontSize: 52, fontWeight: 900}}>{z.langkah}</span></div>;
        })}
        {(b.rem ?? []).map((r, k) => {
          const yy = y(r.nilai); const o = prog(tl, 0.15 + k * 0.3, 0.5 + k * 0.3);
          return <React.Fragment key={'r' + k}>
            <div style={{position: 'absolute', left: 150, right: 150, top: yy - 5, height: 10, opacity: o,
              background: `repeating-linear-gradient(90deg, ${MERAH} 0 34px, #3A0A10 34px 54px)`, boxShadow: `0 0 18px ${MERAH}99`}} />
            <div style={{position: 'absolute', right: 150, top: yy - 56, color: MERAH, fontSize: 40, fontWeight: 900, opacity: o}}>{r.label}</div>
          </React.Fragment>;
        })}
        {/* bola utama + jejak + label nilai */}
        {bola && [0.12, 0.08, 0.04].map((d, k) => {
          const pv = posisi(v, i, tl - d).val; return <div key={'j' + k} style={{position: 'absolute', left: XB - BR + k * 6, top: y(pv) - 2 * BR + k * 6, width: 2 * BR - k * 12, height: 2 * BR - k * 12,
            borderRadius: '50%', background: aks, opacity: 0.12 + k * 0.08}} />;
        })}
        {bola && <div style={{position: 'absolute', left: XB - BR, top: y(val) - 2 * BR, width: 2 * BR, height: 2 * BR, borderRadius: '50%',
          background: `radial-gradient(circle at 35% 30%, #fff, ${aks} 45%, ${aks}AA)`, boxShadow: `0 0 50px ${aks}, 0 10px 30px rgba(0,0,0,0.6)`}} />}
        {bola && <div style={{position: 'absolute', left: XB - 420, width: 340, textAlign: 'right', top: y(val) - 92, color: '#fff', fontSize: 64, fontWeight: 900,
          fontVariantNumeric: 'tabular-nums'}}>{fmtV(v.fmt, val)}</div>}
        {bola && v.label && <div style={{position: 'absolute', left: XB - 420, width: 340, textAlign: 'right', top: y(val) - 128, color: 'rgba(255,255,255,0.6)', fontSize: 26, fontWeight: 700}}>{v.label}</div>}
        {/* bola pembanding */}
        {b.kembar && (() => {
          const kb = b.kembar; const p = interpolate(tl, [(b.mulai ?? 0.5) + 0.2, (b.mulai ?? 0.5) + 1.4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bounce});
          const vv = kb.dari + (kb.ke - kb.dari) * p; const col = kb.warna ?? '#B98CFF'; /* ungu: beda dari aksen bola utama */ const o = prog(tl, 0, 0.4);
          return <>
            <div style={{position: 'absolute', left: XK - 44, top: y(vv) - 88, width: 88, height: 88, borderRadius: '50%', opacity: o,
              background: `radial-gradient(circle at 35% 30%, #fff, ${col} 45%, ${col}AA)`, boxShadow: `0 0 40px ${col}`}} />
            <div style={{position: 'absolute', left: XK + 60, top: y(vv) - 84, color: '#fff', fontSize: 56, fontWeight: 900, opacity: o}}>{fmtV(v.fmt, vv)}</div>
            <div style={{position: 'absolute', left: XK - 60, width: 120, textAlign: 'center', top: Y1 + 20, color: 'rgba(255,255,255,0.6)', fontSize: 30, fontWeight: 700, opacity: o}}>{kb.label}</div>
            {kb.lencana && <div style={{position: 'absolute', left: XK - 90, top: y(vv) + 10, color: col, fontSize: 96, fontWeight: 900,
              transform: `scale(${prog(tl, (b.mulai ?? 0.5) + 1.2, (b.mulai ?? 0.5) + 1.5, Easing.out(Easing.back(3)))})`, transformOrigin: 'left center'}}>{kb.lencana}</div>}
          </>;
        })()}
        {/* lencana angka besar */}
        {b.lencana && (() => {
          const m = b.lencana.mulai ?? ((b.mulai ?? 0.5) + (b.lama ?? 1.3) * 0.6); const k = prog(tl, m, m + 0.35, Easing.out(Easing.back(3)));
          const col = b.lencana.warna ?? MERAH;
          return <div style={{position: 'absolute', ...(b.kembar ? {left: XB - 130} : {right: 100, textAlign: 'right' as const}), top: b.kembar ? y(val) + 10 : (y(val) > 780 ? 620 : 820), color: col, fontSize: b.kembar ? 96 : 150, fontWeight: 900,
            letterSpacing: -3, transform: `scale(${k})`, transformOrigin: b.kembar ? 'left center' : 'right center', textShadow: `0 0 50px ${col}88`}}>{b.lencana.teks}</div>;
        })()}
      </AbsoluteFill>
      {/* jeda: layar membeku, cincin berputar */}
      {b.tahan && (() => {
        const m = b.tahan.mulai ?? 1.6; const L = b.tahan.lama ?? Math.max(1.2, dur - m - 0.3); const o = prog(tl, m, m + 0.3);
        const p = Math.min(1, Math.max(0, (tl - m) / L));
        return <AbsoluteFill style={{background: `rgba(5,8,14,${0.62 * o})`, opacity: o}}>
          <svg width={420} height={420} style={{position: 'absolute', left: 330, top: 470}}>
            <circle cx={210} cy={210} r={180} stroke="rgba(255,255,255,0.12)" strokeWidth={22} fill="none" />
            <circle cx={210} cy={210} r={180} stroke={MERAH} strokeWidth={22} fill="none" strokeLinecap="round"
              strokeDasharray={`${2 * Math.PI * 180}`} strokeDashoffset={`${2 * Math.PI * 180 * p}`} transform="rotate(-90 210 210)" />
          </svg>
          <div style={{position: 'absolute', top: 620, width: '100%', textAlign: 'center', color: '#fff', fontSize: 64, fontWeight: 900}}>{b.tahan.teks}</div>
          <div style={{position: 'absolute', top: 400, width: '100%', textAlign: 'center', color: MERAH, fontSize: 40, fontWeight: 900, letterSpacing: 8}}>PERDAGANGAN BERHENTI</div>
        </AbsoluteFill>;
      })()}
      {/* vinyet */}
      <AbsoluteFill style={{background: 'radial-gradient(100% 70% at 50% 45%, transparent 60%, rgba(0,0,0,0.55) 100%)', pointerEvents: 'none'}} />
    </AbsoluteFill>
  );
};
