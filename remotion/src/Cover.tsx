// Cover reel (1080x1920) bergaya tipografi rapi dan seragam untuk grid profil (rujukan pemilik: @typemotion.id).
// Teks penting di tengah 3:4 (y 300-1620) supaya tetap utuh saat grid memotong.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {C, FONT, warna} from './kit';

export type CoverProps = {judul: string; seri: string; warna?: string; no?: string};

export const Cover: React.FC<CoverProps> = ({judul, seri, warna: w, no}) => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([['800', 'ExtraBold'], ['900', 'Black']].map(([wt, n]) => loadFont({family: 'Inter', url: staticFile(`fonts/Inter-${n}.otf`), weight: wt})))
      .then(() => continueRender(h)).catch((e) => cancelRender(e));
  }, [h]);
  const acc = warna(w);
  const parts = judul.split('**');
  const polos = judul.replace(/\*\*/g, '');
  const size = Math.max(96, Math.min(150, Math.floor(820 * 3.2 / Math.max(1, polos.length * 0.58) / 1.0)));
  return (
    <AbsoluteFill style={{background: 'linear-gradient(170deg, #0F2240 0%, #0A0E14 60%, #07090D 100%)', fontFamily: FONT}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920,
        background: `radial-gradient(ellipse 70% 40% at 50% 45%, ${acc}22 0%, ${acc}00 70%)`}} />
      <div style={{position: 'absolute', left: 130, right: 130, top: 640, height: 10, width: 120, background: acc, borderRadius: 5}} />
      <div style={{position: 'absolute', left: 130, top: 560, fontSize: 40, fontWeight: 800, letterSpacing: 6, color: acc}}>{seri.toUpperCase()}</div>
      <div style={{position: 'absolute', left: 130, right: 110, top: 690, fontSize: size, fontWeight: 900, lineHeight: 1.04, color: C.text,
        letterSpacing: -2}}>
        {parts.map((p, i) => <span key={i} style={{color: i % 2 ? acc : C.text}}>{p}</span>)}
      </div>
      {no && <div style={{position: 'absolute', left: 130, top: 1500, fontSize: 34, fontWeight: 800, color: C.sub, letterSpacing: 3}}>{no}</div>}
    </AbsoluteFill>
  );
};
