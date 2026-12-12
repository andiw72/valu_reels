// EKSPERIMEN (cabang eksperimen-skill, 13 Des 2026): versi "sesudah" untuk uji banding skill desain (impeccable craft-floor,
// taste-skill, ui-ux-pro-max). Tidak dipakai produksi. Prinsip yang diterapkan:
// - tanpa panel kaca/blur dekoratif dan tanpa kotak bersarang: teks langsung di atas gambar dengan scrim gradasi (kontras >= 4.5:1);
// - tanpa kicker/eyebrow di atas judul; hierarki dari ukuran dan ketebalan, angka tabular;
// - satu gerak utama per adegan (penanda harga bergeser di penggaris nilai), ease-out eksponensial;
// - tiga angka di satu skala (penggaris) agar jaraknya terbaca, bukan tiga bar terpisah.
import React from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {C, FONT, Z} from './kit';

const MINT = '#2FC98E', AMBER = '#F5B547', BIRU = '#7FA8E6';
const out = Easing.bezier(0.16, 1, 0.3, 1);
const k = (t: number, a: number, d = 0.7) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: out});
const rp = (v: number) => 'Rp' + Math.round(v).toLocaleString('id-ID');

export const Scrim: React.FC = () => (
  <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(4,10,20,0.88) 0%, rgba(4,10,20,0.72) 38%, rgba(4,10,20,0.35) 62%, rgba(4,10,20,0.8) 100%)'}} />
);

export const BukaKode: React.FC<{d: any; t: number}> = ({d, t}) => {
  const a = k(t, 0.05), b = k(t, 0.35), c = k(t, 0.8);
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Scrim />
      <div style={{position: 'absolute', left: Z.x0, top: Z.y0 + 40, opacity: a, transform: `translateY(${(1 - a) * 24}px)`,
        fontSize: 220, fontWeight: 900, letterSpacing: '-0.04em', color: C.text, lineHeight: 0.9}}>{d.kode}</div>
      <div style={{position: 'absolute', left: Z.x0 + 6, top: Z.y0 + 300, opacity: b, fontSize: 104, fontWeight: 800, color: C.text,
        fontVariantNumeric: 'tabular-nums', letterSpacing: '-0.02em'}}>{rp(d.harga)}</div>
      <div style={{position: 'absolute', left: Z.x0 + 8, top: Z.y0 + 430, opacity: c, fontSize: 34, fontWeight: 600, color: 'rgba(235,242,250,0.82)', maxWidth: 820}}>
        {d.konteks}</div>
    </AbsoluteFill>
  );
};

export const KartuGaris: React.FC<{d: any; t: number}> = ({d, t}) => {
  const vals = [d.harga, d.wajar, d.band].filter((x: number) => x > 0);
  const lo = Math.min(...vals) * 0.75, hi = Math.max(...vals) * 1.12;
  const x0 = Z.x0 + 20, x1 = Z.x1 - 20, y = Z.y0 + 470;
  const pos = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  const garis = k(t, 0.1, 0.8), m1 = k(t, 0.6), m2 = k(t, 1.6), m3 = k(t, 3.0);
  const tanda = [
    {v: d.wajar, lab: 'wajar model', warna: AMBER, p: m2, atas: true},
    {v: d.band, lab: 'rata-rata 5 tahun', warna: BIRU, p: m3, atas: true},
  ].filter((x) => x.v > 0);
  const hx = interpolate(m1, [0, 1], [x0, pos(d.harga)]);
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Scrim />
      <div style={{position: 'absolute', left: Z.x0, top: Z.y0 + 40, fontSize: 64, fontWeight: 800, color: C.text, letterSpacing: '-0.02em', lineHeight: 1.05,
        opacity: k(t, 0)}}>Satu harga,<br />dua ukuran wajar</div>
      <div style={{position: 'absolute', left: Z.x0, top: Z.y0 + 205, fontSize: 30, fontWeight: 600, color: 'rgba(235,242,250,0.7)', opacity: k(t, 0.2)}}>
        {d.kode} · data {d.asof}</div>
      <div style={{position: 'absolute', left: x0, top: y, width: (x1 - x0) * garis, height: 4, borderRadius: 2, background: 'rgba(235,242,250,0.45)'}} />
      {tanda.map((m, i) => (
        <div key={i} style={{position: 'absolute', left: pos(m.v), top: y - 150, transform: 'translateX(-50%)', opacity: m.p, textAlign: 'center'}}>
          <div style={{fontSize: 44, fontWeight: 800, color: m.warna, fontVariantNumeric: 'tabular-nums'}}>{rp(m.v)}</div>
          <div style={{fontSize: 26, fontWeight: 600, color: 'rgba(235,242,250,0.78)', marginTop: 2}}>{m.lab}</div>
          <div style={{width: 3, height: 52, background: m.warna, margin: '10px auto 0', borderRadius: 2}} />
        </div>
      ))}
      <div style={{position: 'absolute', left: hx, top: y - 14, transform: 'translateX(-50%)', opacity: m1}}>
        <div style={{width: 32, height: 32, borderRadius: 16, background: C.text, boxShadow: '0 4px 14px rgba(0,0,0,0.45)'}} />
      </div>
      <div style={{position: 'absolute', left: hx, top: y + 36, transform: 'translateX(-50%)', opacity: m1, textAlign: 'center'}}>
        <div style={{fontSize: 52, fontWeight: 900, color: C.text, fontVariantNumeric: 'tabular-nums'}}>{rp(d.harga)}</div>
        <div style={{fontSize: 26, fontWeight: 600, color: 'rgba(235,242,250,0.78)'}}>harga sekarang</div>
      </div>
    </AbsoluteFill>
  );
};
