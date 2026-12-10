// Cover reel (1080x1920) seragam untuk grid profil. Prinsip dari rujukan (grid seragam, potongan adegan, judul besar) tapi
// identitas sendiri (pemilik 10 Des 2026: belajar, jangan duplikat): palet valu.id Samudra (mint #2FC98E ke biru #5B8FD6),
// latar biru tua bergradasi (#08162C ke #103058, seperti halaman /unduh/ valu.id), bingkai gradasi,
// judul putih dengan kata kunci bergradasi (pemilik 10 Des 2026: jangan latar putih).
// Semua isi penting di y 300-1620 supaya utuh saat grid profil memotong ke 3:4.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {FONT, warna} from './kit';

export type CoverProps = {judul: string; seri: string; warna?: string; no?: string; gambar?: string};

const LATAR = 'linear-gradient(170deg, #103058 0%, #0B2142 45%, #08162C 100%)', TINTA = '#F4F7FB', MINT = '#2FC98E', BIRU = '#5B8FD6';

export const Cover: React.FC<CoverProps> = ({judul, seri, warna: w, no, gambar}) => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([['800', 'ExtraBold'], ['900', 'Black']].map(([wt, n]) => loadFont({family: 'Inter', url: staticFile(`fonts/Inter-${n}.otf`), weight: wt})))
      .then(() => continueRender(h)).catch((e) => cancelRender(e));
  }, [h]);
  // aksen lebih gelap supaya terbaca di latar krem
  const grad = w === 'merah' ? 'linear-gradient(90deg, #E2553C, #C2410C)' : `linear-gradient(90deg, ${MINT}, ${BIRU})`;
  let teks = judul.trim();
  if (!teks.includes('**')) {  // tanpa penanda: dua kata terakhir jadi aksen
    const k = teks.split(' '); teks = k.length > 2 ? `${k.slice(0, -2).join(' ')} **${k.slice(-2).join(' ')}**` : `**${teks}**`;
  }
  if (!/[.!?]$/.test(teks.replace(/\*\*$/, ''))) teks = teks.endsWith('**') ? teks.slice(0, -2) + '.**' : teks + '.';
  const parts = teks.split('**');
  const polos = teks.replace(/\*\*/g, '');
  const size = Math.max(84, Math.min(140, Math.floor(2900 / Math.max(10, polos.length))));
  return (
    <AbsoluteFill style={{background: LATAR, fontFamily: FONT}}>
      <div style={{position: 'absolute', left: 80, top: 300, fontSize: 40, fontWeight: 900, color: TINTA, letterSpacing: -1}}>
        valu<span style={{color: MINT}}>.</span>id
      </div>
      <div style={{position: 'absolute', right: 80, top: 302, fontSize: 26, fontWeight: 800, color: TINTA, letterSpacing: 2,
        border: '3px solid rgba(244,247,251,0.55)', borderRadius: 999, padding: '6px 20px'}}>{(no || 'EDUKASI').toUpperCase()}</div>
      <div style={{position: 'absolute', left: 74, right: 74, top: 374, height: 712, borderRadius: 46, background: grad}} />
      <div style={{position: 'absolute', left: 80, right: 80, top: 380, height: 700, borderRadius: 40, overflow: 'hidden',
        background: '#0F2240', boxShadow: '0 18px 50px rgba(0,0,0,0.45)'}}>
        {gambar
          ? <Img src={gambar} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 32%'}} />
          : <div style={{width: '100%', height: '100%', background: `radial-gradient(ellipse 70% 60% at 50% 45%, ${warna(w)}55 0%, #0F2240 70%)`}} />}
      </div>
      <div style={{position: 'absolute', left: 80, right: 80, top: 1130, fontSize: size, fontWeight: 900, lineHeight: 1.02, color: TINTA,
        letterSpacing: -3}}>
        {parts.map((p, i) => <span key={i} style={i % 2 ? {background: grad, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}
          : {color: TINTA}}>{p}</span>)}
      </div>
      <div style={{position: 'absolute', left: 80, top: 1545, display: 'flex', gap: 16, alignItems: 'center'}}>
        <div style={{background: grad, color: '#FFFFFF', fontSize: 30, fontWeight: 800, borderRadius: 999, padding: '8px 24px'}}>{seri}</div>
      </div>
    </AbsoluteFill>
  );
};
