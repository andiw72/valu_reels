// Cover reel (1080x1920) seragam untuk grid profil. Prinsip dari rujukan pemilik (grid gelap seragam seperti @venturewise.id,
// 10 Des 2026; jangan latar putih): latar gelap, logo kiri atas, label kecil, judul kapital besar dengan kata aksen,
// visual adegan memenuhi bagian bawah dan memudar ke latar. Identitas sendiri, bukan tiruan: biru tua bergradasi valu.id
// (#08162C ke #103058, seperti halaman /unduh/), aksen mint #2FC98E, label gradasi mint ke biru #5B8FD6.
// Semua isi penting di y 300-1620 supaya utuh saat grid profil memotong ke 3:4.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {FONT} from './kit';

export type CoverProps = {judul: string; seri: string; warna?: string; no?: string; gambar?: string};

const MINT = '#2FC98E', BIRU = '#5B8FD6', TEKS = '#F4F7FB';

export const Cover: React.FC<CoverProps> = ({judul, seri, warna: w, no, gambar}) => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([['800', 'ExtraBold'], ['900', 'Black']].map(([wt, n]) => loadFont({family: 'Inter', url: staticFile(`fonts/Inter-${n}.otf`), weight: wt})))
      .then(() => continueRender(h)).catch((e) => cancelRender(e));
  }, [h]);
  const acc = w === 'merah' ? '#FF6B57' : MINT;
  let teks = judul.trim().replace(/[.]$/, '');
  if (!teks.includes('**')) {  // tanpa penanda: dua kata terakhir jadi aksen
    const k = teks.split(' '); teks = k.length > 2 ? `${k.slice(0, -2).join(' ')} **${k.slice(-2).join(' ')}**` : `**${teks}**`;
  }
  const parts = teks.split('**');
  const polos = teks.replace(/\*\*/g, '');
  const size = Math.max(88, Math.min(140, Math.floor(3000 / Math.max(12, polos.length))));
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg, #08162C 0%, #0C2242 55%, #103058 100%)', fontFamily: FONT}}>
      {gambar && <>
        <Img src={gambar} style={{position: 'absolute', left: 0, top: 720, width: 1080, height: 1060, objectFit: 'cover', objectPosition: '50% 40%'}} />
        <div style={{position: 'absolute', left: 0, top: 700, width: 1080, height: 340,
          background: 'linear-gradient(180deg, #0B1E3A 0%, rgba(11,30,58,0.75) 40%, rgba(11,30,58,0) 100%)'}} />
        <div style={{position: 'absolute', left: 0, top: 1380, width: 1080, height: 540,
          background: 'linear-gradient(180deg, rgba(16,48,88,0) 0%, rgba(8,22,44,0.9) 100%)'}} />
      </>}
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 900,
        background: `radial-gradient(ellipse 60% 35% at 50% 40%, ${acc}26 0%, ${acc}00 70%)`}} />
      <div style={{position: 'absolute', left: 80, top: 300, fontSize: 40, fontWeight: 900, color: TEKS, letterSpacing: -1}}>
        valu<span style={{color: MINT}}>.</span>id
      </div>
      {no && <div style={{position: 'absolute', right: 80, top: 308, fontSize: 24, fontWeight: 800, color: '#9FB3CC', letterSpacing: 2}}>
        {no.toUpperCase()}</div>}
      <div style={{position: 'absolute', left: 0, right: 0, top: 405, display: 'flex', justifyContent: 'center'}}>
        <div style={{background: `linear-gradient(90deg, ${MINT}, ${BIRU})`, color: '#06121F', fontSize: 28, fontWeight: 900, borderRadius: 999,
          padding: '6px 22px', letterSpacing: 2}}>{seri.toUpperCase()}</div>
      </div>
      <div style={{position: 'absolute', left: 70, right: 70, top: 480, textAlign: 'center', fontSize: size, fontWeight: 900, lineHeight: 0.98,
        color: TEKS, letterSpacing: -2, textShadow: '0 6px 24px rgba(0,0,0,0.45)'}}>
        {parts.map((p, i) => <span key={i} style={{color: i % 2 ? acc : TEKS}}>{p.toUpperCase().replace(/RP(?=\d)/g, 'Rp')}</span>)}
      </div>
    </AbsoluteFill>
  );
};
