// Penutup 3-5 detik di reel bedah saham (pemilik 12 Des 2026 21:08): arahkan penonton cek sendiri di aplikasi/web valu.id.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, FONT, Z, springAt} from './kit';

export const OutroApp: React.FC<{t: number; fps: number; accent: string}> = ({t, fps}) => {
  const a = springAt(t, 0.05, fps), b = springAt(t, 0.45, fps), c = springAt(t, 0.9, fps);
  const cx = (Z.x0 + Z.x1) / 2;
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <div style={{position: 'absolute', left: Z.x0, width: Z.x1 - Z.x0, top: Z.y0 + 120, textAlign: 'center', opacity: a,
        transform: `scale(${0.9 + 0.1 * a})`, fontSize: 120, fontWeight: 900, color: C.text, letterSpacing: -3}}>
        valu<span style={{color: '#2FC98E'}}>.</span>id
      </div>
      <div style={{position: 'absolute', left: Z.x0 + 20, width: Z.x1 - Z.x0 - 40, top: Z.y0 + 320, textAlign: 'center', opacity: b,
        transform: `translateY(${(1 - b) * 20}px)`, fontSize: 52, fontWeight: 800, color: C.text, lineHeight: 1.15}}>
        Cek harga wajar saham lain <span style={{color: '#2FC98E'}}>sendiri</span>
      </div>
      <div style={{position: 'absolute', left: cx, top: Z.y0 + 520, transform: `translate(-50%, 0) scale(${0.85 + 0.15 * c})`, opacity: c,
        background: 'linear-gradient(90deg, #2FC98E, #5B8FD6)', color: '#06121F', fontSize: 50, fontWeight: 900, borderRadius: 999,
        padding: '16px 40px', whiteSpace: 'nowrap', boxShadow: '0 14px 40px rgba(47,201,142,0.35)'}}>bit.ly/valuid-app</div>
      <div style={{position: 'absolute', left: Z.x0, width: Z.x1 - Z.x0, top: Z.y0 + 640, textAlign: 'center', opacity: c,
        fontSize: 34, fontWeight: 700, color: C.sub}}>link ada di komentar · web dan aplikasi Android</div>
    </AbsoluteFill>
  );
};
