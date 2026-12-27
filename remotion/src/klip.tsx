// Lapisan klip video (Muse Video, Seedance, cuplikan nyata) di atas dunia dasar, per adegan (pipeline/video_ai.py, 23 Des 2026).
// Urutan lapisan: dunia 3D/sinema -> klip -> warna dan cahaya seragam -> panel data, papan angka -> subtitle. Tidak ada angka di dalam klip.
import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {XFADE} from './kit';

export type KSpec = {dir: string; adegan: {i: number; vid?: string; foto?: string[]; gaya?: string; sumber?: string}[]};

const Satu: React.FC<{src: string; dur: number; awal: boolean; lanjut: boolean}> = ({src, dur, awal, lanjut}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const masuk = awal ? 1 : interpolate(t, [0, XFADE], [0, 1], {extrapolateRight: 'clamp'});
  const keluar = lanjut ? 1 : interpolate(t, [dur, dur + XFADE], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // dorongan kecil yang mengendap di awal: potongan terasa sengaja, bukan tempelan
  const s = 1.02 + 0.05 * Math.exp(-t * 4);
  return (
    <AbsoluteFill style={{opacity: Math.min(masuk, keluar), overflow: 'hidden', background: '#0B0B0B'}}>
      <OffthreadVideo src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(255,176,96,0.10) 0%, rgba(0,0,0,0) 45%, rgba(8,18,34,0.28) 100%)', mixBlendMode: 'soft-light'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.30) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 48%, rgba(0,0,0,0.55) 72%, rgba(0,0,0,0.68) 100%)'}} />
      <Img src={staticFile('grain.png')} style={{position: 'absolute', width: '100%', height: '100%', opacity: 0.18}} />
    </AbsoluteFill>
  );
};

