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

export type DSuasana = 'ruang' | 'brankas' | 'bursa' | 'kota' | 'pilar' | 'kilang' | 'pelabuhan' | 'arsip' | 'gudang' | 'langit';
export type DBentuk = 'menara' | 'potong' | 'garis' | 'timbangan' | 'panah' | 'runtuh' | 'lempeng' | 'panel' | 'kereta' | 'dua_arah' | 'undakan'
  | 'iris' // dua balok sama besar dipotong beda tebal (30 Des 2026)
  | 'bagi' // satu lempeng dibagi jumlah orang, pecahan boleh (2 Jan 2027)
  | 'pasir' // dua jam pasir: menit kerja per harga, dulu dan sekarang (31 Des 2026)
  | 'jam_pasir' | 'retakan' | 'gerbang' | 'domino' | 'pusaran' | 'pendulum' | 'lensa' | 'gelembung' // pembuka (26 Des 2026)
  | 'rebah' | 'tabung' | 'gunung' // data (26 Des 2026)
  | 'lingkaran' // 12 orang melingkar, uang berpindah (arisan, 27 Des 2026)
  | 'truk' // truk kelebihan muatan: arah -1 jalan retak lalu amblas, arah 1 muatan dipangkas dan bolak-balik (1 Jan 2027, khusus truk_odol)
  | 'seratus'; // dari tiap 100 orang, berapa (27 Des 2026)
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
  // 26 Des 2026: arsip (dokumen, aturan lama), gudang (barang, harga pangan), langit (target, masa depan)
  arsip: {bg: '#17201C', kunci: '#FFE0A8', tepi: '#5FBF95', lantai: '#2B2A20', kilap: 0.3, terang: 0.95},
  gudang: {bg: '#1A1C20', kunci: '#FFE3B8', tepi: '#7FA6D9', lantai: '#33353A', kilap: 0.4, terang: 0.95},
  langit: {bg: '#5A4A6E', kunci: '#FFD2A6', tepi: '#FF9F86', lantai: '#4B4263', kilap: 0.3, terang: 1},
};

let _noise: THREE.CanvasTexture | null = null;
const noise = () => {
  if (_noise) return _noise;
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d')!; const im = x.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = 150 + 90 * acak(i) * (0.6 + 0.4 * acak(Math.floor(i / 7))); im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); _noise = new THREE.CanvasTexture(c); _noise.wrapS = _noise.wrapT = THREE.RepeatWrapping; _noise.repeat.set(2, 2); return _noise;
};
// satu orang kecil (badan + kepala) sebagai satu bentuk, dipakai 100x per kelompok
let _orang: THREE.BufferGeometry | null = null;
const orang = () => {
  if (_orang) return _orang;
  const p = [new THREE.Vector2(0, 0), new THREE.Vector2(0.036, 0), new THREE.Vector2(0.046, 0.05), new THREE.Vector2(0.034, 0.084), new THREE.Vector2(0.014, 0.092), new THREE.Vector2(0.026, 0.1), new THREE.Vector2(0.031, 0.118), new THREE.Vector2(0.024, 0.138), new THREE.Vector2(0, 0.147)];
  _orang = new THREE.LatheGeometry(p, 14); return _orang;
};
let _senja: THREE.CanvasTexture | null = null;
const senja = () => {
  if (_senja) return _senja;
  const c = document.createElement('canvas'); c.width = 4; c.height = 512; const x = c.getContext('2d')!; const g = x.createLinearGradient(0, 0, 0, 512);
  ([[0, '#3B2F5C'], [0.35, '#6E4A78'], [0.58, '#B56D7C'], [0.74, '#EE9E72'], [0.85, '#FFD09A'], [1, '#FFD09A']] as [number, string][]).forEach(([q, w]) => g.addColorStop(q, w));
  x.fillStyle = g; x.fillRect(0, 0, 4, 512); _senja = new THREE.CanvasTexture(c); _senja.colorSpace = THREE.SRGBColorSpace; return _senja;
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
  if (n === 'arsip') return <group position={[0, 0, -3.6]}>
    <Kotak p={[0, 3, -0.45]} s={[14, 9, 0.1]} c="#2A2018" r={0.9} m={0} bayang={false} />
    {Array.from({length: 6}, (_, r) => <group key={r}><Kotak p={[0, 0.35 + r * 0.92, 0]} s={[9, 0.07, 0.6]} c="#6B4A2C" r={0.6} />
      {Array.from({length: 27}, (_, i) => { const q = r * 31 + i + seed; if (acak(q * 3) < 0.13) return null; const h = 0.5 + 0.26 * acak(q); return <Kotak key={i} p={[-3.4 + i * 0.262, 0.39 + r * 0.92 + h / 2, 0.02]} s={[0.17 + 0.06 * acak(q + 5), h, 0.42]} rot={[0, 0, acak(q * 7) > 0.88 ? 0.13 : 0]} c={['#7C2F2A', '#2F5A4A', '#B08A4A', '#34495F', '#8C7A62'][Math.floor(acak(q * 5) * 5)]} r={0.8} m={0} bayang={false} />; })}</group>)}
    {[-3.55, -1.2, 1.2, 3.55].map((x) => <Kotak key={x} p={[x, 3, 0]} s={[0.12, 6, 0.64]} c="#5A3D24" r={0.6} />)}
    <group position={[1.75, 0, 0.75]} rotation={[-0.14, 0, 0]}>{[-0.28, 0.28].map((x) => <Kotak key={x} p={[x, 2.2, 0]} s={[0.06, 4.4, 0.06]} c="#B98A50" r={0.5} />)}{Array.from({length: 11}, (_, i) => <Kotak key={i} p={[0, 0.35 + i * 0.38, 0]} s={[0.56, 0.05, 0.06]} c="#B98A50" r={0.5} />)}</group>
    <pointLight position={[-1.6, 3.6, 1.6]} color="#FFD79A" intensity={5} distance={6} decay={2} /></group>;
  if (n === 'gudang') return <group position={[0, 0, -3.8]}>
    <Kotak p={[0, 3, -0.9]} s={[16, 9, 0.1]} c="#3A3E45" r={0.8} m={0.3} bayang={false} />
    {[0.05, 1.45, 2.85, 4.25].map((y, r) => <group key={y}><Kotak p={[0, y, 0]} s={[9.4, 0.09, 1]} c="#D9702B" r={0.5} m={0.4} />
      {Array.from({length: 9}, (_, i) => { const q = r * 17 + i + seed; if (acak(q * 3) < 0.16) return null; const h = 0.55 + 0.6 * acak(q); const w = 0.6 + 0.22 * acak(q + 3); return <group key={i} position={[-3.9 + i * 0.97, y + 0.05 + h / 2, 0.05]}><Kotak p={[0, 0, 0]} s={[w, h, 0.75]} c={['#B98B57', '#A67845', '#C79C6A'][q % 3 | 0]} r={0.9} m={0} bayang={false} /><Kotak p={[0, 0, 0.38]} s={[0.09, h, 0.01]} c="#E0C9A0" r={0.8} m={0} bayang={false} /></group>; })}</group>)}
    {[-3.6, -1.2, 1.2, 3.6].map((x) => <Kotak key={x} p={[x, 2.9, 0.48]} s={[0.12, 5.9, 0.1]} c="#2F5E9E" r={0.5} m={0.5} />)}
    {[-1.7, 1.7].map((x, i) => <group key={x} position={[x, 4.7, 1.8]} rotation={[0, 0, 0.05 * Math.sin(t * 1.1 + i * 2)]}><mesh position={[0, 0.6, 0]}><cylinderGeometry args={[0.012, 0.012, 1.2, 6]} /><Mat c="#20242A" /></mesh><mesh><coneGeometry args={[0.36, 0.3, 24, 1, true]} /><meshStandardMaterial color="#2B3038" side={THREE.DoubleSide} metalness={0.6} roughness={0.4} /></mesh><mesh position={[0, -0.1, 0]}><sphereGeometry args={[0.12, 14, 14]} /><meshBasicMaterial color="#FFE9C0" /></mesh></group>)}</group>;
  if (n === 'langit') return <group position={[0, 0, -5]}>
    <mesh position={[0, 3, -2.5]}><planeGeometry args={[26, 12]} /><meshBasicMaterial fog={false} map={senja()} /></mesh>
    <mesh position={[0.9, 2.1 + 0.02 * t, -2.2]}><circleGeometry args={[0.95, 48]} /><meshBasicMaterial fog={false} color="#FFE2A8" /></mesh>
    {[1.25, 1.6].map((r, i) => <mesh key={r} position={[0.9, 2.1 + 0.02 * t, -2.3 - i * 0.05]}><circleGeometry args={[r, 48]} /><meshBasicMaterial fog={false} color="#FFC58A" transparent opacity={0.28 - i * 0.1} /></mesh>)}
    {Array.from({length: 46}, (_, i) => { const l = i % 3; const x = -5.5 + 11 * acak(i + seed) + (0.05 + 0.04 * l) * t; const s = 0.55 + 0.75 * acak(i * 3 + seed); return <mesh key={i} position={[x, 0.1 + 0.28 * acak(i * 5) + (2 - l) * 0.24, -1.5 + l * 1.3]} scale={[s * 1.7, s * 0.55, s * 0.8]}><sphereGeometry args={[0.6, 18, 14]} /><meshStandardMaterial color={['#C98FA0', '#E3AFA4', '#F3D3C2'][l]} roughness={1} metalness={0} fog={false} emissive={['#C98FA0', '#E3AFA4', '#F3D3C2'][l]} emissiveIntensity={0.22} /></mesh>; })}</group>;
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

// truk bak dilihat dari samping, menghadap +x, panjang ~2 unit. `baris` tumpukan muatan; `label` = berapa kotak (dari kiri atas) yang sudah berlabel harga
const PETI = ['#C79C6A', '#B98B57', '#D6AE7C', '#A67845'];
const Truk: React.FC<{baris: number; c: string; putar: number; goyang: number; harga?: (q: number) => number; tanpa?: number}> = ({baris, c, putar, goyang, harga, tanpa}) => <group>
  <Kotak p={[-0.06, 0.3, 0]} s={[1.92, 0.07, 0.42]} c="#2A2F38" r={0.5} m={0.7} />
  <Kotak p={[0.72, 0.64, 0]} s={[0.44, 0.62, 0.58]} c={c} r={0.28} m={0.35} e={0.08} />
  <Kotak p={[0.77, 0.76, 0]} s={[0.25, 0.22, 0.592]} c="#1B2A3C" r={0.06} m={0.5} e={0.1} /><Kotak p={[0.94, 0.76, 0]} s={[0.012, 0.24, 0.48]} c="#1B2A3C" r={0.06} m={0.5} e={0.1} />
  <Kotak p={[0.95, 0.4, 0]} s={[0.05, 0.12, 0.58]} c="#C9D2E0" r={0.3} m={0.9} />{[-0.2, 0.2].map((z) => <mesh key={z} position={[0.955, 0.5, z]}><sphereGeometry args={[0.05, 14, 14]} /><meshBasicMaterial color="#FFF2C4" /></mesh>)}
  <Kotak p={[-0.25, 0.38, 0]} s={[1.46, 0.08, 0.58]} c="#4A5568" r={0.4} m={0.7} />
  {[-0.98, 0.48].map((x) => <Kotak key={x} p={[x, 0.55, 0]} s={[0.05, 0.3, 0.58]} c={c} r={0.35} m={0.4} />)}
  {Array.from({length: baris * 4}, (_, q) => { if (q === tanpa) return null; const r = Math.floor(q / 4), k = q % 4; const g = goyang * r * r * 0.012; const h = harga ? harga(q) : 0;
    return <group key={q} position={[-0.78 + k * 0.35 + g + (acak(q) - 0.5) * 0.02, 0.56 + r * 0.265, (acak(q + 4) - 0.5) * 0.04]} rotation={[0, (acak(q + 2) - 0.5) * 0.08, -g * 0.5]}><Kotak p={[0, 0, 0]} s={[0.335, 0.255, 0.5]} c={PETI[q % 4]} r={0.85} m={0} e={0.04 + 0.16 * h} /><Kotak p={[0, 0, 0]} s={[0.06, 0.259, 0.506]} c="#EAD9B8" r={0.8} m={0} bayang={false} />
      {h > 0.01 && <group position={[0.07, -0.01, 0.262]} scale={[h, h, h]} rotation={[0, 0, -0.14]}><Kotak p={[0, 0, 0]} s={[0.15, 0.11, 0.016]} c="#E5372B" r={0.4} m={0} e={0.5} bayang={false} /><Kotak p={[0.012, 0, 0.01]} s={[0.08, 0.02, 0.008]} c="#FFFFFF" r={0.5} m={0} e={0.7} bayang={false} /></group>}</group>; })}
  {[0.68, -0.42, -0.74].map((x) => [-0.25, 0.25].map((z) => <group key={`${x}${z}`} position={[x, 0.16, z]} rotation={[0, 0, -putar]}><mesh rotation={[Math.PI / 2, 0, 0]} castShadow><cylinderGeometry args={[0.16, 0.16, 0.12, 28]} /><Mat c="#15181D" r={0.9} m={0} /></mesh><mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.085, 0.085, 0.13, 20]} /><Mat c="#AEB7C4" r={0.3} m={0.9} /></mesh><Kotak p={[0, 0, 0]} s={[0.15, 0.03, 0.136]} c="#5D6B82" r={0.4} m={0.8} bayang={false} /></group>))}
