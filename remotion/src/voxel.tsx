// Adegan voxel 2.5D (10 Des 2026): latar gambar voxel + tokoh potongan (PNG alfa) yang dianimasikan terpisah.
// Gerak: kamera maju/geser pelan, paralaks (tokoh bergeser lebih jauh dari latar), napas, goyang, ganti pose per kalimat
// dengan lompatan kecil, tokoh "bicara" bergoyang lebih cepat, hujan di jendela, lampu berkedip, kilau, debu cahaya.
// Angka tetap dari template data (tpl.tsx) di atas panel gelap. Tanpa CSS filter (aturan checklist).
import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile} from 'remotion';
import {C, Cap, FONT, H, W, Z, prog, springAt} from './kit';

export type VTokoh = {id: string; pose: string[]; x: number; kaki: number; h: number; masuk?: number; bicara?: boolean; balik?: boolean; kilau?: boolean};
export type VAdegan = {bg: string; panel?: boolean; tokoh: VTokoh[]; kamera?: 'maju' | 'kiri' | 'kanan'};
export type VSpec = {dir: string; adegan: VAdegan[]};

// angka acak tetap (deterministik per indeks)
const rnd = (i: number, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };

const kameraAt = (a: VAdegan, tl: number, dur: number) => {
  const p = Math.min(1, Math.max(0, tl / Math.max(0.1, dur)));
  const s = 1.06 + 0.07 * p;
  const dx = a.kamera === 'kiri' ? -28 * p : a.kamera === 'kanan' ? 28 * p : 0;
  return {s, dx, dy: -18 * p};
};

const Hujan: React.FC<{t: number; y1?: number}> = ({t, y1 = 980}) => (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 0.32}}>
    {Array.from({length: 90}, (_, i) => {
      const x = rnd(i) * W; const sp = 900 + rnd(i, 2) * 700; const len = 26 + rnd(i, 3) * 40;
      const y = ((rnd(i, 4) * y1 + t * sp) % (y1 + len)) - len;
      return <line key={i} x1={x} y1={y} x2={x - len * 0.12} y2={y + len} stroke="#BFD7FF" strokeWidth={1.6 + rnd(i, 5) * 1.4} strokeLinecap="round" />;
    })}
  </svg>
);

const Debu: React.FC<{t: number}> = ({t}) => (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
    {Array.from({length: 26}, (_, i) => {
      const x = (rnd(i, 7) * W + Math.sin(t * 0.4 + i) * 30) % W; const y = (rnd(i, 8) * H - t * (12 + rnd(i, 9) * 18) + H * 2) % H;
      const o = 0.25 + 0.35 * (0.5 + 0.5 * Math.sin(t * 1.7 + i * 2.1));
      return <circle key={i} cx={x} cy={y} r={1.8 + rnd(i, 10) * 2.6} fill="#FFE3A3" opacity={o} />;
    })}
  </svg>
);

const Bintang: React.FC<{x: number; y: number; r: number; o: number; rot: number}> = ({x, y, r, o, rot}) => (
  <path transform={`translate(${x} ${y}) rotate(${rot}) scale(${r})`} opacity={o} fill="#FFD66B"
    d="M0,-1 C0.12,-0.12 0.12,-0.12 1,0 C0.12,0.12 0.12,0.12 0,1 C-0.12,0.12 -0.12,0.12 -1,0 C-0.12,-0.12 -0.12,-0.12 0,-1 Z" />
);

const Kilau: React.FC<{t: number; cx: number; cy: number; rad: number}> = ({t, cx, cy, rad}) => (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
    {Array.from({length: 6}, (_, i) => {
      const a = rnd(i, 12) * Math.PI * 2; const d = rad * (0.75 + rnd(i, 13) * 0.5);
      const ph = (t * (0.6 + rnd(i, 14) * 0.5) + rnd(i, 15)) % 1; const o = Math.sin(ph * Math.PI);
      return <Bintang key={i} x={cx + Math.cos(a) * d} y={cy + Math.sin(a) * d * 0.8} r={14 + 22 * o} o={o * 0.95} rot={ph * 40} />;
    })}
  </svg>
);