// Foto nyata (27 Des 2026): empat cara tampil supaya tidak jadi template. Tidak ada angka atau tulisan di dalam foto.
const LK = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const Foto: React.FC<{src: string[]; dur: number; awal: boolean; gaya: string; benih: number}> = ({src, dur, awal, gaya, benih}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps; const n = src.length;
  const o = Math.min(awal ? 1 : interpolate(t, [0, XFADE], [0, 1], LK), interpolate(t, [dur, dur + XFADE], [1, 0], LK));
  const at = (i: number) => 0.05 + i * Math.min(1.5, (dur * 0.72) / n); const kecil = {width: '100%', height: '100%', objectFit: 'cover' as const, display: 'block'};
  const gelap = <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0.05) 26%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.62) 74%, rgba(0,0,0,0.78) 100%)'}} />;
  let isi: React.ReactNode;
  if (gaya === 'sobek') { // tiga lajur bertepi sobek meluncur dari kiri dan kanan
    const H = 1920 / n; const tepi = (s: number) => Array.from({length: 25}, (_, k) => 9 * Math.sin(k * 2.7 + s) + 7 * Math.sin(k * 5.9 + s * 3));
    isi = src.map((g, i) => { const k = interpolate(t, [at(i) * 0.6, at(i) * 0.6 + 0.5], [0, 1], {...LK, easing: Easing.out(Easing.cubic)}); const a = tepi(i + benih), b = tepi(i + 1 + benih);
      const p = [...a.map((q, x) => `${(x / 24) * 1080}px ${(i ? 26 : 0) + (i ? q : 0)}px`), ...b.map((q, x) => `${1080 - (x / 24) * 1080}px ${H + 26 + (i < n - 1 ? -b[24 - x] : 26)}px`)].join(',');
      return <div key={i} style={{position: 'absolute', left: 0, top: i * H - 26, width: 1080, height: H + 52, transform: `translateX(${(1 - k) * (i % 2 ? 1120 : -1120)}px)`, filter: 'drop-shadow(0 10px 18px rgba(0,0,0,0.7))'}}><div style={{width: '100%', height: '100%', clipPath: `polygon(${p})`, background: '#F2EFE8', overflow: 'hidden'}}><Img src={staticFile(g)} style={{...kecil, transform: `scale(${1.08 + 0.012 * t}) translateX(${(i % 2 ? -1 : 1) * 4 * t}px)`}} /></div></div>; });
  } else if (gaya === 'potong') { // potongan penuh berganti cepat dengan hentakan
    isi = src.map((g, i) => { if (t < at(i) - 0.02 && i > 0) return null; const q = Math.max(0, t - at(i)); return <AbsoluteFill key={i} style={{overflow: 'hidden'}}><Img src={staticFile(g)} style={{...kecil, transform: `scale(${1.06 + 0.16 * Math.exp(-q * 7) + 0.02 * q})`}} />{i > 0 && q < 0.14 && <AbsoluteFill style={{background: '#FFFFFF', opacity: 0.35 * (1 - q / 0.14)}} />}</AbsoluteFill>; });
  } else { // tumpuk: polaroid jatuh ke meja gelap; kliping: potongan koran hitam putih berselotip di papan
    const kl = gaya === 'kliping'; const POS = [[-150, 700, -7], [165, 850, 6], [-40, 1000, -2.5], [120, 720, 4]];
    isi = <><AbsoluteFill style={{background: kl ? 'radial-gradient(circle at 50% 40%, #C9A77A 0%, #8E6B45 70%, #5E4429 100%)' : 'radial-gradient(circle at 50% 42%, #2B3A55 0%, #141C2C 60%, #0A0F1A 100%)'}} />
      {src.map((g, i) => { const [x, y, r] = POS[(i + benih) % 4]; const k = interpolate(t, [at(i), at(i) + 0.38], [0, 1], {...LK, easing: Easing.out(Easing.cubic)}); if (k <= 0) return null; const s = 1.7 - 0.7 * k; const W = 700, HH = kl ? 520 : 600;
        return <div key={i} style={{position: 'absolute', left: 540 + x - W / 2, top: y - HH / 2, width: W, height: HH, transform: `rotate(${r + 14 * (1 - k)}deg) scale(${s * (1 + 0.006 * t)})`, opacity: Math.min(1, k * 2.5), background: '#F7F4EC', padding: kl ? 12 : '22px 22px 74px', boxSizing: 'border-box', boxShadow: `0 ${10 + 50 * (1 - k)}px ${26 + 60 * (1 - k)}px rgba(0,0,0,0.6)`}}>
          <div style={{width: '100%', height: '100%', overflow: 'hidden'}}><Img src={staticFile(g)} style={{...kecil, filter: kl ? 'grayscale(1) contrast(1.25)' : undefined}} /></div>{kl && <div style={{position: 'absolute', left: W / 2 - 80, top: -22, width: 160, height: 44, background: 'rgba(240,225,170,0.78)', transform: `rotate(${-r}deg)`}} />}</div>; })}</>;
  }
  return <AbsoluteFill style={{opacity: o, overflow: 'hidden', background: '#0B0F18'}}>{isi}{gelap}<Img src={staticFile('grain.png')} style={{position: 'absolute', width: '100%', height: '100%', opacity: 0.14}} /></AbsoluteFill>;
};

export const KlipLayer: React.FC<{v: KSpec; starts: number[]; durs: number[]}> = ({v, starts, durs}) => {
  const {fps} = useVideoConfig(); const ada = new Set(v.adegan.map((a) => a.i));
  return (
    <AbsoluteFill>
      {v.adegan.map((a) => (
        <Sequence key={a.i} from={Math.round(starts[a.i] * fps)} durationInFrames={Math.round((durs[a.i] + XFADE) * fps)} name={`klip-${a.i}`}>
          {a.foto ? <Foto src={a.foto.map((g) => `${v.dir}/${g}`)} dur={durs[a.i]} awal={a.i === 0} gaya={a.gaya ?? 'tumpuk'} benih={a.i} /> : <Satu src={`${v.dir}/${a.vid}`} dur={durs[a.i]} awal={a.i === 0} lanjut={ada.has(a.i + 1) || a.i === durs.length - 1} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