</group>;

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
  if (a.bentuk === 'iris' && n === 2) { // riset harian 30 Des 2026: dua balok sama besar (d.utuh), pisau datar memotong lapisan atas setebal nilai/utuh, lapisan meluncur keluar lalu jatuh
    const utuh = Math.max(Number(d?.utuh) || 0, max); const H0 = HMAX * 0.92; const muncul = pantul(t, 0.1); const xs = [-0.62, 0.62]; let sorot: V3 | null = null; let besar = -1;
    const isi = R.map((r, i) => { const ta = revealAt(caps, i, n) + 0.2; const tb = H0 * Math.min(1, Math.abs(r.nilai) / utuh); const sisa = H0 - tb; const sx = i ? 1 : -1;
      const pisau = prog(t, ta, ta + 0.32, Easing.inOut(Easing.cubic)); const geser = prog(t, ta + 0.38, ta + 0.9, Easing.out(Easing.cubic)); const jatuh = prog(t, ta + 0.9, ta + 1.3, Easing.in(Easing.quad));
      const lx = xs[i] + sx * (0.08 * pisau + 0.5 * geser); const ly = sisa * (1 - jatuh) + 0.004 + 0.03 * pisau * (1 - jatuh); const miring = sx * 0.22 * geser * (1 - jatuh);
      if (r.nilai > (besar < 0 ? -Infinity : R[besar].nilai)) besar = i;
      if (t > ta + 0.4) L.push({p: [xs[i], sisa * muncul + 0.2, 0], teks: r.teks, sub: r.label, c: wr(r.warna), o: prog(t, ta + 0.4, ta + 0.7), lebar: 400}); // label di atas sisa balok, potongan jatuh ke depan
      if (i === besar && t > ta) sorot = [lx, ly + tb / 2, 0.8];
      return <group key={i}><Menara x={xs[i]} h={sisa * muncul} w={0.86} c={t > ta ? '#C9D2E0' : wr('biru')} b={a.bahan} nyala={0.04} />
        <group position={[lx, ly * muncul, 0.8 * jatuh]} rotation={[0, 0, miring]}><Menara x={0} h={tb * muncul} w={0.86} c={t > ta ? wr(r.warna || 'merah') : wr('biru')} b={a.bahan} nyala={0.3 * pisau} /></group>
        {pisau > 0 && pisau < 1 && <mesh position={[xs[i] - sx * 0.6 + sx * 1.2 * pisau, sisa, 0.02]}><boxGeometry args={[0.5, 0.012, 1]} /><meshStandardMaterial color="#E8EEF6" metalness={1} roughness={0.12} emissive="#FFF3D6" emissiveIntensity={0.5} /></mesh>}
        {t > ta + 0.15 && t < ta + 0.6 && <mesh position={[xs[i], sisa + 0.004, 0.1]} scale={[1.6 * prog(t, ta + 0.15, ta + 0.3), 1, 1]}><boxGeometry args={[1, 0.016, 0.9]} /><meshBasicMaterial color="#FFF3D6" transparent opacity={1 - prog(t, ta + 0.3, ta + 0.6)} /></mesh>}</group>; });
    return {isi: <group>{isi}{sorot && <pointLight position={sorot} intensity={2.6} distance={2.6} color="#FF6A4A" />}</group>, label: L};
  }
  if (a.bentuk === 'bagi' && n === 2) { // riset harian 2 Jan 2027: satu lempeng (baris 0, jumlah bersama) dibagi d.bagi bagian sama lebar (boleh pecahan), tiap potongan
    // jatah satu (baris 1). Pisau turun di tiap batas, lempeng mengendap sedikit, potongan melompat berpisah lalu mendarat; potongan sisa pecahan abu-abu.
    const k = Math.max(1.01, Number(d?.bagi) || R[0].nilai / Math.max(1e-9, R[1].nilai)); const m = Math.ceil(k - 1e-6); const W = 2.3, T = 0.34, D = 0.72, gap = Math.min(0.16, 0.9 / m);
    const muncul = pantul(t, 0.1); const t1 = revealAt(caps, 1, n); const endap = prog(t, t1 + 0.3, t1 + 0.5) * (1 - prog(t, t1 + 0.5, t1 + 0.62)); const y0 = 0.32;
    const kepala = R[0], satu = R[1]; let sorot: V3 | null = null;
    const isi = Array.from({length: m}, (_, j) => { const f = Math.min(1, k - j); const w = (W * f) / k; const x0 = -W / 2 + (W * j) / k + w / 2;
      const a0 = t1 + 0.5 + 0.07 * j; const lompat = prog(t, a0, a0 + 0.5, Easing.inOut(Easing.sin)); const geser = prog(t, a0, a0 + 0.5, Easing.out(Easing.back(1.4)));
      const x = x0 + (j - (m - 1) / 2) * gap * geser; const y = y0 + T / 2 + 0.28 * Math.sin(Math.PI * lompat) - 0.04 * endap; const goyang = lompat >= 1 ? 0.05 * Math.exp(-5 * (t - a0 - 0.5)) * Math.sin(14 * (t - a0 - 0.5)) : 0;
      const pisah = t > t1 + 0.5; const c = !pisah ? wr(kepala.warna || 'emas') : f < 0.999 ? '#7C8AA0' : wr(satu.warna || 'biru');
      if (j === 0 && pisah) sorot = [x, y + 0.5, 0.9];
      return <group key={j} position={[x, y * muncul, 0]} rotation={[0, 0, goyang]} scale={[1, 1 - 0.18 * endap, 1]}><Kotak p={[0, 0, 0]} s={[w - (pisah ? 0.012 : 0), T * muncul, D]} c={c} r={0.35} m={0.25} e={pisah && j === 0 ? 0.28 : 0.08} /></group>; });
    const pisau = Array.from({length: m - 1}, (_, j) => { const tj = t1 + 0.05 + 0.09 * j; const q = prog(t, tj, tj + 0.18, Easing.in(Easing.quad)); if (t < tj || t > tj + 0.45) return null;
      const x = -W / 2 + (W * (j + 1)) / k; return <group key={`p${j}`}><mesh position={[x, y0 + T + 0.5 - 0.5 * q, 0]}><boxGeometry args={[0.014, 0.5, D + 0.1]} /><meshStandardMaterial color="#E8EEF6" metalness={1} roughness={0.12} emissive="#FFF3D6" emissiveIntensity={0.5} transparent opacity={1 - prog(t, tj + 0.25, tj + 0.45)} /></mesh>
        <mesh position={[x, y0 + T / 2, D / 2 + 0.01]}><boxGeometry args={[0.02, T * q, 0.01]} /><meshBasicMaterial color="#FFF3D6" transparent opacity={1 - prog(t, tj + 0.2, tj + 0.45)} /></mesh></group>; });
    L.push({p: [0, y0 + T + 0.3, 0], teks: kepala.teks, sub: kepala.label, c: wr(kepala.warna || 'emas'), o: prog(t, 0.3, 0.6) * (1 - prog(t, t1 + 0.35, t1 + 0.6)), besar: true});
    const x1 = -W / 2 + W / k / 2 - ((m - 1) / 2) * gap; if (t > t1 + 0.9) L.push({p: [x1, y0 + T + 0.55, 0], teks: satu.teks, sub: satu.label, c: wr(satu.warna || 'biru'), o: prog(t, t1 + 0.9, t1 + 1.2), lebar: 380});
    return {isi: <group>{isi}{pisau}<Kotak p={[0, y0 / 2, -0.05]} s={[W + 0.5, y0, D + 0.3]} c="#4A3626" r={0.7} m={0.05} />{sorot && <pointLight position={sorot} intensity={2.6} distance={2.6} color="#FFC070" />}</group>, label: L};
  }
  if (a.bentuk === 'pasir' && n === 2) { // riset harian 31 Des 2026: dua jam pasir berkapasitas sama (d.penuh menit), pasir setinggi nilai/penuh turun ke bawah saat barisnya diucapkan
    const penuh = Math.max(Number(d?.penuh) || 60, max); const xs = [-0.66, 0.66]; const muncul = pantul(t, 0.1); const HB = 0.78, RB = 0.4, LH = 0.04, y0 = 0.09, leher = y0 + HB; let sorot: V3 | null = null;
    const kaca = (y: number, atas: boolean) => <mesh position={[0, y, 0]} rotation={[atas ? 0 : Math.PI, 0, 0]}><cylinderGeometry args={[RB + 0.02, LH, HB, 40, 1, true]} /><meshStandardMaterial color="#CFE6FF" transparent opacity={0.18} roughness={0.05} metalness={0.2} side={THREE.DoubleSide} depthWrite={false} /></mesh>;
    const isi = R.map((r, i) => { const ta = revealAt(caps, i, n) + 0.15; const f = Math.min(1, Math.abs(r.nilai) / penuh); const alir = prog(t, ta + 0.25, ta + 0.25 + 0.6 + 1.4 * f, Easing.inOut(Easing.sin));
      const hu = HB * f * (1 - alir), hp = HB * f * alir; const c = wr(r.warna || 'emas'); const jalan = alir > 0.001 && alir < 0.999;
      const lebar = (h: number) => LH + (RB - LH) * (h / HB); // jari-jari kaca pada ketinggian h dari leher
      if (t > ta) L.push({p: [xs[i], y0 + 2 * HB + 0.32, 0], teks: r.teks, sub: r.label, c, o: prog(t, ta, ta + 0.3), lebar: 400});
      if (t > ta && f >= 0.5) sorot = [xs[i], leher, 0.9];
      return <group key={i} position={[xs[i], 0, 0]} scale={[muncul, muncul, muncul]} rotation={[0, 0.25 * Math.sin(t * 0.4 + i), 0]}>
        {[0.04, y0 + 2 * HB + 0.05].map((y) => <mesh key={y} position={[0, y, 0]} castShadow receiveShadow><cylinderGeometry args={[0.5, 0.53, 0.08, 40]} /><Mat c="#6B4A2E" r={0.55} m={0.2} /></mesh>)}
        {[0, 1, 2].map((k) => <mesh key={k} position={[0.47 * Math.cos(k * 2.094 + 0.4), leher, 0.47 * Math.sin(k * 2.094 + 0.4)]} castShadow><cylinderGeometry args={[0.025, 0.025, 2 * HB + 0.06, 10]} /><Mat c="#8A6440" r={0.45} m={0.3} /></mesh>)}
        {hu > 0.004 && <mesh position={[0, leher + hu / 2, 0]}><cylinderGeometry args={[lebar(hu) - 0.015, LH, hu, 36]} /><Mat c={c} r={0.95} m={0} e={0.22} /></mesh>}
        {hp > 0.004 && <mesh position={[0, y0 + hp / 2, 0]}><cylinderGeometry args={[Math.max(0.02, RB - (RB - LH) * (hp / HB) - 0.015), RB - 0.015, hp, 36]} /><Mat c={c} r={0.95} m={0} e={0.22} /></mesh>}
        {jalan && <mesh position={[0, y0 + hp + (leher - y0 - hp) / 2, 0]}><cylinderGeometry args={[0.012, 0.012, Math.max(0.01, leher - y0 - hp), 6]} /><meshBasicMaterial color={c} /></mesh>}
        {kaca(leher + HB / 2, true)}{kaca(y0 + HB / 2, false)}</group>; });
    return {isi: <group>{isi}{sorot && <pointLight position={sorot} intensity={2.4} distance={2.6} color="#FFB060" />}</group>, label: L};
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
      if (r) L.push({p: [X(i), h + 0.5, 0.2], teks: r.teks, sub: r.label, c, o: prog(t, tA[i - 1] + 0.55, tA[i - 1] + 0.85), lebar: Math.min(300, VW / m + 30)});
      return <group key={i}><Kotak p={[X(i), (h * k) / 2, 0]} s={[cw * 0.98, h * k, 0.95]} c={i ? c : '#5A6A86'} r={a.bahan === 'kaca' ? 0.1 : 0.35} m={0.25} e={i && i === bi ? 0.22 : 0.06} o={a.bahan === 'kaca' ? 0.82 : 1} />
        {i > 0 && <mesh position={[X(i) - cw * 0.49, h * k + 0.012, 0.02]}><boxGeometry args={[0.03, 0.02, 0.97]} /><meshBasicMaterial color="#FF5A48" /></mesh>}</group>; });
    // debu kecil saat bola mendarat (riset harian 27 Des 2026, lapisan "udara"): 10 butir menyebar rendah lalu mengendap dan pudar 0,6 dtk
    const dk = bi ? prog(t, ta + 0.6, ta + 1.2, Easing.out(Easing.cubic)) : 0;
    const debu = dk > 0 && dk < 1 ? Array.from({length: 10}, (_, j) => { const sd = j + bi * 13; const ar = (j / 10) * Math.PI * 2 + acak(sd); const jr = (0.18 + 0.4 * acak(sd + 5)) * dk;
      return <mesh key={`d${j}`} position={[x1 + Math.cos(ar) * jr * 1.4, y1 + 0.03 + 0.14 * Math.sin(Math.PI * Math.min(1, dk * 1.6)) * acak(sd + 9), Math.sin(ar) * jr * 0.6 + 0.05]}>
        <sphereGeometry args={[0.035 + 0.03 * acak(sd + 2), 8, 8]} /><meshBasicMaterial color="#F3EAD6" transparent opacity={0.9 * (1 - dk)} depthWrite={false} /></mesh>; }) : null;
    return {isi: <group>{anak}{debu}<mesh position={[bx, by, 0.05]} scale={[1 + 0.25 * tekan, 1 - 0.3 * tekan, 1 + 0.25 * tekan]} castShadow><sphereGeometry args={[rb, 32, 32]} /><Mat c="#F4F1EA" r={0.2} m={0.6} e={0.1} /></mesh>
      <pointLight position={[bx, by + 0.9, 0.9]} intensity={2.6} distance={2.6} color={bi >= n ? '#FF5A48' : '#FFE2B0'} /></group>, label: L};
  }
  if (a.bentuk === 'dua_arah') { // satu naik ke atas, satu amblas ke bawah: dua hasil dari hal yang sama
    const tb = caps[1]?.at ?? dur * 0.5; const k1 = pantul(t, 0.1), k2 = prog(t, tb, tb + 0.7, Easing.in(Easing.quad)); const ap = 0.05 * Math.sin(t * 2.2);
    const Pn = (x: number, y: number, s: number, c: string, turun: boolean, o: number) => <group position={[x, y, 0]} scale={s} rotation={[0, 0.22 * Math.sin(t * 0.8 + x), turun ? 0 : Math.PI]}><Kotak p={[0, 0.42, 0]} s={[0.4, 0.84, 0.3]} c={c} r={0.22} m={0.2} e={0.4 * o} /><mesh position={[0, -0.26, 0]} rotation={[Math.PI, Math.PI / 4, 0]} castShadow><coneGeometry args={[0.6, 0.64, 4]} /><Mat c={c} r={0.22} m={0.2} e={0.4 * o} /></mesh></group>;
    return {isi: <group>{Pn(-0.72, 0.2 + 0.62 * k1 + ap, 0.95 * k1, '#12B76A', false, 1)}{k2 > 0.01 && Pn(0.72, 1.75 - 1.17 * k2 - ap, 0.95, '#E5372B', true, 1)}<pointLight position={[0.8, 1, 1.2]} intensity={2.5 * k2} distance={3} color="#FF4433" /></group>, label: L};
  }
  // ---------------------------------------------------------------- pembuka tambahan (pemilik 26 Des 2026 13:16: variasi lebih banyak; panah jenuh 83%)
  const tk = caps[1]?.at ?? dur * 0.5; // saat kalimat kedua mulai: titik kejadian
  const cb = wr(a.arah === 1 ? 'hijau' : 'merah');
  if (a.bentuk === 'jam_pasir') { // waktu yang habis
    const k = Math.min(1, t / Math.max(dur, 1)); const sa = Math.cbrt(Math.max(0.02, 1 - 0.9 * k)), sb = Math.cbrt(0.04 + 0.9 * k);
    const Kr: React.FC<{y: number; b: boolean}> = ({y, b}) => <mesh position={[0, y, 0]} rotation={[b ? Math.PI : 0, 0, 0]}><coneGeometry args={[0.6, 0.86, 40, 1, true]} /><meshStandardMaterial color="#CFE6FF" transparent opacity={0.2} roughness={0.05} metalness={0.2} side={THREE.DoubleSide} depthWrite={false} /></mesh>;
    return {isi: <group rotation={[0, 0.3 * Math.sin(t * 0.5), 0]}>{[0.06, 1.88].map((y) => <mesh key={y} position={[0, y, 0]} castShadow receiveShadow><cylinderGeometry args={[0.74, 0.78, 0.12, 40]} /><Mat c="#B5852F" r={0.25} m={0.95} /></mesh>)}{[0, 1, 2].map((i) => <mesh key={i} position={[0.66 * Math.cos(i * 2.094 + 0.5), 0.97, 0.66 * Math.sin(i * 2.094 + 0.5)]} castShadow><cylinderGeometry args={[0.035, 0.035, 1.8, 12]} /><Mat c="#D9A94C" r={0.25} m={0.95} /></mesh>)}
      <mesh position={[0, 0.97 + 0.4 * sa, 0]} rotation={[Math.PI, 0, 0]} scale={[sa, sa, sa]}><coneGeometry args={[0.55, 0.8, 36]} /><Mat c="#F0A020" r={0.9} m={0} e={0.25} /></mesh><mesh position={[0, 0.13 + 0.3 * sb, 0]} scale={[sb, sb, sb]}><coneGeometry args={[0.55, 0.6, 36]} /><Mat c="#F0A020" r={0.9} m={0} e={0.25} /></mesh>
      <mesh position={[0, 0.55, 0]}><cylinderGeometry args={[0.018, 0.018, 0.84, 8]} /><meshBasicMaterial color="#FFC860" /></mesh><Kr y={1.4} b /><Kr y={0.54} b={false} /></group>, label: L};
  }
  if (a.bentuk === 'retakan') { // anggapan yang pecah: bola baja menghantam pelat kaca tepat di kalimat kedua
    const q = t - tk; const z = q < 0 ? interpolate(q, [-0.35, 0], [4.5, 0.16], J) : 0.16; const by = q < 0 ? 1.12 : Math.max(0.17, 1.12 - 2.4 * q * q); const g = q > 0 && q < 0.4 ? 0.03 * Math.sin(q * 90) * (1 - q / 0.4) : 0;
    return {isi: <group position={[g, 0, 0]}><Kotak p={[0, 1.06, 0]} s={[2.1, 1.75, 0.07]} c="#6FB4FF" r={0.06} m={0.1} e={0.16} o={0.42} />{[-1, 1].map((s) => <Kotak key={s} p={[s * 1.08, 1.02, 0]} s={[0.07, 1.98, 0.14]} c="#C9D2E0" r={0.25} m={0.9} />)}{[0.12, 1.96].map((y) => <Kotak key={y} p={[0, y, 0]} s={[2.2, 0.07, 0.14]} c="#C9D2E0" r={0.25} m={0.9} />)}
      {q > 0 && Array.from({length: 13}, (_, i) => { let x = 0, y = 1.12, s = (i / 13) * Math.PI * 2 + 0.3 * acak(i); return [0, 1, 2].map((j) => { const p = prog(q, 0.03 + j * 0.16, 0.14 + j * 0.16); const w = 0.2 + 0.2 * acak(i * 3 + j); s += (acak(i * 5 + j) - 0.5) * 0.7; const x0 = x, y0 = y; x += Math.cos(s) * w; y += Math.sin(s) * w; if (p <= 0 || Math.abs(x) > 1.05 || y > 1.92 || y < 0.17) return null; return <Kotak key={`${i}-${j}`} p={[x0 + (Math.cos(s) * w * p) / 2, y0 + (Math.sin(s) * w * p) / 2, 0.045]} s={[w * p, 0.02 - j * 0.004, 0.012]} rot={[0, 0, s]} c="#FFFFFF" r={0.3} m={0} e={0.9} bayang={false} />; }); })}
      {q > 0.03 && Array.from({length: 14}, (_, i) => { const r = q - 0.03; const y = Math.max(0.03, 1.12 + (acak(i) - 0.3) * 0.7 + 0.9 * acak(i + 3) * r - 3 * r * r); return <Kotak key={`s${i}`} p={[(acak(i + 7) - 0.5) * (0.4 + 1.8 * Math.min(r, 0.8)), y, 0.12 + Math.min(r, 0.8) * (0.3 + acak(i + 9))]} s={[0.05 + 0.08 * acak(i), 0.05 + 0.06 * acak(i + 1), 0.015]} rot={y <= 0.031 ? [1.57, 0, i] : [r * 6, i, r * 5]} c="#BFE0FF" r={0.08} e={0.4} />; })}
      {q > -0.35 && <mesh position={[0, by, z]} castShadow><sphereGeometry args={[0.17, 32, 32]} /><Mat c="#D5DAE2" r={0.12} m={1} /></mesh>}<pointLight position={[0, 1.2, 1]} intensity={q > 0 ? 5 * Math.exp(-3 * q) + 0.6 : 0.6} distance={3} color="#DDF0FF" /></group>, label: L};
  }
  if (a.bentuk === 'gerbang') { // sesuatu yang selama ini tertutup, terbuka di kalimat kedua
    const b = prog(t, tk - 0.35, tk + 1.0, Easing.inOut(Easing.cubic)); const sinar = 0.15 + 0.85 * b;
    return {isi: <group><Kotak p={[0, 0.98, -0.32]} s={[1.72, 1.9, 0.02]} c="#FFE7B0" r={1} m={0} e={0.4 + 1.3 * b} bayang={false} />{[-1, 1].map((s) => <Kotak key={s} p={[s * 0.98, 1.0, -0.05]} s={[0.22, 2.0, 0.5]} c="#7D8796" r={0.4} m={0.7} />)}<Kotak p={[0, 2.06, -0.05]} s={[2.2, 0.22, 0.5]} c="#7D8796" r={0.4} m={0.7} />
      {[-1, 1].map((s) => <group key={s} position={[s * 0.87, 0.98, 0.05]} rotation={[0, s * 1.35 * b, 0]}><Kotak p={[-s * 0.435, 0, 0]} s={[0.86, 1.88, 0.1]} c="#4A5568" r={0.35} m={0.8} />{[-0.62, 0, 0.62].map((y) => <Kotak key={y} p={[-s * 0.435, y, 0.06]} s={[0.72, 0.44, 0.03]} c="#5D6B82" r={0.35} m={0.8} />)}<mesh position={[-s * 0.76, 0, 0.12]}><sphereGeometry args={[0.055, 18, 18]} /><Mat c="#F0C04A" r={0.2} m={1} e={0.2} /></mesh></group>)}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0.75]} scale={[1, 1, 1]}><planeGeometry args={[1.7 * b + 0.02, 1.9]} /><meshBasicMaterial color="#FFDFA0" transparent opacity={0.3 * b} depthWrite={false} /></mesh><pointLight position={[0, 1.1, 0.5]} intensity={6 * sinar * b} distance={4.5} color="#FFD98A" /></group>, label: L};
  }
  if (a.bentuk === 'truk' && a.arah !== 1) { // muatan berlebih: aspal retak beruntun lalu amblas di bawah roda belakang (waktu sama dengan bunyi domino)
    const q = t - tk; const x0 = interpolate(t, [0, 1.5], [-1.9, 0], {...J, easing: Easing.out(Easing.cubic)}); const am = prog(q, 0.95, 1.25, Easing.in(Easing.quad)); const gt = q > 1.2 && q < 1.7 ? 0.02 * Math.sin(q * 70) * (1 - (q - 1.2) / 0.5) : 0;
    const jt = Math.max(0, q - 1.25); const by = Math.max(0.21, 1.7 + 0.5 * jt - 4.2 * jt * jt); const T = 0.1;
    return {isi: <group position={[0, gt, 0]}>{Array.from({length: 11}, (_, i) => { const x = -2.5 + i * 0.5; const dekat = Math.max(0, 1 - Math.abs(x + 0.55) / 0.75); const m = am * dekat; return <group key={i} position={[x, T / 2 - 0.085 * m, 0]} rotation={[0, 0, m * (x < -0.55 ? -0.2 : 0.2)]}><Kotak p={[0, 0, 0.1]} s={[q > 0.3 ? 0.493 : 0.502, T, 1.5]} c="#4B5058" r={0.95} m={0} />{i % 2 === 0 && <Kotak p={[0, T / 2 + 0.003, 0.62]} s={[0.3, 0.006, 0.05]} c="#F4E9CF" r={0.8} m={0} bayang={false} />}</group>; })}
      {q > 0.2 && Array.from({length: 9}, (_, i) => { let x = -0.55, z = 0.3, s = (i / 9) * Math.PI * 2 + 0.4 * acak(i); return [0, 1, 2, 3].map((j) => { const p = prog(q, 0.25 + j * 0.24, 0.45 + j * 0.24); const w = 0.16 + 0.16 * acak(i * 3 + j); s += (acak(i * 5 + j) - 0.5) * 0.9; const xa = x, za = z; x += Math.cos(s) * w * 1.5; z += Math.sin(s) * w * 0.7; if (p <= 0 || z > 0.84 || z < -0.6) return null; const dx = (x - xa) * p, dz = (z - za) * p; return <mesh key={`${i}-${j}`} position={[xa + dx / 2, T + 0.008, za + dz / 2]} rotation={[0, Math.atan2(-dz, dx), 0]}><boxGeometry args={[Math.hypot(dx, dz) + 0.01, 0.01, 0.034 - j * 0.006]} /><meshBasicMaterial color="#0B0D10" /></mesh>; }); })}
      {q > 1.1 && Array.from({length: 16}, (_, i) => { const r = q - 1.1; const y = Math.max(T + 0.02, T + (1 + acak(i)) * r - 3 * r * r); const r2 = Math.min(r, 0.7); return <Kotak key={`b${i}`} p={[-0.55 + (acak(i + 7) - 0.5) * 2.6 * r2, y, 0.45 + r2 * 0.7 * acak(i + 2)]} s={[0.04 + 0.05 * acak(i), 0.04, 0.05]} rot={[r2 * 6, i, r2 * 4]} c="#5B616A" r={0.95} m={0} />; })}
      <group position={[x0, T - 0.05 * am, 0.12]} rotation={[0, 0, 0.085 * am]}><Truk baris={5} c="#E5372B" putar={x0 / 0.16} goyang={(1 - prog(t, 1.2, 2.4)) * Math.sin(t * 7) + 0.35 * Math.sin(t * 2.3) - 3.2 * am} tanpa={q > 1.25 ? 16 : undefined} /></group>
      {q > 1.25 && <Kotak p={[-0.95 - 0.75 * Math.min(jt, 0.62), by, 0.2 + 0.5 * Math.min(jt, 0.62)]} s={[0.335, 0.255, 0.5]} rot={[0, 0.3 * Math.min(jt, 0.62), by <= 0.22 ? 1.571 : 2.5 * jt]} c={PETI[0]} r={0.85} m={0} />}</group>, label: L};
  }
  if (a.bentuk === 'truk') { // muatan dipangkas: memutar dua kali, lalu tiap peti diberi label harga
    const q = t - tk; const e = Easing.inOut(Easing.sin)(Math.min(1, Math.max(0, t / Math.max(0.5, tk - 0.1)))); const f = Math.PI / 2 + Math.PI * 4 * (1 - e); const px = 0.95 * Math.cos(f), pz = 1.15 * Math.sin(f) - 0.75; const dx = 0.95 * Math.sin(f), dz = -1.15 * Math.cos(f);
    return {isi: <group><mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, -0.75]} scale={[0.95, 1.15, 1]} receiveShadow><ringGeometry args={[0.72, 1.28, 72]} /><meshStandardMaterial color="#4B5058" roughness={0.95} /></mesh><group position={[px, 0, pz]} rotation={[0, Math.atan2(-dz, dx), 0]} scale={0.86}><Truk baris={2} c="#12B76A" putar={-f * 7} goyang={0.3 * Math.sin(t * 6) * (1 - e)} harga={(i) => pantul(q, 0.28 + 0.12 * ((i % 4) + (i > 3 ? 0 : 4)))} /></group></group>, label: L};
  }
  if (a.bentuk === 'domino') { // sebab kecil menjatuhkan yang besar
    const N = 8; return {isi: <group>{Array.from({length: N}, (_, i) => { const h = 0.34 + i * 0.13, w = 0.09, x = -1.45 + i * 0.29 + i * i * 0.008; const m = prog(t, tk + i * 0.12, tk + i * 0.12 + 0.36, Easing.in(Easing.quad)); const s = (i === N - 1 ? 1.571 : 1.27) * m; const pp = pantul(t, 0.03 * i); return <group key={i} position={[x + w / 2, 0.01, 0]} rotation={[0, 0, -s]} scale={[1, pp, 1]}><Kotak p={[-w / 2, h / 2, 0]} s={[w, h, 0.3 + i * 0.05]} c={i === N - 1 ? cb : i ? '#E8EDF5' : '#F0A020'} r={0.25} m={0.2} e={i === N - 1 ? 0.35 : 0.05} /></group>; })}</group>, label: L};
  }
  if (a.bentuk === 'pusaran') { // uang yang tersedot turun atau terangkat naik
    const s = a.arah ?? -1; return {isi: <group>{Array.from({length: 44}, (_, i) => { const f = (((i / 44 + s * t * 0.11) % 1) + 1) % 1; const q = i * 2.4 + t * (1.5 + 0.9 * (1 - f)) * -s; const r = 0.16 + 0.95 * f; const o = interpolate(f, [0, 0.08, 0.9, 1], [0, 1, 1, 0], J); return <Kotak key={i} p={[r * Math.cos(q), 0.1 + 1.85 * f, r * Math.sin(q) * 0.8]} s={[0.34 * o, 0.028, 0.17 * o]} rot={[0.3 * Math.sin(i + t * 2), -q, 0.35 * Math.cos(i * 2 + t * 2)]} c={i % 4 ? wr('hijau') : '#F0C04A'} r={0.65} m={0} e={0.22} />; })}<mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}><ringGeometry args={[0.2, 0.3 + 0.05 * Math.sin(t * 5), 40]} /><meshBasicMaterial color={cb} transparent opacity={0.8} /></mesh><pointLight position={[0, 0.5, 0.6]} intensity={3} distance={3} color={cb} /></group>, label: L};
  }
  if (a.bentuk === 'pendulum') { // berayun di antara dua kemungkinan
    const q = 0.82 * Math.cos(t * 2.5); const px = 1.35 * Math.sin(q), py = 1.98 - 1.35 * Math.cos(q); return {isi: <group>{[-1, 1].map((s) => <group key={s}><Kotak p={[s * 1.32, 1.02, -0.35]} s={[0.08, 2.04, 0.08]} c="#C9D2E0" r={0.25} m={0.9} /><Kotak p={[s * 1.0, 0.05, 0]} s={[0.7, 0.1, 0.8]} c={s < 0 ? '#E5372B' : '#12B76A'} r={0.25} m={0.2} e={0.12 + 0.9 * Math.max(0, s * Math.sin(q) - 0.25)} /></group>)}<Kotak p={[0, 2.0, -0.35]} s={[2.72, 0.09, 0.09]} c="#C9D2E0" r={0.25} m={0.9} /><Kotak p={[0, 1.98, -0.15]} s={[0.1, 0.1, 0.45]} c="#E0B257" r={0.25} m={1} />
      <group position={[0, 1.98, 0]} rotation={[0, 0, q]}><mesh position={[0, -0.62, 0]}><cylinderGeometry args={[0.018, 0.018, 1.24, 10]} /><Mat c="#E5E9F0" r={0.25} m={1} /></mesh></group><mesh position={[px, py, 0]} castShadow><sphereGeometry args={[0.27, 36, 36]} /><Mat c="#E8B84A" r={0.18} m={1} e={0.08} /></mesh></group>, label: L};
  }
  if (a.bentuk === 'lensa') { // kaca pembesar menyisir deretan kubus lalu berhenti di satu yang berbeda
    const h = prog(t, tk - 0.9, tk, Easing.inOut(Easing.cubic)); const gx = 0.5, gy = 0.73; const lx = (1 - h) * 1.05 * Math.sin(t * 1.5 + 2.6) + h * gx, ly = (1 - h) * (1.05 + 0.55 * Math.sin(t * 2.3)) + h * gy;
    return {isi: <group>{Array.from({length: 30}, (_, i) => { const x = -1.25 + (i % 6) * 0.5 + 0, y = 0.23 + Math.floor(i / 6) * 0.42; const xx = x - 0, dekat = Math.max(0, 1 - Math.hypot(xx - lx, y - ly) / 0.5); const beda = i % 6 === 3 && Math.floor(i / 6) === 1; const s = 0.27 * (1 + 0.45 * dekat) * pantul(t, 0.012 * i); return <Kotak key={i} p={[xx + (beda ? 0.25 : 0) * 0, y, -0.1 + 0.14 * dekat]} s={[s, s, s]} rot={[0, 0.35 * dekat, 0]} c={beda ? (h > 0.6 ? cb : '#6C7D99') : '#6C7D99'} r={0.3} m={0.4} e={beda ? 0.7 * h : 0.05 + 0.25 * dekat} />; })}
      <group position={[lx - (h * 0.25), ly - h * 0.08, 0.62]}><mesh castShadow><torusGeometry args={[0.4, 0.045, 16, 48]} /><Mat c="#E0B257" r={0.2} m={1} /></mesh><mesh><circleGeometry args={[0.38, 40]} /><meshStandardMaterial color="#D8ECFF" transparent opacity={0.14} roughness={0.05} depthWrite={false} /></mesh><group rotation={[0, 0, -0.75]}><mesh position={[0, -0.72, 0]} castShadow><cylinderGeometry args={[0.05, 0.065, 0.6, 16]} /><Mat c="#5A3620" r={0.45} m={0.1} /></mesh></group></group></group>, label: L};
  }
  if (a.bentuk === 'gelembung') { // membesar, bergetar, lalu pecah tepat di kalimat kedua
    const q = t - tk; const k = prog(t, 0, tk, Easing.out(Easing.quad)); const r = 0.24 + 0.6 * k; const g = q < 0 ? 0.035 * prog(t, tk - 1.1, tk) * Math.sin(t * 42) : 0; const r2 = 0.3 * prog(q, 1.3, 3.2);
    const Bl: React.FC<{y: number; r: number; g: number}> = ({y, r: rr, g: gg}) => <group position={[0, y, 0]} scale={[rr * (1 + gg), rr * (1 - gg), rr]}><mesh><sphereGeometry args={[1, 48, 40]} /><meshStandardMaterial color="#8FC7FF" transparent opacity={0.34} roughness={0.04} metalness={0.25} emissive="#5B8FD6" emissiveIntensity={0.35} depthWrite={false} /></mesh><mesh position={[-0.38, 0.45, 0.72]} rotation={[0, 0, 0.7]} scale={[0.24, 0.1, 0.05]}><sphereGeometry args={[1, 16, 12]} /><meshBasicMaterial color="#FFFFFF" transparent opacity={0.85} /></mesh></group>;
    return {isi: <group>{q < 0 ? <Bl y={0.16 + r + 0.04 * Math.sin(t * 2)} r={r} g={g} /> : <group>{Array.from({length: 30}, (_, i) => { const u = acak(i) * Math.PI * 2, e = (acak(i + 4) - 0.35) * 1.6, v = 0.9 + 1.1 * acak(i + 8); const w = Math.min(q, 1.1); const y = Math.max(0.05, 1.0 + Math.sin(e) * 0.8 + e * 1.1 * q - 2.7 * q * q); return <mesh key={i} position={[Math.cos(u) * Math.cos(e) * (0.8 + v * w * 0.8), y, Math.sin(u) * Math.cos(e) * (0.7 + v * w * 0.4)]} scale={y <= 0.051 ? [1.5, 0.35, 1.5] : [1, 1, 1]} castShadow><sphereGeometry args={[0.035 + 0.05 * acak(i + 2), 14, 12]} /><Mat c={i % 3 ? '#8FC7FF' : cb} r={0.08} m={0.2} e={0.45} /></mesh>; })}{r2 > 0.02 && <Bl y={0.1 + r2} r={r2} g={0} />}</group>}
      <pointLight position={[0, 1.1, 1.1]} intensity={q > 0 ? 1.2 + 6 * Math.exp(-5 * q) : 1.2} distance={3.2} color="#CFE6FF" /></group>, label: L};
  }
  // ---------------------------------------------------------------- bentuk data tambahan
  if (a.bentuk === 'rebah' && n) { // batang rebah berlomba ke kanan
    const st = Math.min(0.62, 1.95 / n); return {isi: <group>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const y = 0.14 + (n - 1 - i) * st; const w = Math.max(0.06, (2.75 * Math.abs(r.nilai)) / max) * prog(t, ta, ta + 0.85, Easing.out(Easing.cubic)); const c = wr(r.warna); L.push({p: [-1.38 + 0.62, y + 0.12, 0.2], teks: r.teks, sub: r.label, c, o: prog(t, ta + 0.1, ta + 0.4), lebar: 400});
      return <group key={i}><Kotak p={[0, y - 0.1, -0.05]} s={[2.85, 0.03, 0.5]} c="#39445A" r={0.5} m={0.5} /><Kotak p={[-1.38 + w / 2, y, 0]} s={[w, 0.17, 0.4]} c={c} r={0.24} m={0.25} e={0.1 + (r.sorot ? 0.2 : 0)} /><Kotak p={[-1.38 + w, y, 0]} s={[0.035, 0.19, 0.42]} c="#FFFFFF" r={0.3} m={0} e={0.7} bayang={false} /></group>; })}</group>, label: L};
  }
  if (a.bentuk === 'tabung' && n) { // tabung ukur terisi cairan setinggi nilainya
    const K = kolom(n); const rr = Math.min(0.36, K.cw * 0.36), H0 = 1.62; return {isi: <group>{R.map((r, i) => { const ta = revealAt(caps, i, n); const h = Math.max(0.05, ((H0 - 0.08) * Math.abs(r.nilai)) / max) * prog(t, ta, ta + 1.0, Easing.out(Easing.cubic)); const c = wr(r.warna); const om = 0.03 * Math.sin(t * 6 + i) * Math.exp(-1.6 * Math.max(0, t - ta - 0.9)); if (t > ta) L.push({p: [K.x(i), H0 + 0.16, 0], teks: r.teks, sub: r.label, c, o: prog(t, ta + 0.15, ta + 0.45), lebar: VW / n - 6});
      return <group key={i} position={[K.x(i), 0, 0]}><mesh position={[0, 0.04, 0]} castShadow receiveShadow><cylinderGeometry args={[rr * 1.2, rr * 1.28, 0.08, 36]} /><Mat c="#8C97A8" r={0.3} m={0.9} /></mesh>{t > ta && <group><mesh position={[0, 0.08 + h / 2, 0]} castShadow><cylinderGeometry args={[rr * 0.9, rr * 0.9, h, 36]} /><Mat c={c} r={0.15} m={0.1} e={0.3} /></mesh><mesh position={[0, 0.085 + h, 0]} rotation={[om * 4, 0, om * 5]}><cylinderGeometry args={[rr * 0.9, rr * 0.9, 0.015, 36]} /><meshBasicMaterial color={new THREE.Color(c).lerp(new THREE.Color('#FFFFFF'), 0.5)} /></mesh></group>}
        <mesh position={[0, 0.08 + H0 / 2, 0]}><cylinderGeometry args={[rr, rr, H0, 36, 1, true]} /><meshStandardMaterial color="#DCEBFF" transparent opacity={0.17} roughness={0.04} metalness={0.2} side={THREE.DoubleSide} depthWrite={false} /></mesh><mesh position={[0, 0.08 + H0, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[rr, 0.014, 8, 36]} /><meshBasicMaterial color="#E9F3FF" /></mesh>{[0.25, 0.5, 0.75].map((q) => <Kotak key={q} p={[-rr * 0.55, 0.08 + H0 * q, rr * 0.85]} s={[rr * 0.5, 0.012, 0.01]} c="#FFFFFF" r={0.4} m={0} e={0.6} bayang={false} />)}</group>; })}</group>, label: L};
  }
  if (a.bentuk === 'seratus' && n) { // 10 x 10 orang per kelompok; yang terhitung berubah warna dan maju
    const K = kolom(n); const sx = Math.min(0.15, (K.cw * 0.92) / 10), sy = 0.176; return {isi: <group>{R.map((r, i) => { const ta = revealAt(caps, i, n); const m = Math.round(Math.abs(r.nilai)); const c = wr(r.warna); if (t > ta) L.push({p: [K.x(i), 1.92, 0], teks: r.teks, sub: r.label, c, o: prog(t, ta + 0.2, ta + 0.5), lebar: VW / n - 6});
      return <group key={i} position={[K.x(i), 0.06, 0]}>{Array.from({length: 100}, (_, j) => { const kx = j % 10, ky = Math.floor(j / 10); const ur = 9 - ky; const nyala = ky === 0 && kx < m; const k = nyala ? prog(t, ta + 0.35 + kx * 0.13, ta + 0.65 + kx * 0.13, Easing.out(Easing.back(2))) : 0; const p = prog(t, i * 0.12 + ur * 0.02 + kx * 0.012, i * 0.12 + ur * 0.02 + kx * 0.012 + 0.3); if (p <= 0) return null; const s = p * (1 + 0.42 * k);
        return <mesh key={j} geometry={orang()} position={[(kx - 4.5) * sx, ky * sy, 0.34 * k]} scale={[s, s, s]} castShadow={nyala}><Mat c={k > 0.05 ? c : '#8291AB'} r={0.45} m={0.1} e={k > 0.05 ? 0.55 * k : 0.06} /></mesh>; })}</group>; })}</group>, label: L};
  }
  if (a.bentuk === 'lingkaran') { // tanpa arah: satu orang berubah merah di kalimat kedua; arah 1: semua uang ke yang pertama; arah -1: yang terakhir setor tiap bulan
    const N = 12, rx = 1.22, rz = 1.0, dp = a.arah ?? 0; const ang = (j: number) => -Math.PI / 2 - (j / N) * Math.PI * 2; const P = (j: number): V3 => [rx * Math.cos(ang(j)), 0.1, -rz * Math.sin(ang(j))];
    const bulan = Math.max(0.42, (dur - 1.1) / 11); const giliran = dp < 0 ? Math.floor((t - 0.5) / bulan) : -1; const c0 = dp > 0 ? '#12B76A' : '#E5372B'; const kena = dp === 0 ? prog(t, tk, tk + 0.6) : prog(t, 0.1, 0.5);
    const F = P(0); const uang: React.ReactNode[] = []; const lembar = (k: string, p: V3, s = 1) => <Kotak key={k} p={p} s={[0.26 * s, 0.035, 0.14 * s]} rot={[0, 0.5 * acak(k.length + p[0]), 0]} c="#E0483E" r={0.5} m={0} e={0.35} />;
    const terbang = (dari: V3, ke: V3, k: number): V3 => [dari[0] + (ke[0] - dari[0]) * k, dari[1] + 0.3 + (ke[1] - dari[1]) * k + 0.75 * Math.sin(Math.PI * k), dari[2] + (ke[2] - dari[2]) * k];
    if (dp > 0) for (let j = 1; j < N; j++) { const k = prog(t, 0.5 + j * 0.2, 1.25 + j * 0.2, Easing.inOut(Easing.quad)); if (k <= 0) continue; uang.push(k < 1 ? lembar(`u${j}`, terbang(P(j), F, k)) : lembar(`u${j}`, [F[0] + 0.42, 0.06 + j * 0.05, F[2] + 0.1], 1.25)); }
    if (dp < 0) for (let j = 1; j < N; j++) { const k = prog(t, 0.5 + (j - 1) * bulan, 0.5 + (j - 1) * bulan + bulan * 0.9, Easing.inOut(Easing.quad)); if (k > 0) uang.push(k < 1 ? lembar(`u${j}`, terbang(F, P(j), k), 1.2) : lembar(`u${j}`, [P(j)[0] + 0.2, 0.16, P(j)[2] + 0.12])); }
    if (dp < 0) L.push({p: [0, 0.78, 0], teks: `bulan ${Math.max(1, Math.min(11, giliran + 1))}`, sub: 'setor lagi', c: c0, o: prog(t, 0.3, 0.6), lebar: 300});
    return {isi: <group position={[0, 0.55, 0]} rotation={[0.5, 0.05 * Math.sin(t * 0.5), 0]}><mesh position={[0, 0.02, 0]} scale={[1, 1, rz / rx]} castShadow receiveShadow><cylinderGeometry args={[1.62, 1.68, 0.1, 64]} /><Mat c="#4A3322" r={0.45} m={0.1} /></mesh><mesh position={[0, 0.075, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1, rz / rx, 1]}><torusGeometry args={[0.78, 0.012, 8, 64]} /><meshBasicMaterial color="#FFCF87" transparent opacity={0.5} /></mesh>
      {Array.from({length: N}, (_, j) => { const p = pantul(t, j * 0.04); const f = j === 0 ? kena : dp < 0 ? prog(t, 0.5 + (j - 1) * bulan + bulan * 0.8, 0.5 + j * bulan) : 0; const c = j === 0 ? (f > 0.4 ? c0 : '#9FB0CC') : f > 0.5 ? '#12B76A' : '#9FB0CC'; const s = 3.3 * p * (1 + (j === 0 ? 0.32 : 0.06) * f); return <mesh key={j} geometry={orang()} position={[P(j)[0], 0.07 + (j === 0 ? 0.03 * f * Math.abs(Math.sin(t * 3)) : 0), P(j)[2]]} scale={[s, s, s]} castShadow><Mat c={c} r={0.45} m={0.1} e={j === 0 ? 0.12 + 0.55 * f : 0.08 + 0.3 * f} /></mesh>; })}
      {uang}<pointLight position={[F[0], 0.9, F[2] + 0.5]} intensity={2.6 * kena} distance={2.2} color={c0} /></group>, label: L};
  }
  if (a.bentuk === 'gunung' && n) { // puncak gunung setinggi nilainya, puncak tertinggi bersalju
    const K = kolom(n); return {isi: <group>{R.map((r, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = prog(t, ta, ta + 0.9, Easing.out(Easing.back(1.1))); const h = Math.max(0.1, (HMAX * Math.abs(r.nilai)) / max) * k; const c = wr(r.warna); const b = K.cw * 0.62; L.push({p: [K.x(i), h + 0.12, 0], teks: r.teks, sub: r.label, c, o: prog(t, ta + 0.3, ta + 0.6), lebar: VW / n - 6});
      return <group key={i} position={[K.x(i), 0, 0]} rotation={[0, 0.5 + i, 0]}><mesh position={[0, h / 2, 0]} castShadow receiveShadow><coneGeometry args={[b, h, 7]} /><meshStandardMaterial color={c} roughness={0.75} metalness={0.05} flatShading emissive={c} emissiveIntensity={0.1} /></mesh><mesh position={[0, h * 0.86 + 0.004, 0]}><coneGeometry args={[b * 0.29, h * 0.285, 7]} /><meshStandardMaterial color="#F6F8FC" roughness={0.6} flatShading emissive="#FFFFFF" emissiveIntensity={0.15} /></mesh></group>; })}</group>, label: L};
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
export const DATA3D_PENUH = new Set<DBentuk>(['menara', 'iris', 'bagi', 'pasir', 'potong', 'garis', 'timbangan', 'kereta', 'undakan', 'rebah', 'tabung', 'gunung', 'seratus']);

/** Poin daftar sebagai lempeng kaca yang berdiri di ruang, bukan daftar centang. */
export const Lempeng: React.FC<{d: any; caps: Cap[]; t: number; accent: string}> = ({d, caps, t, accent}) => { const I = (d.items ?? []) as any[]; const n = I.length; const rh = Math.min(200, 640 / Math.max(1, n)); return <AbsoluteFill style={{perspective: 1500}}>
  <div style={{position: 'absolute', left: Z.x0, width: VW, top: 236, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: fit(d.judul ?? '', VW, 54, 34, 0.58), color: '#FFF'}}><span style={{background: 'rgba(8,13,26,0.74)', borderRadius: 14, padding: '10px 26px'}}>{d.judul}</span></div>
  {I.map((it, i) => { const ta = revealAt(caps, i, n); if (t < ta) return null; const k = pantul(t, ta); const aktif = i === n - 1 || t < revealAt(caps, i + 1, n); return <div key={i} style={{position: 'absolute', left: Z.x0, width: VW, top: 350 + i * (rh + 14), height: rh, borderRadius: 18, boxSizing: 'border-box', background: aktif ? 'rgba(12,19,38,0.86)' : 'rgba(12,19,38,0.80)', border: `2px solid ${aktif ? accent : 'rgba(255,255,255,0.18)'}`, boxShadow: aktif ? `0 24px 60px rgba(0,0,0,0.55), 0 0 40px ${accent}33` : '0 14px 34px rgba(0,0,0,0.4)', transform: `translateZ(${aktif ? 30 : -40}px) rotateY(${(i % 2 ? -1 : 1) * (26 * (1 - k) + (aktif ? 5 : 2))}deg) translateX(${(i % 2 ? 1 : -1) * 260 * (1 - k)}px)`, opacity: Math.min(1, k * 1.6), display: 'flex', alignItems: 'center', gap: 26, padding: '0 34px', fontFamily: FONT, color: '#FFF'}}>
    <div style={{fontSize: 84, fontWeight: 900, color: accent, lineHeight: 1, opacity: aktif ? 1 : 0.6}}>{i + 1}</div><div style={{minWidth: 0}}><div style={{fontSize: fit(it.t, (VW - 190) * 1.75, 46, 30, 0.58), fontWeight: 900, lineHeight: 1.12}}>{it.t}</div>{it.s && <div style={{fontSize: fit(it.s, (VW - 190) * 1.9, 36, 30, 0.55), fontWeight: 700, color: '#DCE3EE', marginTop: 4}}>{it.s}</div>}</div></div>; })}</AbsoluteFill>; };