const poseAt = (tk: VTokoh, caps: Cap[], tl: number) => {
  let i = 0; caps.forEach((c, k) => { if (tl >= c.at - 0.05) i = k; });
  const idx = Math.min(tk.pose.length - 1, i);
  const ganti = idx > 0 ? caps[Math.min(idx, caps.length - 1)].at - 0.05 : (tk.masuk ?? 0);
  return {img: tk.pose[idx], ganti};
};

const Tokoh: React.FC<{tk: VTokoh; dir: string; caps: Cap[]; tl: number; fps: number; cam: {s: number; dx: number; dy: number}; urut: number}> = ({tk, dir, caps, tl, fps, cam, urut}) => {
  const masuk = tk.masuk ?? 0.05 + urut * 0.15;
  if (tl < masuk) return null;
  const kIn = spring({frame: Math.round((tl - masuk) * fps), fps, config: {damping: 11, stiffness: 150, mass: 0.7}});
  const {img, ganti} = poseAt(tk, caps, tl);
  const kPose = ganti > masuk + 0.01 ? spring({frame: Math.round((tl - ganti) * fps), fps, config: {damping: 10, stiffness: 190, mass: 0.6}}) : 1;
  const ngomong = tk.bicara && caps.some((c) => tl >= c.at && tl < c.at + c.sp);
  const nap = Math.sin((tl * 2 * Math.PI) / 2.6 + urut);
  const sy = 1 + 0.014 * nap + (ngomong ? 0.012 * Math.sin(tl * 17) : 0) + (1 - kPose) * -0.08;
  const sx = 1 - 0.006 * nap + (1 - kPose) * 0.05;
  const rot = 1.3 * Math.sin(tl * 1.25 + urut * 1.7) + (ngomong ? 1.2 * Math.sin(tl * 6.3) : 0);
  const hop = -(1 - kPose) * 40 - (1 - kIn) * 260;
  // paralaks: tokoh ikut kamera 1,5x lebih jauh dari latar (lebih dekat ke kamera)
  const px = cam.dx * 1.5, py = cam.dy * 1.5;
  const w = tk.h; // gambar dipotong rapat; lebar mengikuti rasio asli (objectFit contain di kotak persegi h x h)
  return (
    <>
      <div style={{position: 'absolute', left: tk.x - tk.h * 0.28 + px, top: tk.kaki - 18 + py, width: tk.h * 0.56, height: 36, borderRadius: '50%',
        background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 70%)', opacity: kIn}} />
      <Img src={staticFile(`${dir}/${img}.png`)} style={{position: 'absolute', left: tk.x - w / 2 + px, top: tk.kaki - tk.h + py + hop, width: w, height: tk.h,
        objectFit: 'contain', objectPosition: '50% 100%', transformOrigin: '50% 100%',
        transform: `scale(${(tk.balik ? -1 : 1) * sx * (0.85 + 0.15 * kIn)}, ${sy * (0.85 + 0.15 * kIn)}) rotate(${rot}deg)`, opacity: Math.min(1, kIn * 2)}} />
      {tk.kilau && <Kilau t={tl} cx={tk.x + px} cy={tk.kaki - tk.h * 0.55 + py} rad={tk.h * 0.62} />}
    </>
  );
};

/** Latar + tokoh + efek untuk satu adegan (waktu lokal tl). */
export const VoxelAdegan: React.FC<{v: VSpec; a: VAdegan; caps: Cap[]; tl: number; dur: number; fps: number}> = ({v, a, caps, tl, dur, fps}) => {
  const cam = kameraAt(a, tl, dur);
  const kedip = 0.5 + 0.5 * Math.sin(tl * 2.1) * Math.sin(tl * 0.7 + 1.3);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#0A1224'}}>
      <AbsoluteFill style={{transform: `translate(${cam.dx}px, ${cam.dy}px) scale(${cam.s})`, transformOrigin: '50% 45%'}}>
        <Img src={staticFile(`${v.dir}/${a.bg}.png`)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, objectFit: 'cover'}} />
        <Hujan t={tl} />
      </AbsoluteFill>
      {/* cahaya lampu hangat berdenyut */}
      <AbsoluteFill style={{background: `radial-gradient(ellipse 60% 40% at 70% 62%, rgba(255,190,90,${0.10 + 0.07 * kedip}) 0%, rgba(255,190,90,0) 70%)`}} />
      {a.tokoh.map((tk, i) => <Tokoh key={tk.id} tk={tk} dir={v.dir} caps={caps} tl={tl} fps={fps} cam={cam} urut={i} />)}
      <Debu t={tl} />
      <Img src={staticFile('grain.png')} style={{position: 'absolute', width: W, height: H, opacity: 0.35}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
      {/* bayangan bawah supaya subtitle terbaca */}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 50%, rgba(0,0,0,0.35) 62%, rgba(0,0,0,0.0) 78%)'}} />
    </AbsoluteFill>
  );
};

