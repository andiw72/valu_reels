// Lapisan klip video (Muse Video, Seedance, cuplikan nyata) di atas dunia dasar, per adegan (pipeline/video_ai.py, 23 Des 2026).
// Urutan lapisan: dunia 3D/sinema -> klip -> warna dan cahaya seragam -> panel data, papan angka -> subtitle. Tidak ada angka di dalam klip.
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {XFADE} from './kit';

export type KSpec = {dir: string; adegan: {i: number; vid: string; sumber?: string}[]};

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

export const KlipLayer: React.FC<{v: KSpec; starts: number[]; durs: number[]}> = ({v, starts, durs}) => {
  const {fps} = useVideoConfig(); const ada = new Set(v.adegan.map((a) => a.i));
  return (
    <AbsoluteFill>
      {v.adegan.map((a) => (
        <Sequence key={a.i} from={Math.round(starts[a.i] * fps)} durationInFrames={Math.round((durs[a.i] + XFADE) * fps)} name={`klip-${a.i}`}>
          <Satu src={`${v.dir}/${a.vid}`} dur={durs[a.i]} awal={a.i === 0} lanjut={ada.has(a.i + 1) || a.i === durs.length - 1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
