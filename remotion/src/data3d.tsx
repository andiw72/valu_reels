// Sinema 3D dari data naskah (pemilik 24 Des 2026 10:55: suka rasa contoh_reel_rata-rata_semu, panggung ikon 2D = "downgrade").
// Yang disukai: pembuka cuplikan gelap, ruang berkedalaman dengan cahaya, kamera bergerak pelan, panel kaca gelap.
// Yang dilarang (01:21): set umum diulang (mobil, rumah, pohon, celengan, koin) yang tidak ada hubungannya dengan naskah.
// Jadi benda di sini SELALU data adegan itu sendiri: menara setinggi angkanya, dipotong sebesar potongannya, garis mengikuti nilainya.
// Ruangnya (6 suasana) dipilih dari topik oleh pipeline/sinema3d.py.
import React, {useMemo} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Cap, FONT, VW, Z, fit, prog, revealAt} from './kit';

export type DSuasana = 'ruang' | 'brankas' | 'bursa' | 'kota' | 'pilar' | 'kilang' | 'pelabuhan';
export type DBentuk = 'menara' | 'potong' | 'garis' | 'timbangan' | 'panah' | 'runtuh' | 'lempeng' | 'panel' | 'kereta' | 'dua_arah' | 'undakan';
export type DBahan = 'balok' | 'uang' | 'emas' | 'drum' | 'kaca';
export type DAdegan = {suasana: DSuasana; bentuk: DBentuk; bahan: DBahan; arah?: 1 | -1; kamera?: number};
export type DSpec = {adegan: DAdegan[]};
type V3 = [number, number, number];

const J = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const WARNA: Record<string, string> = {hijau: '#12B76A', merah: '#E5372B', biru: '#3B82F6', emas: '#F0A020', abu: '#7C8AA0'};
const wr = (w?: string) => WARNA[w ?? 'biru'] ?? WARNA.biru;
const acak = (n: number) => { const x = Math.sin(n * 91.7 + 3.1) * 43758.5453; return x - Math.floor(x); };
const pantul = (t: number, a: number) => interpolate(t, [a, a + 0.75], [0, 1], {...J, easing: Easing.out(Easing.back(1.15))});

// suasana: warna kabut/latar, cahaya kunci, cahaya tepi, lantai
const S: Record<DSuasana, {bg: string; kunci: string; tepi: string; lantai: string; kilap: number; terang: number}> = {
  ruang: {bg: '#3A2A1C', kunci: '#FFD9A0', tepi: '#FF9A4A', lantai: '#5A3A22', kilap: 0.55, terang: 1},
  brankas: {bg: '#17130E', kunci: '#FFC86B', tepi: '#FFB020', lantai: '#1C1916', kilap: 0.22, terang: 0.95},
  bursa: {bg: '#070D1C', kunci: '#9CC4FF', tepi: '#2F6BFF', lantai: '#0A1222', kilap: 0.16, terang: 0.9},
  kota: {bg: '#0D1430', kunci: '#FFC9A3', tepi: '#8C5BFF', lantai: '#111731', kilap: 0.18, terang: 0.9},
  pilar: {bg: '#241F1B', kunci: '#FFE9C7', tepi: '#C9D7FF', lantai: '#3A332C', kilap: 0.25, terang: 1},
  kilang: {bg: '#1D1210', kunci: '#FF9F5A', tepi: '#FF5A1F', lantai: '#1B1614', kilap: 0.3, terang: 0.95},
  // dermaga malam (26 Des 2026): kurs, ekspor-impor, dana asing. Lampu natrium jingga + kabut laut biru kehijauan
  pelabuhan: {bg: '#081A22', kunci: '#FFC27A', tepi: '#3FC7C9', lantai: '#2A2D2E', kilap: 0.35, terang: 0.92},
};

let _noise: THREE.CanvasTexture | null = null;
const noise = () => {
  if (_noise) return _noise;
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d')!; const im = x.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = 150 + 90 * acak(i) * (0.6 + 0.4 * acak(Math.floor(i / 7))); im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); _noise = new THREE.CanvasTexture(c); _noise.wrapS = _noise.wrapT = THREE.RepeatWrapping; _noise.repeat.set(2, 2); return _noise;
};
const Mat: React.FC<{c: string; r?: number; m?: number; e?: number; o?: number}> = ({c, r = 0.42, m = 0.15, e = 0, o = 1}) => (
  <meshStandardMaterial color={c} roughness={r} metalness={m} roughnessMap={noise()} bumpMap={noise()} bumpScale={0.35} emissive={c} emissiveIntensity={e} transparent={o < 1} opacity={o} />);
const Kotak: React.FC<{p: V3; s: V3; c: string; r?: number; m?: number; e?: number; o?: number; rot?: V3; bayang?: boolean}> = ({p, s, rot, bayang = true, ...q}) => (
  <mesh position={p} scale={s} rotation={rot} castShadow={bayang} receiveShadow><boxGeometry args={[1, 1, 1]} /><Mat {...q} /></mesh>);

const Lingkungan: React.FC = () => {
  const {gl, scene} = useThree();
  useMemo(() => { const p = new THREE.PMREMGenerator(gl); scene.environment = p.fromScene(new RoomEnvironment(), 0.04).texture; (scene as any).environmentIntensity = 0.38; }, [gl, scene]);
  return null;
};

