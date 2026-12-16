// Gaya sinematik "gimana kalau" (uji 12 Des 2026, permintaan pemilik): gambar realistis per adegan dengan gerak kamera pelan
// (zoom + geser), warna hangat, vignette dan grain, label kecil pada benda, dan penanda angka premis yang tetap di kiri atas.
// Gambar dibuat pipeline/gambar.py (Cloudflare Workers AI) dan disimpan di public/<dir>/<img>.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, Cap, FONT, XFADE, Z, springAt} from './kit';

export type SAdegan = {img: string; gerak?: 'masuk' | 'keluar' | 'kiri' | 'kanan'; label?: {t: string; x: number; y: number; at?: number}[]};
export type SSpec = {dir: string; adegan: SAdegan[]; ticker?: {label: string; nilai: string; sub?: string}};

const W = 1080, H = 1920;

const Gambar: React.FC<{dir: string; a: SAdegan; tl: number; dur: number}> = ({dir, a, tl, dur}) => {
  const p = Math.min(1, Math.max(0, tl / Math.max(1, dur + XFADE)));
  const g = a.gerak ?? 'masuk';
  const s = g === 'keluar' ? 1.16 - 0.12 * p : 1.04 + 0.12 * p;
  const dx = g === 'kiri' ? 40 - 80 * p : g === 'kanan' ? -40 + 80 * p : 0;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#0B0B0B'}}>
      <Img src={staticFile(`${dir}/${a.img}`)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, objectFit: 'cover',
        transform: `translateX(${dx}px) scale(${s})`, transformOrigin: '50% 45%'}} />
    </AbsoluteFill>
  );
};

/** Lapisan latar: gambar per adegan dengan potong silang, lalu warna hangat, vignette, grain. */
export const SinemaLayer: React.FC<{v: SSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, durs, t}) => (
  <AbsoluteFill>
    {starts.map((st, i) => {
      const tl = t - st; const a = v.adegan[Math.min(i, v.adegan.length - 1)];
      if (tl < -0.01 || tl > durs[i] + XFADE) return null;
      const o = i === 0 ? 1 : Math.min(1, tl / XFADE);
      return <AbsoluteFill key={i} style={{opacity: o}}><Gambar dir={v.dir} a={a} tl={tl} dur={durs[i]} /></AbsoluteFill>;
    })}
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(255,170,90,0.10) 0%, rgba(0,0,0,0) 40%, rgba(20,10,0,0.25) 100%)', mixBlendMode: 'soft-light'}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 75% 60% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.55) 78%, rgba(0,0,0,0.7) 100%)'}} />
    <Img src={staticFile('grain.png')} style={{position: 'absolute', width: W, height: H, opacity: 0.3}} />
  </AbsoluteFill>
);

/** Penanda angka premis, tetap di kiri atas sepanjang reel. */
export const Ticker: React.FC<{tk: SSpec['ticker']; t: number; fps: number}> = ({tk, t, fps}) => {
  if (!tk || !tk.nilai) return null;  // penanda tanpa nilai tidak ditampilkan (16 Des 2026: label kosong membuat render crash)
  const k = springAt(t, 0.3, fps);
  return (
    <div style={{position: 'absolute', left: Z.x0, top: Z.y0 + 10, padding: '14px 22px', borderRadius: 18, background: 'rgba(10,10,12,0.62)',
      border: '1.5px solid rgba(255,255,255,0.16)', backdropFilter: 'blur(10px)', fontFamily: FONT, opacity: k, transform: `translateY(${(1 - k) * -20}px)`}}>
      <div style={{fontSize: 24, fontWeight: 700, color: 'rgba(255,255,255,0.7)', letterSpacing: 1}}>{(tk.label || '').toUpperCase()}</div>
      <div style={{fontSize: 58, fontWeight: 900, color: '#FFB547', letterSpacing: -1, lineHeight: 1.05}}>{tk.nilai}</div>
      {tk.sub && <div style={{fontSize: 22, fontWeight: 600, color: 'rgba(255,255,255,0.6)'}}>{tk.sub}</div>}
    </div>
  );
};

/** Isi adegan sinema: label kecil pada benda (koordinat 0-1 dari layar), muncul bertahap. */
export const SinemaLabel: React.FC<{d: SAdegan; t: number; fps: number; caps: Cap[]}> = ({d, t, fps, caps}) => (
  <AbsoluteFill>
    {(d.label || []).map((l, i) => {
      const at = l.at ?? (caps[Math.min(i, caps.length - 1)]?.at ?? 0) + 0.3;
      const k = springAt(t, at, fps); if (t < at - 0.05) return null;
      const x = Math.min(Z.x1 - 40, Math.max(Z.x0, l.x * W)), y = Math.min(Z.y1, Math.max(Z.y0 + 170, l.y * H));
      return (
        <div key={i} style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${0.85 + 0.15 * k})`, opacity: k,
          background: 'rgba(12,12,14,0.78)', color: C.text, fontFamily: FONT, fontSize: 34, fontWeight: 700, padding: '8px 18px', borderRadius: 12,
          border: '1.5px solid rgba(255,255,255,0.22)', whiteSpace: 'nowrap', boxShadow: '0 8px 20px rgba(0,0,0,0.45)'}}>{l.t}</div>
      );
    })}
  </AbsoluteFill>
);