/** Panel gelap tempat template data (angka, banding, cta) digambar di atas adegan voxel. */
export const Panel: React.FC<{t: number; fps: number; children: React.ReactNode}> = ({t, fps, children}) => {
  const k = springAt(t, 0, fps, {damping: 16, stiffness: 170});
  return (
    <AbsoluteFill style={{transform: `translateY(${(1 - k) * 40}px) scale(${0.94 + 0.06 * k})`, transformOrigin: '50% 30%', opacity: Math.min(1, k * 1.6)}}>
      <div style={{position: 'absolute', left: Z.x0 - 40, top: Z.y0 - 30, width: Z.x1 - Z.x0 + 80, height: Z.y1 - Z.y0 + 40, borderRadius: 40,
        background: 'rgba(8,14,30,0.80)', backdropFilter: 'blur(26px)', border: '2px solid rgba(255,255,255,0.14)', boxShadow: '0 30px 80px rgba(0,0,0,0.55)'}} />
      {children}
    </AbsoluteFill>
  );
};

/** Kartu angka di adegan cerita voxel: label + nilai; bila ada nilai2, nilai pertama dicoret lalu nilai kedua muncul (kalimat ke-2). */
export const KartuVoxel: React.FC<{d: any; t: number; fps: number; caps: Cap[]; accent: string}> = ({d, t, fps, caps, accent}) => {
  const k0 = d?.kartu; if (!k0 || !k0.nilai) return null;
  const ta = (caps[0]?.at ?? 0) + Math.min(1.2, (caps[0]?.sp ?? 1) * 0.45);
  const k = springAt(t, ta, fps);
  if (t < ta - 0.05) return null;
  const t2 = k0.nilai2 ? (caps[Math.min(k0.at2 ?? 1, caps.length - 1)]?.at ?? ta + 1.5) : 1e9;
  const k2 = springAt(t, t2, fps); const dua = t >= t2 - 0.02;
  const coret = prog(t, t2, t2 + 0.35);
  const nilai = String(k0.nilai); const size = Math.min(96, Math.floor(600 / Math.max(1, nilai.length * 0.62)));
  return (
    <div style={{position: 'absolute', left: 540 - 330, top: 290, width: 660, padding: '26px 0 30px', borderRadius: 34, background: 'rgba(8,14,30,0.88)',
      border: `3px solid ${accent}`, boxShadow: '0 24px 60px rgba(0,0,0,0.5)', textAlign: 'center', fontFamily: FONT,
      transform: `scale(${0.6 + 0.4 * k}) rotate(${(1 - k) * -6}deg)`, opacity: Math.min(1, k * 1.5)}}>
      <div style={{fontSize: 34, fontWeight: 700, color: C.sub}}>{dua && k0.label2 ? k0.label2 : k0.label}</div>
      <div style={{position: 'relative', display: 'inline-block', fontSize: dua ? size * 0.6 : size, fontWeight: 900, color: dua ? C.sub : accent, lineHeight: 1.1}}>
        {nilai}
        {k0.coret && <div style={{position: 'absolute', left: -6, top: '52%', height: 8, borderRadius: 4, background: C.merah, width: `${coret * 104}%`}} />}
      </div>
      {dua && <div style={{fontSize: size, fontWeight: 900, color: accent, lineHeight: 1.1, transform: `scale(${0.7 + 0.3 * k2})`}}>{k0.nilai2}</div>}
      {k0.sub && <div style={{fontSize: 30, fontWeight: 600, color: C.sub, marginTop: 6}}>{k0.sub}</div>}
    </div>
  );
};

export const progV = prog; export const interp = interpolate;