// ------------------------------------------------------------------ latar per suasana (jauh di belakang, tenggelam dalam kabut)
const Latar: React.FC<{n: DSuasana; t: number; seed: number}> = ({n, t, seed}) => {
  if (n === 'ruang') return <group>
    <Kotak p={[0, 3, -4.2]} s={[14, 9, 0.2]} c="#A87C4C" r={0.95} m={0} />
    {[-1, 1].map((q) => <group key={q} position={[q * 1.75 + 0.4 * (seed % 3 - 1), 2.7, -4.02]}><Kotak p={[0, 0, 0]} s={[1.5, 2.3, 0.1]} c="#E9D3AE" r={0.7} />{Array.from({length: 7}, (_, i) => <Kotak key={i} p={[0, -0.93 + i * 0.31, 0.08]} s={[1.3, 0.19, 0.03]} c="#FFE7BC" e={0.75} bayang={false} />)}</group>)}
    <Kotak p={[0, 0.42, -3.95]} s={[14, 0.16, 0.12]} c="#6E4526" r={0.6} /></group>;
  if (n === 'brankas') return <group position={[0.2, 2.1, -3.6]}>
    <Kotak p={[0, 0.6, -0.4]} s={[14, 9, 0.2]} c="#4A4238" r={0.6} m={0.5} />
    <mesh rotation={[Math.PI / 2, 0, 0]} castShadow receiveShadow><cylinderGeometry args={[1.75, 1.85, 0.45, 48]} /><Mat c="#8A7A60" r={0.35} m={0.85} /></mesh>
    <mesh position={[0, 0, 0.26]}><torusGeometry args={[1.42, 0.09, 12, 48]} /><Mat c="#D9A441" r={0.25} m={1} /></mesh>
    {Array.from({length: 12}, (_, i) => <mesh key={i} position={[Math.cos(i * 0.5236) * 1.6, Math.sin(i * 0.5236) * 1.6, 0.28]}><sphereGeometry args={[0.07, 14, 14]} /><Mat c="#E2B45A" r={0.25} m={1} /></mesh>)}
    <group rotation={[0, 0, t * 0.22]} position={[0, 0, 0.4]}>{[0, 1, 2].map((i) => <Kotak key={i} p={[0, 0, 0]} s={[1.7, 0.09, 0.09]} rot={[0, 0, (i * Math.PI) / 3]} c="#D8C39A" r={0.25} m={1} />)}<mesh><sphereGeometry args={[0.2, 20, 20]} /><Mat c="#E8C06A" r={0.2} m={1} /></mesh></group></group>;
  if (n === 'bursa') return <group position={[0, 0, -3.8]}>
    <Kotak p={[0, 3, -0.3]} s={[14, 9, 0.1]} c="#0B1730" r={0.4} m={0.4} />
    {Array.from({length: 26}, (_, i) => { const x = -4 + i * 0.32; const y = 2.4 + 1.1 * Math.sin(i * 0.42 + seed + t * 0.12) + 0.5 * acak(i + seed); const h = 0.25 + 0.75 * acak(i * 3 + seed); const up = acak(i * 5 + seed) > 0.46;
      return <group key={i}><mesh position={[x, y, 0]}><boxGeometry args={[0.17, h, 0.05]} /><meshBasicMaterial color={up ? '#0FA968' : '#D13A2E'} /></mesh><mesh position={[x, y, 0]}><boxGeometry args={[0.025, h * 1.9, 0.03]} /><meshBasicMaterial color={up ? '#0FA968' : '#D13A2E'} /></mesh></group>; })}
    {Array.from({length: 7}, (_, i) => <mesh key={i} position={[0, 0.7 + i * 0.62, -0.15]}><boxGeometry args={[14, 0.012, 0.01]} /><meshBasicMaterial color="#234A8C" /></mesh>)}</group>;
  if (n === 'kota') return <group position={[0, 0, -5]}>{Array.from({length: 15}, (_, i) => { const w = 0.55 + 0.35 * acak(i + seed), h = 1.6 + 4.2 * acak(i * 2 + seed), x = -5 + i * 0.72, z = -1.6 * acak(i * 7); return <group key={i} position={[x, h / 2, z]}><Kotak p={[0, 0, 0]} s={[w, h, 0.6]} c="#1B2347" r={0.5} m={0.3} bayang={false} />{Array.from({length: 22}, (_, j) => acak(i * 40 + j + seed) > 0.45 ? <mesh key={j} position={[(-0.32 + (j % 3) * 0.32) * w, -h / 2 + 0.3 + Math.floor(j / 3) * (h / 8), 0.31]}><planeGeometry args={[w * 0.18, h / 20]} /><meshBasicMaterial color={['#FFD28A', '#FFB45E', '#9CC4FF'][j % 3]} /></mesh> : null)}</group>; })}</group>;
  if (n === 'pilar') return <group position={[0, 0, -3.4]}><Kotak p={[0, 3, -1.6]} s={[14, 9, 0.2]} c="#7E6F5E" r={0.9} m={0} />{Array.from({length: 6}, (_, i) => <group key={i} position={[-3.6 + i * 1.45, 0, 0]}><mesh position={[0, 2.8, 0]} castShadow receiveShadow><cylinderGeometry args={[0.31, 0.37, 5.6, 20]} /><Mat c="#D8C7AC" r={0.75} m={0} /></mesh>{Array.from({length: 10}, (_, j) => <mesh key={j} position={[Math.cos(j * 0.628) * 0.345, 2.8, Math.sin(j * 0.628) * 0.345]}><cylinderGeometry args={[0.028, 0.032, 5.5, 6]} /><Mat c="#BBA98C" r={0.8} m={0} /></mesh>)}<Kotak p={[0, 0.14, 0]} s={[0.95, 0.28, 0.95]} c="#CDBB9E" r={0.8} m={0} /></group>)}</group>;
  if (n === 'pelabuhan') return <group position={[0, 0, -3.6]}>
    {/* air gelap di belakang dermaga, pantulan lampu bergoyang pelan */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, -3]}><planeGeometry args={[30, 8]} /><meshStandardMaterial color="#06141B" roughness={0.12} metalness={0.6} /></mesh>
    {Array.from({length: 9}, (_, i) => <mesh key={`p${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[-4 + i + 0.25 * Math.sin(t * 0.8 + i), -0.03, -1.4 - 1.6 * acak(i + seed)]}><planeGeometry args={[0.05 + 0.04 * acak(i), 0.9 + 0.5 * Math.sin(t * 1.3 + i * 2)]} /><meshBasicMaterial color="#FFB45E" transparent opacity={0.35 + 0.15 * Math.sin(t * 2 + i)} /></mesh>)}
    {/* tumpukan kontainer: bentuk dulu, warna kusam, alur bergelombang */}
    {Array.from({length: 7}, (_, i) => { const tg = 1 + Math.floor(acak(i * 3 + seed) * 3); const x = -3.9 + i * 1.3; return <group key={i} position={[x, 0, -0.2 - 0.6 * acak(i + 11)]}>{Array.from({length: tg}, (_, j) => { const c = ['#7A3B2E', '#2F5D6B', '#8A6A2E', '#4A5560', '#6B2F3A'][Math.floor(acak(i * 7 + j + seed) * 5)];
      return <group key={j} position={[0, 0.3 + j * 0.62, 0]}><Kotak p={[0, 0, 0]} s={[1.2, 0.6, 0.62]} c={c} r={0.75} m={0.45} />{Array.from({length: 8}, (_, k) => <Kotak key={k} p={[-0.52 + k * 0.15, 0, 0.315]} s={[0.035, 0.52, 0.02]} c={c} r={0.6} m={0.5} bayang={false} />)}</group>; })}</group>; })}
    {/* derek gantri: siluet tinggi, kait masih berayun setelah berhenti */}
    <group position={[1.6, 0, -1.6]}>{[-1.1, 1.1].map((q) => <Kotak key={q} p={[q, 2.6, 0]} s={[0.16, 5.2, 0.16]} c="#C2A23A" r={0.55} m={0.6} />)}
      <Kotak p={[-0.6, 5.1, 0]} s={[4.6, 0.22, 0.26]} c="#C2A23A" r={0.55} m={0.6} />
      <group position={[-0.4 + 0.6 * Math.sin(t * 0.25), 5.0, 0]} rotation={[0, 0, 0.06 * Math.sin(t * 1.7) * Math.exp(-0.05 * t)]}><mesh position={[0, -0.9, 0]}><cylinderGeometry args={[0.012, 0.012, 1.8, 6]} /><Mat c="#9AA4AA" r={0.3} m={1} /></mesh><Kotak p={[0, -1.85, 0]} s={[0.3, 0.12, 0.3]} c="#E0B640" r={0.4} m={0.7} /></group>
      <mesh position={[-2.6, 5.35, 0]}><sphereGeometry args={[0.06, 10, 10]} /><meshBasicMaterial color={Math.sin(t * 3) > 0 ? '#FF4A3A' : '#5A1A14'} /></mesh></group>
    {/* tiang lampu natrium */}
    {[-3.2, 3.4].map((x, i) => <group key={i} position={[x, 0, 0.6]}><mesh position={[0, 1.6, 0]}><cylinderGeometry args={[0.04, 0.05, 3.2, 8]} /><Mat c="#3A3F42" r={0.5} m={0.8} /></mesh><mesh position={[0, 3.22, 0]}><sphereGeometry args={[0.13, 14, 14]} /><meshBasicMaterial color="#FFB45E" /></mesh><pointLight position={[0, 3.1, 0.2]} color="#FFAA55" intensity={2.4} distance={5} decay={2} /></group>)}
  </group>;
  return <group position={[0, 0, -4.4]}>{Array.from({length: 6}, (_, i) => { const x = -3.8 + i * 1.5, h = 1.8 + 2.6 * acak(i + seed); return <group key={i} position={[x, 0, -acak(i) * 1.2]}><mesh position={[0, h / 2, 0]} castShadow><cylinderGeometry args={[0.42, 0.42, h, 24]} /><Mat c="#6B5548" r={0.45} m={0.8} /></mesh>{[0.3, 0.6, 0.9].map((q) => <mesh key={q} position={[0, h * q, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.44, 0.03, 8, 28]} /><Mat c="#A5836B" r={0.4} m={0.9} /></mesh>)}{i % 2 === 0 && <mesh position={[0, h + 0.28 + 0.05 * Math.sin(t * 9 + i), 0]} scale={[1, 1.5 + 0.3 * Math.sin(t * 11 + i), 1]}><sphereGeometry args={[0.17, 14, 14]} /><meshBasicMaterial color="#FF9B3D" /></mesh>}</group>; })}{[1.1, 1.8].map((y) => <mesh key={y} position={[0, y, 0.55]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.08, 0.08, 12, 12]} /><Mat c="#8C6D5A" r={0.4} m={0.9} /></mesh>)}</group>;
};

// ------------------------------------------------------------------ benda dari data
/** Menara setinggi h unit dari bahan yang sesuai topik. `y0` alas, `h` bisa berubah terus. */
const Menara: React.FC<{x: number; z?: number; y0?: number; h: number; w: number; c: string; b: DBahan; nyala?: number}> = ({x, z = 0, y0 = 0, h, w, c, b, nyala = 0}) => {
  if (h < 0.012) return null;
  if (b === 'uang' || b === 'emas' || b === 'drum') {
    const th = b === 'uang' ? 0.115 : b === 'emas' ? 0.16 : 0.34; const n = Math.max(1, Math.round(h / th)); const d = h / n;
    return <group>{Array.from({length: n}, (_, i) => { const y = y0 + d * (i + 0.5); const g = (acak(i + Math.round(x * 10)) - 0.5) * 0.07;
      if (b === 'uang') return <group key={i} position={[x + g * 0.5, y, z]} rotation={[0, g, 0]}><Kotak p={[0, 0, 0]} s={[w, d * 0.93, w * 0.56]} c={c} r={0.7} m={0} e={nyala} /><Kotak p={[0, 0, 0]} s={[w * 0.22, d * 0.97, w * 0.575]} c="#F4E9CF" r={0.7} m={0} /></group>;
      if (b === 'emas') return <group key={i} position={[x, y, z]} rotation={[0, i % 2 ? 0.05 : -0.05, 0]}><Kotak p={[0, 0, 0]} s={[w, d * 0.9, w * 0.5]} c="#FFC247" r={0.24} m={0.85} e={0.16 + nyala * 0.4} /></group>;
      return <group key={i} position={[x, y, z]}><mesh castShadow receiveShadow><cylinderGeometry args={[w * 0.4, w * 0.4, d * 0.95, 26]} /><Mat c={c} r={0.4} m={0.6} e={nyala} /></mesh><mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[w * 0.405, 0.016, 8, 26]} /><Mat c="#D8DEE8" r={0.3} m={0.9} /></mesh></group>; })}</group>;
  }
  return <group><Kotak p={[x, y0 + h / 2, z]} s={[w, h, w * 0.8]} c={c} r={b === 'kaca' ? 0.08 : 0.34} m={b === 'kaca' ? 0.1 : 0.3} e={(b === 'kaca' ? 0.22 : 0.06) + nyala} o={b === 'kaca' ? 0.78 : 1} />
    <mesh position={[x, y0 + h + 0.006, z]}><boxGeometry args={[w * 1.01, 0.014, w * 0.81]} /><meshBasicMaterial color={new THREE.Color(c).lerp(new THREE.Color('#FFFFFF'), 0.55)} /></mesh></group>;
};

const SK = 0.62;
// rel roller coaster: naik pelan ke puncak lalu terjun (bentuk 'kereta')
const REL = new THREE.CatmullRomCurve3([[-1.75, 0.3], [-1.3, 0.34], [-0.75, 0.75], [-0.3, 1.25], [0.05, 1.5], [0.35, 1.42], [0.62, 0.95], [0.85, 0.45], [1.15, 0.2], [1.8, 0.18]].map(([x, y]) => new THREE.Vector3(x, y, 0)));
const RELG = [-0.17, 0.17].map((z) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(REL.points.map((p) => new THREE.Vector3(p.x, p.y, z))), 90, 0.028, 8));
const HMAX = 1.72, LEBAR = 2.9;
const kolom = (n: number) => ({cw: LEBAR / n, w: Math.min(0.62, (LEBAR / n) * 0.62), x: (i: number) => -LEBAR / 2 + (LEBAR / n) * (i + 0.5)});
type Lab = {p: V3; teks: string; sub?: string; c: string; o: number; besar?: boolean; lebar?: number};
type Hasil = {isi: React.ReactNode; label: Lab[]};

const barisan = (d: any) => ((d?.rows ?? []) as any[]).filter((r) => r && r.teks != null);

const bangun = (a: DAdegan, d: any, caps: Cap[], t: number, dur: number): Hasil => {
  const R = barisan(d); const n = R.length; const max = Math.max(...R.map((r) => Math.abs(r.nilai)), 1e-9); const L: Lab[] = [];
  if (a.bentuk === 'potong' && n >= 3) { // satu menara: awal, bagian yang hilang terlepas dan jatuh, sisanya
    const [A, B, C] = R; const h = (v: number) => (HMAX * v) / max; const t1 = revealAt(caps, 1, n), t2 = revealAt(caps, 2, n); const naik = pantul(t, 0.05); const lepas = prog(t, t1, t1 + 0.7, Easing.inOut(Easing.cubic)); const jatuh = prog(t, t1 + 0.95, t1 + 1.6, Easing.in(Easing.quad));
    const hs = h(C.nilai), hb = h(B.nilai); const xs = -0.42; const xb = xs + 1.22 * lepas; const yb = hs * (1 - jatuh) + 0.03;
    const c0 = t < t1 ? wr(A.warna) : t < t2 ? wr(A.warna) : wr(C.warna);
    L.push({p: [xs, (hs + (t < t1 + 0.1 ? hb : 0)) * naik + 0.16, 0], teks: t < t2 ? (t < t1 + 0.1 ? A.teks : '') : C.teks, sub: t < t2 ? (t < t1 + 0.1 ? A.label : '') : C.label, c: t < t2 ? wr(A.warna) : wr(C.warna), o: 1, besar: true});
    if (t > t1 + 0.35) L.push({p: [xb, yb + hb + 0.16, 0], teks: B.teks, sub: B.label, c: wr(B.warna), o: prog(t, t1 + 0.35, t1 + 0.65)});
    return {isi: <group><Menara x={xs} h={hs * naik} w={0.86} c={c0} b={a.bahan} nyala={t > t2 ? 0.12 : 0} /><group position={[xb, yb * naik, 0]} rotation={[0, 0, -0.16 * lepas * (1 - jatuh)]}><Menara x={0} h={hb * naik} w={0.86} c={t < t1 ? c0 : wr('merah')} b={a.bahan} nyala={0.35 * lepas} /></group>
      {t > t1 && t < t1 + 0.5 && <mesh position={[xs, hs, 0.1]} scale={[1.9 * prog(t, t1, t1 + 0.12), 1, 1]}><boxGeometry args={[1, 0.02, 0.9]} /><meshBasicMaterial color="#FFF3D6" transparent opacity={1 - prog(t, t1 + 0.12, t1 + 0.5)} /></mesh>}</group>, label: L};
  }
  if (a.bentuk === 'garis' && n >= 2) {
    const mn = Math.min(...R.map((r) => r.nilai)); const X = (i: number) => -1.18 + (2.36 * i) / (n - 1), Y = (r: any) => 0.35 + 1.2 * ((r.nilai - mn) / Math.max(1e-9, max - mn)); const seg: React.ReactNode[] = []; let kep: V3 = [X(0), Y(R[0]), 0]; let turun = false;
    for (let i = 0; i < n; i++) { const ta = revealAt(caps, i, n); const p = i ? prog(t, ta, ta + 0.8, Easing.inOut(Easing.cubic)) : pantul(t, ta); if (t < ta) break;
      if (i) { const A = new THREE.Vector3(X(i - 1), Y(R[i - 1]), 0), B = new THREE.Vector3(X(i), Y(R[i]), 0).sub(A).multiplyScalar(p).add(A); const len = A.distanceTo(B); turun = R[i].nilai < R[i - 1].nilai; const c = wr(turun ? 'merah' : 'hijau'); kep = [B.x, B.y, 0];
        if (len > 0.01) seg.push(<group key={`s${i}`} position={[(A.x + B.x) / 2, (A.y + B.y) / 2, 0]} rotation={[0, 0, Math.atan2(B.y - A.y, B.x - A.x)]}><mesh castShadow><boxGeometry args={[len + 0.05, 0.1, 0.42]} /><Mat c={c} r={0.25} m={0.3} e={0.45} /></mesh></group>); }
      if (p > 0.9 || !i) { seg.push(<group key={`t${i}`}><mesh position={[X(i), Y(R[i]) / 2, 0]} castShadow><cylinderGeometry args={[0.028, 0.028, Y(R[i]), 10]} /><Mat c="#C9D2E0" r={0.3} m={0.9} /></mesh><mesh position={[X(i), Y(R[i]), 0.1]} castShadow><sphereGeometry args={[0.13, 24, 24]} /><Mat c={wr(R[i].warna)} r={0.2} m={0.3} e={0.3} /></mesh></group>); L.push({p: [X(i), Y(R[i]) + 0.24, 0], teks: R[i].teks, sub: R[i].label, c: wr(R[i].warna), o: i ? prog(p, 0.9, 1) : p, lebar: Math.min(330, VW / n + 40)}); } }
    return {isi: <group>{seg}<pointLight position={[kep[0], kep[1], 0.7]} intensity={2.2} distance={2.4} color={turun ? '#FF5A48' : '#5BFFB0'} /></group>, label: L};
  }
  if (a.bentuk === 'timbangan' && n === 2) {
    const t1 = revealAt(caps, 1, n); const berat = Math.sign(R[1].nilai - R[0].nilai) * Math.min(0.24, 0.1 + 0.2 * Math.abs(R[1].nilai - R[0].nilai) / max); const m = interpolate(t, [0.5, 1.1], [0, 1], {...J, easing: Easing.out(Easing.back(1.6))}); const r = 0.2 * m * (1 - prog(t, t1 + 0.3, t1 + 0.55)) - berat * interpolate(t, [t1 + 0.35, t1 + 1.1], [0, 1], {...J, easing: Easing.out(Easing.back(2.2))}); const lb = 1.02, yp = 1.45;
    const isi2 = R.map((q, i) => { const ta = revealAt(caps, i, n); const sx = i ? 1 : -1; const y = yp + sx * lb * Math.sin(r) - 0.92; const hh = 0.12 + 0.62 * (q.nilai / max); const dr = 1.3 * (1 - prog(t, ta, ta + 0.35, Easing.in(Easing.quad))); L.push({p: [sx * lb, y + hh + dr + 0.2, 0], teks: q.teks, sub: q.label, c: wr(q.warna), o: prog(t, ta + 0.1, ta + 0.35), lebar: 400});
      return <group key={i}>{[-0.3, 0.3].map((k) => <mesh key={k} position={[sx * lb * Math.cos(r) + k * 0.5, y + 0.46, 0]} rotation={[0, 0, k * 1.05]}><cylinderGeometry args={[0.011, 0.011, 0.96, 6]} /><Mat c="#E5C988" r={0.3} m={1} /></mesh>)}<mesh position={[sx * lb * Math.cos(r), y, 0]} castShadow receiveShadow><cylinderGeometry args={[0.46, 0.36, 0.07, 32]} /><Mat c="#D9A94C" r={0.25} m={1} /></mesh>{t > ta && <Menara x={sx * lb * Math.cos(r)} y0={y + 0.04 + dr} h={hh} w={0.5} c={wr(q.warna)} b={a.bahan} />}</group>; });
    return {isi: <group><mesh position={[0, 0.72, -0.1]} castShadow><cylinderGeometry args={[0.05, 0.07, 1.5, 16]} /><Mat c="#C9983F" r={0.25} m={1} /></mesh><mesh position={[0, 0.05, -0.1]} castShadow><cylinderGeometry args={[0.42, 0.5, 0.1, 32]} /><Mat c="#B5852F" r={0.3} m={1} /></mesh><group position={[0, yp, 0]} rotation={[0, 0, r]}><Kotak p={[0, 0, 0]} s={[lb * 2.05, 0.06, 0.08]} c="#E0B257" r={0.25} m={1} /></group>{isi2}</group>, label: L};
  }
  if (a.bentuk === 'kereta' && n >= 3) { // uang sedikit ikut naik; uang banyak naik di puncak; semuanya ikut terjun
    const t1 = caps[1]?.at ?? 2, t2 = caps[2]?.at ?? 4; const uP = 0.5; const naik = prog(t, 0.2, Math.max(1.2, t1 - 0.25), Easing.inOut(Easing.sin)); const terjun = prog(t, t2 + 0.35, t2 + 1.55, Easing.in(Easing.cubic));
    const u = 0.09 + (uP - 0.09) * naik + (0.93 - uP) * terjun; const p = REL.getPointAt(u), g = REL.getTangentAt(u); const rot = Math.atan2(g.y, g.x); const goyang = terjun > 0 && terjun < 1 ? 0.03 * Math.sin(t * 70) : 0;
    const pel = t - (t2 + 1.55); const masuk = (i: number) => t1 + 0.1 + i * 0.13;
    const bungkus = Array.from({length: 13}, (_, i) => { const awal = i < 2; if (!awal && t < masuk(i - 2)) return null; const k = awal ? 1 : prog(t, masuk(i - 2), masuk(i - 2) + 0.4, Easing.in(Easing.quad)); const bx = (i % 2 ? 0.13 : -0.13), by = 0.29 + Math.floor(i / 2) * 0.093 + 1.5 * (1 - k);
      if (pel > 0 && i > 4) { const v = 0.5 + 0.8 * acak(i), q = Math.min(pel, 0.6); return <Kotak key={i} p={[bx - v * q * 1.5, Math.max(-0.02 - 0.07 + 0.045, by + 0.9 * q - 3.6 * q * q), 0.2 + (acak(i + 5) - 0.3) * q * 1.6]} s={[0.25, 0.08, 0.17]} rot={[0, i + q * 3, 0]} c="#E5372B" r={0.6} m={0} e={0.12} />; }
      return <Kotak key={i} p={[bx, by, 0]} s={[0.25, 0.085, 0.2]} c={awal ? '#12B76A' : terjun > 0.25 ? '#E5372B' : '#F0A020'} r={0.6} m={0} e={0.1} />; });
    const ta = [Math.max(0.9, t1 - 0.9), t1 + 0.35, t2 + 0.7]; const pos: V3[] = [[-0.95, 1.55, 0], [1.02, 1.98, 0], [1.4, 1.2, 0]]; R.slice(0, 3).forEach((r, i) => { L.push({p: pos[i], teks: r.teks, sub: r.label, c: wr(r.warna), o: prog(t, ta[i], ta[i] + 0.35), lebar: 360}); });
    return {isi: <group>{RELG.map((q, i) => <mesh key={i} geometry={q} castShadow><Mat c="#D64533" r={0.3} m={0.6} e={0.08} /></mesh>)}
      {Array.from({length: 30}, (_, i) => { const q = REL.getPointAt((i + 0.5) / 30), h = REL.getTangentAt((i + 0.5) / 30); return <group key={i}><Kotak p={[q.x, q.y - 0.02, 0]} s={[0.035, 0.03, 0.4]} rot={[0, 0, Math.atan2(h.y, h.x)]} c="#C9D2E0" r={0.35} m={0.8} />{i % 3 === 1 && q.y > 0.25 && [-0.17, 0.17].map((z) => <mesh key={z} position={[q.x, (q.y - 0.03) / 2, z]} castShadow><cylinderGeometry args={[0.017, 0.022, q.y - 0.03, 8]} /><Mat c="#8FA0B8" r={0.35} m={0.85} /></mesh>)}</group>; })}
      <group position={[p.x, p.y + goyang, 0]} rotation={[0, 0, rot]}><Kotak p={[0, 0.1, 0]} s={[0.62, 0.1, 0.36]} c="#2F6BFF" r={0.25} m={0.5} e={0.12} />{[-1, 1].map((z) => <Kotak key={z} p={[0, 0.19, z * 0.17]} s={[0.62, 0.14, 0.03]} c="#2F6BFF" r={0.25} m={0.5} e={0.12} />)}{[-1, 1].map((x) => <Kotak key={x} p={[x * 0.3, 0.19, 0]} s={[0.03, 0.14, 0.36]} c="#2F6BFF" r={0.25} m={0.5} e={0.12} />)}
        {[-0.2, 0.2].map((x) => [-0.17, 0.17].map((z) => <mesh key={`${x}${z}`} position={[x, 0.035, z]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.055, 0.055, 0.05, 16]} /><Mat c="#E6EBF3" r={0.25} m={0.9} /></mesh>))}{bungkus}</group>
      {terjun > 0.2 && <pointLight position={[0.9, 0.9, 1]} intensity={3} distance={3} color="#FF4433" />}</group>, label: L};
  }
  if (a.bentuk === 'undakan' && n >= 2) { // anak tangga dari data (riset harian 25 Des 2026): tiap baris satu anak tangga, bola turun satu anak tangga per baris
    const turun = R.every((r) => String(r.teks).trim().startsWith('-')); const tinggi = (r: any) => turun ? HMAX * Math.max(0.05, 100 - Math.abs(r.nilai)) / 100 : Math.max(0.08, (HMAX * Math.abs(r.nilai)) / max);
    const H = [turun ? HMAX : tinggi(R[0]) * 1.08, ...R.map(tinggi)]; const m = H.length; const cw = LEBAR / m; const X = (i: number) => -LEBAR / 2 + cw * (i + 0.5);
    const tA = R.map((_, i) => revealAt(caps, i, n)); let bi = 0; for (let i = 0; i < n; i++) if (t >= tA[i]) bi = i + 1;
    const ta = bi ? tA[bi - 1] : 0; const u = bi ? prog(t, ta + 0.12, ta + 0.62, Easing.inOut(Easing.quad)) : 0; const mundur = bi ? 0.06 * Math.sin(Math.PI * prog(t, ta, ta + 0.12)) : 0; // mundur sedikit sebelum melompat
    const x0 = bi ? X(bi - 1) : X(0), x1 = X(bi), y0 = bi ? H[bi - 1] : H[0], y1 = H[bi]; const bx = x0 - mundur + (x1 - x0) * u; const by = y0 + (y1 - y0) * u + 0.42 * Math.sin(Math.PI * u) + 0.16;
    const tekan = bi ? Math.max(0, 1 - prog(t, ta + 0.62, ta + 0.9)) * prog(t, ta + 0.55, ta + 0.62) : 0; const rb = 0.16;
    const anak = H.map((h, i) => { const k = i === 0 ? pantul(t, 0.05) : t < tA[i - 1] - 0.4 ? 0 : pantul(t, tA[i - 1] - 0.4); if (k <= 0) return null; const r = i ? R[i - 1] : null; const c = r ? wr(r.warna) : wr('abu');
      if (r) L.push({p: [X(i), h + 0.12, 0.2], teks: r.teks, sub: r.label, c, o: prog(t, tA[i - 1] + 0.55, tA[i - 1] + 0.85), lebar: Math.min(300, VW / m + 30)});
      return <group key={i}><Kotak p={[X(i), (h * k) / 2, 0]} s={[cw * 0.98, h * k, 0.95]} c={i ? c : '#5A6A86'} r={a.bahan === 'kaca' ? 0.1 : 0.35} m={0.25} e={i && i === bi ? 0.22 : 0.06} o={a.bahan === 'kaca' ? 0.82 : 1} />
        {i > 0 && <mesh position={[X(i) - cw * 0.49, h * k + 0.012, 0.02]}><boxGeometry args={[0.03, 0.02, 0.97]} /><meshBasicMaterial color="#FF5A48" /></mesh>}</group>; });
    return {isi: <group>{anak}<mesh position={[bx, by, 0.05]} scale={[1 + 0.25 * tekan, 1 - 0.3 * tekan, 1 + 0.25 * tekan]} castShadow><sphereGeometry args={[rb, 32, 32]} /><Mat c="#F4F1EA" r={0.2} m={0.6} e={0.1} /></mesh>
      <pointLight position={[bx, by + 0.9, 0.9]} intensity={2.6} distance={2.6} color={bi >= n ? '#FF5A48' : '#FFE2B0'} /></group>, label: L};
  }
  if (a.bentuk === 'dua_arah') { // satu naik ke atas, satu amblas ke bawah: dua hasil dari hal yang sama
    const tb = caps[1]?.at ?? dur * 0.5; const k1 = pantul(t, 0.1), k2 = prog(t, tb, tb + 0.7, Easing.in(Easing.quad)); const ap = 0.05 * Math.sin(t * 2.2);
    const Pn = (x: number, y: number, s: number, c: string, turun: boolean, o: number) => <group position={[x, y, 0]} scale={s} rotation={[0, 0.22 * Math.sin(t * 0.8 + x), turun ? 0 : Math.PI]}><Kotak p={[0, 0.42, 0]} s={[0.4, 0.84, 0.3]} c={c} r={0.22} m={0.2} e={0.4 * o} /><mesh position={[0, -0.26, 0]} rotation={[Math.PI, Math.PI / 4, 0]} castShadow><coneGeometry args={[0.6, 0.64, 4]} /><Mat c={c} r={0.22} m={0.2} e={0.4 * o} /></mesh></group>;
    return {isi: <group>{Pn(-0.72, 0.2 + 0.62 * k1 + ap, 0.95 * k1, '#12B76A', false, 1)}{k2 > 0.01 && Pn(0.72, 1.75 - 1.17 * k2 - ap, 0.95, '#E5372B', true, 1)}<pointLight position={[0.8, 1, 1.2]} intensity={2.5 * k2} distance={3} color="#FF4433" /></group>, label: L};
  }
  if (a.bentuk === 'panah') { // tiga panah raksasa menembus kisi peta, arah sesuai isi
    const s = a.arah ?? -1; return {isi: <group>{[0, 1, 2].map((i) => { const u = ((t * 0.34 + i / 3) % 1); const y = s < 0 ? 2.9 - 3.3 * u : -0.3 + 3.3 * u; const o = interpolate(u, [0, 0.15, 0.8, 1], [0, 1, 1, 0], J); const c = s < 0 ? '#E5372B' : '#12B76A'; const z = -0.4 - i * 0.8, x = (i - 1) * 0.92;
      return <group key={i} position={[x, y, z]} scale={o} rotation={[0, 0.25 * Math.sin(t * 0.7 + i), s < 0 ? 0 : Math.PI]}><Kotak p={[0, 0.42, 0]} s={[0.36, 0.84, 0.26]} c={c} r={0.22} m={0.2} e={0.55} /><mesh position={[0, -0.26, 0]} rotation={[Math.PI, Math.PI / 4, 0]} castShadow><coneGeometry args={[0.56, 0.62, 4]} /><Mat c={c} r={0.22} m={0.2} e={0.55} /></mesh></group>; })}<pointLight position={[0, 1.4, 1.2]} intensity={3} distance={5} color={s < 0 ? '#FF4433' : '#33FFA0'} /></group>, label: L};
  }
  if (a.bentuk === 'runtuh') { // tumpukan yang goyah lalu roboh tepat di kalimat kedua
    const tb = (caps[1]?.at ?? dur * 0.5) + 0.1; const q = Math.max(0, t - tb); return {isi: <group>{Array.from({length: 11}, (_, i) => { const y = 0.09 + i * 0.165; const go = t < tb ? 0.012 * i * Math.sin(t * 5) * prog(t, tb - 1.2, tb) : 0; const v = 0.35 + acak(i) * 0.9, arah = acak(i + 4) > 0.35 ? 1 : -1; const yy = Math.max(0.09, y + 0.9 * q * (i / 11) - 2.6 * q * q * (0.35 + i / 14)); const mendarat = yy <= 0.1 && i > 1; const gx = i < 2 ? 0 : arah * v * Math.min(q, 0.95) * (i / 7); const pp = pantul(t, 0.04 * i); return <group key={i} position={[go + gx, yy + (1 - pp) * 1.2, i < 2 ? 0 : (acak(i + 9) - 0.4) * Math.min(q, 0.9)]} rotation={[0, i * 0.12 + gx * 0.8, mendarat ? 0 : i < 2 ? 0 : -arah * q * 2.2]}><Menara x={0} y0={-0.075} h={0.15} w={0.95} c={i % 3 === 1 ? '#D9A441' : wr(d?.w ?? 'biru')} b={a.bahan === 'drum' ? 'balok' : a.bahan} /></group>; })}</group>, label: L};
  }
  if (a.bentuk === 'menara' && n) {
    const K = kolom(n); return {isi: <group>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = pantul(t, ta); const h = Math.max(0.05, (HMAX * Math.abs(r.nilai)) / max) * k; L.push({p: [K.x(i), h + 0.14, 0], teks: r.teks, sub: r.label, c: wr(r.warna), o: prog(t, ta + 0.1, ta + 0.4), lebar: (VW / n) - 6}); return <Menara key={i} x={K.x(i)} h={h} w={K.w} c={wr(r.warna)} b={a.bahan} nyala={r.sorot ? 0.1 + 0.08 * Math.sin(t * 4) : 0} />; })}</group>, label: L};
  }
  return {isi: null, label: L};
};

// ------------------------------------------------------------------ kamera dan proyeksi label
const kamera = (a: DAdegan, t: number, dur: number) => {
  const e = Easing.inOut(Easing.sin)(Math.min(1, t / Math.max(dur, 0.1))); const k = (a.kamera ?? 0) % 4; const x = [0.9 - 1.8 * e, -0.9 + 1.7 * e, 0.35 * Math.sin(e * 3), -0.5 + 0.4 * e][k]; const z = [10.4, 10.4, 11.6 - 1.7 * e, 9.7 + 1.2 * e][k]; const y = [1.5, 1.8, 1.35 + 0.5 * e, 2.2 - 0.7 * e][k];
  const c = new THREE.PerspectiveCamera(34, 1080 / 1920, 0.1, 60); c.position.set(x, y, z); c.lookAt(0, 0.42, 0); c.updateMatrixWorld(); return c;
};
const Kam: React.FC<{c: THREE.PerspectiveCamera}> = ({c}) => { const {camera} = useThree(); camera.position.copy(c.position); camera.quaternion.copy(c.quaternion); camera.updateMatrixWorld(); return null; };
const kePiksel = (c: THREE.PerspectiveCamera, p: V3) => { const v = new THREE.Vector3(...p).project(c); return [(v.x * 0.5 + 0.5) * 1080, (-v.y * 0.5 + 0.5) * 1920]; };

const AdeganD: React.FC<{a: DAdegan; d: any; caps: Cap[]; t: number; dur: number; i: number}> = ({a, d, caps, t, dur, i}) => {
  const {width, height} = useVideoConfig(); const s = S[a.suasana]; const cam = kamera(a, t, dur); const H = bangun(a, d, caps, t, dur); const cermin = s.kilap < 0.4;
  return (<AbsoluteFill style={{background: s.bg}}>
    {/* 3D digambar 0,62x lalu dibesarkan: render ~2x lebih cepat, label tetap tajam karena HTML */}
    <div style={{position: 'absolute', left: 0, top: 0, width: Math.round(width * SK), height: Math.round(height * SK), transform: `scale(${width / Math.round(width * SK)}, ${height / Math.round(height * SK)})`, transformOrigin: '0 0'}}>
    <ThreeCanvas width={Math.round(width * SK)} height={Math.round(height * SK)} shadows camera={{fov: 34, position: [0, 1.5, 11], near: 0.1, far: 60}} gl={{antialias: true}}>
      <Kam c={cam} /><Lingkungan /><color attach="background" args={[s.bg]} /><fog attach="fog" args={[s.bg, 10.5, 20]} />
      <ambientLight intensity={0.22} color={s.kunci} />
      <spotLight position={[3.4, 6.2, 4.2]} angle={0.5} penumbra={0.9} intensity={118 * s.terang} color={s.kunci} castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-bias={-0.0006} target-position={[0, 0.5, 0]} />
      <spotLight position={[-4.5, 3.6, -1.6]} angle={0.8} penumbra={1} intensity={95} color={s.tepi} target-position={[0, 0.7, 0]} />
      <pointLight position={[0, 3.6, -2.2]} intensity={16} distance={9} color={s.kunci} />
      <Latar n={a.suasana} t={t + i * 7} seed={i * 5 + 3} />
      {cermin && H.isi && <group scale={[1, -1, 1]}>{H.isi}</group>}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.002, 0]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color={s.lantai} roughness={s.kilap + 0.25} metalness={0.25} roughnessMap={noise()} transparent={cermin} opacity={cermin ? 0.86 : 1} /></mesh>
      {H.isi}
      {Array.from({length: 26}, (_, k) => <mesh key={k} position={[-2.4 + 4.8 * acak(k), 0.2 + ((acak(k + 30) * 3.4 + t * 0.07 * (0.5 + acak(k + 8))) % 3.4), -2 + 5 * acak(k + 60)]}><sphereGeometry args={[0.008 + 0.012 * acak(k + 3), 6, 6]} /><meshBasicMaterial color={s.kunci} transparent opacity={0.45} /></mesh>)}
    </ThreeCanvas></div>
    {/* berkas cahaya */}
    <AbsoluteFill style={{background: `linear-gradient(118deg, rgba(0,0,0,0) 34%, ${s.kunci}22 44%, rgba(0,0,0,0) 56%)`, mixBlendMode: 'screen', transform: `translateX(${-40 + 80 * (t / Math.max(1, dur))}px)`}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 58% at 50% 40%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 54%, rgba(0,0,0,0.42) 74%, rgba(0,0,0,0.66) 100%)'}} />
    <Img src={staticFile('grain.png')} style={{position: 'absolute', width, height, opacity: 0.2}} />
    {H.label.filter((l) => l.teks && l.o > 0.01).map((l, k) => { const [x, y] = kePiksel(cam, l.p); const w = l.lebar ?? 430; const fs = fit(l.teks, w - 34, l.besar ? 66 : 50, 28, 0.6); const xx = Math.min(1080 - 60 - w / 2, Math.max(60 + w / 2, x));
      return <div key={k} style={{position: 'absolute', left: xx - w / 2, top: y, width: w, transform: `translateY(calc(-100% + ${(1 - l.o) * 26}px))`, opacity: l.o, display: 'flex', justifyContent: 'center'}}><div style={{background: 'rgba(8,13,26,0.80)', border: `2px solid ${l.c}AA`, borderRadius: 14, padding: '8px 16px 10px', textAlign: 'center', fontFamily: FONT, boxShadow: `0 10px 30px rgba(0,0,0,0.5), 0 0 26px ${l.c}33`, maxWidth: w, boxSizing: 'border-box'}}>{l.sub && <div style={{fontSize: fit(l.sub, (w - 34) * 1.9, 28, 24, 0.55), fontWeight: 700, color: '#C7D0DE', lineHeight: 1.1}}>{l.sub}</div>}<div style={{fontSize: fs, fontWeight: 900, color: '#FFFFFF', lineHeight: 1.1, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums'}}>{l.teks}</div></div></div>; })}
    {d?.judul && H.isi && <div style={{position: 'absolute', left: Z.x0, width: VW, top: 236, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: fit(d.judul, VW - 60, 50, 32, 0.58), color: '#FFFFFF', opacity: prog(t, 0, 0.35)}}><span style={{background: 'rgba(8,13,26,0.74)', borderRadius: 14, padding: '10px 26px', boxShadow: '0 10px 30px rgba(0,0,0,0.4)'}}>{d.judul}</span></div>}
  </AbsoluteFill>);
};

export const Data3DLayer: React.FC<{v: DSpec; scenes: {tpl: string; data: any; caps: any[]}[]; starts: number[]; durs: number[]; t: number; xf: number}> = ({v, scenes, starts, durs, t, xf}) => (
  <AbsoluteFill style={{background: '#000'}}>{starts.map((st, i) => { const tl = t - st; if (tl < -0.01 || tl > durs[i] + xf) return null; const a = v.adegan[Math.min(i, v.adegan.length - 1)]; const o = i === 0 ? 1 : Math.min(1, Math.max(0, tl) / xf);
    return <AbsoluteFill key={i} style={{opacity: o}}><AdeganD a={a} d={scenes[i]?.data} caps={(scenes[i]?.caps ?? []) as Cap[]} t={Math.max(0, tl)} dur={durs[i]} i={i} /></AbsoluteFill>; })}</AbsoluteFill>);

/** true = data sudah digambar sebagai benda 3D, panel tidak perlu */
export const DATA3D_PENUH = new Set<DBentuk>(['menara', 'potong', 'garis', 'timbangan', 'kereta', 'undakan']);

/** Poin daftar sebagai lempeng kaca yang berdiri di ruang, bukan daftar centang. */
export const Lempeng: React.FC<{d: any; caps: Cap[]; t: number; accent: string}> = ({d, caps, t, accent}) => { const I = (d.items ?? []) as any[]; const n = I.length; const rh = Math.min(200, 640 / Math.max(1, n)); return <AbsoluteFill style={{perspective: 1500}}>
  <div style={{position: 'absolute', left: Z.x0, width: VW, top: 236, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: fit(d.judul ?? '', VW, 54, 34, 0.58), color: '#FFF'}}><span style={{background: 'rgba(8,13,26,0.74)', borderRadius: 14, padding: '10px 26px'}}>{d.judul}</span></div>
  {I.map((it, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = pantul(t, ta); const aktif = i === n - 1 || t < revealAt(caps, i + 1, n); return <div key={i} style={{position: 'absolute', left: Z.x0, width: VW, top: 350 + i * (rh + 14), height: rh, borderRadius: 18, boxSizing: 'border-box', background: aktif ? 'rgba(12,19,38,0.86)' : 'rgba(12,19,38,0.80)', border: `2px solid ${aktif ? accent : 'rgba(255,255,255,0.18)'}`, boxShadow: aktif ? `0 24px 60px rgba(0,0,0,0.55), 0 0 40px ${accent}33` : '0 14px 34px rgba(0,0,0,0.4)', transform: `translateZ(${aktif ? 30 : -40}px) rotateY(${(i % 2 ? -1 : 1) * (26 * (1 - k) + (aktif ? 5 : 2))}deg) translateX(${(i % 2 ? 1 : -1) * 260 * (1 - k)}px)`, opacity: Math.min(1, k * 1.6), display: 'flex', alignItems: 'center', gap: 26, padding: '0 34px', fontFamily: FONT, color: '#FFF'}}>
    <div style={{fontSize: 84, fontWeight: 900, color: accent, lineHeight: 1, opacity: aktif ? 1 : 0.6}}>{i + 1}</div><div style={{minWidth: 0}}><div style={{fontSize: fit(it.t, (VW - 190) * 1.75, 46, 30, 0.58), fontWeight: 900, lineHeight: 1.12}}>{it.t}</div>{it.s && <div style={{fontSize: fit(it.s, (VW - 190) * 1.9, 36, 30, 0.55), fontWeight: 700, color: '#DCE3EE', marginTop: 4}}>{it.s}</div>}</div></div>; })}</AbsoluteFill>; };
