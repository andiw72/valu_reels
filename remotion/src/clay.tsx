// Dunia 3D clay dari kode (pemilik 16 Des 2026 22:33: pilih "dunia 3D clay dari kode"; referensi prinsip: diorama clay yang dibangun
// lapis demi lapis: bentuk, clay, matahari, warna, orang, udara, kamera). Semua benda dibuat dari primitif three.js dengan bahan
// clay (matte, sedikit bergelombang, bekas jari halus), cahaya matahari hangat + bayangan lembut, kabut tipis, kamera bergerak pelan.
// Tanpa aset unduhan, tanpa tokoh nyata. Satu "set" per adegan, dipilih pipeline (pipeline/sinema.py, `set3d`).
import React, {useMemo} from 'react';
import {AbsoluteFill, Img, staticFile, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';  // useFrame dilarang di Remotion (animasi wajib dari useCurrentFrame)
import * as THREE from 'three';
import {XFADE} from './kit';

export type CSet = 'meja' | 'celengan' | 'kota' | 'pasar' | 'grafik' | 'rumah';
export type CTokoh = {aksi?: 'diam' | 'lambai' | 'tunjuk' | 'senang' | 'sedih' | 'pikir'; baju?: string; kulit?: string; rambut?: string; jilbab?: boolean};
export type CAdegan = {set: CSet; luar?: boolean; tokoh?: CTokoh[]; gerak?: 'masuk' | 'keluar' | 'kiri' | 'kanan'; waktu?: 'pagi' | 'sore' | 'malam'; seed?: number};
// gaya 3D (pemilik 20 Des 2026: tidak semua animasi harus clay; referensi "10 gaya animasi Claude"): clay, kertas (potongan kertas/toon),
// blueprint (garis biru teknis), lowpoly (bidang bersudut), neon (gelap bercahaya). Dunia, tokoh, dan kamera sama; bahan dan cahaya beda.
export type CGaya = 'clay' | 'kertas' | 'blueprint' | 'lowpoly' | 'neon' | 'nyata';  // neon diuji 20 Des 2026: dinding ikut menyala, tidak dipakai
// ragam per reel (variasi.py, 20 Des 2026): fov dan tinggi kamera digeser; potong=1: ganti sudut kamera di tengah adegan
// (sering ganti sudut 5,81x vs sudut tetap 1,46x views, Blossom Nov 2026).
export type CRagam = {fov?: number | null; tinggi?: number | null; potong?: number | null};
export type CSpec = {adegan: CAdegan[]; ticker?: {label: string; nilai: string; sub?: string}; gaya?: CGaya; ragam?: CRagam};
let GAYA: CGaya = 'clay';
let RAGAM: CRagam = {};

// palet clay hangat (bukan warna merek orang lain)
const P = {krem: '#F1E3C8', pasir: '#E2C79A', tanah: '#C98B5A', bata: '#B9573E', hijau: '#7BA05B', hijauTua: '#4E7A45', biru: '#5C8FB8',
  langit: '#F7C98B', kuning: '#F2B544', emas: '#E8A93A', merah: '#D9553F', pink: '#EFA2A0', abu: '#8E8A84', kayu: '#A86E43', putih: '#FAF3E6', gelap: '#3B3633'};

// tekstur benjolan clay: noise halus + goresan jari, dibuat sekali per warna (canvas, tanpa file)
const bump = (() => {
  let tex: THREE.CanvasTexture | null = null;
  return () => {
    if (tex) return tex;
    const n = 256; const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d')!;
    const img = g.createImageData(n, n); let s = 7;
    const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    for (let i = 0; i < n * n; i++) { const v = 118 + rnd() * 20; img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v; img.data[i * 4 + 3] = 255; }
    g.putImageData(img, 0, 0);
    g.globalAlpha = 0.18; g.strokeStyle = '#fff'; g.lineWidth = 3;
    for (let k = 0; k < 40; k++) { g.beginPath(); const x = rnd() * n, y = rnd() * n; g.arc(x, y, 6 + rnd() * 18, rnd() * 6, rnd() * 6 + 2); g.stroke(); }
    g.filter = 'blur(1.2px)'; g.drawImage(c, 0, 0);
    tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(2, 2);
    return tex;
  };
})();

const mats = new Map<string, THREE.Material>();
const toonGrad = (() => { let g: THREE.DataTexture | null = null; return () => {
  if (g) return g; const d = new Uint8Array([90, 90, 90, 255, 170, 170, 170, 255, 255, 255, 255, 255]);
  g = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; }; })();
const clay = (warna: string) => {
  const key = GAYA + warna; let m = mats.get(key);
  if (!m) {
    if (GAYA === 'kertas') m = new THREE.MeshToonMaterial({color: new THREE.Color(warna).lerp(new THREE.Color('#FFFFFF'), 0.22), gradientMap: toonGrad()});
    else if (GAYA === 'blueprint') m = new THREE.MeshBasicMaterial({color: '#2F74C4', transparent: true, opacity: 0.5});
    else if (GAYA === 'lowpoly') m = new THREE.MeshStandardMaterial({color: new THREE.Color(warna).offsetHSL(0, 0.08, 0.04), roughness: 0.7, metalness: 0, flatShading: true});
    else if (GAYA === 'neon') m = new THREE.MeshStandardMaterial({color: '#07081A', emissive: warna, emissiveIntensity: 0.3, roughness: 0.35, metalness: 0.3});
    // nyata (referensi Blender 20 Des 2026: bahan tidak polos, variasi kasar/kotor): roughnessMap + bump lebih kuat, warna sedikit redup
    else if (GAYA === 'nyata') m = new THREE.MeshStandardMaterial({color: new THREE.Color(warna).multiplyScalar(0.9), roughness: 0.8, roughnessMap: bump(),
      metalness: 0.02, bumpMap: bump(), bumpScale: 0.04});
    else m = new THREE.MeshStandardMaterial({color: warna, roughness: 0.92, metalness: 0, bumpMap: bump(), bumpScale: 0.018});
    mats.set(key, m);
  }
  return m;
};
// tepi garis langsung di bentuk dasar (useFrame tidak dipanggil saat render still Remotion)
const TEPI: Record<string, THREE.LineBasicMaterial | undefined> = {
  kertas: new THREE.LineBasicMaterial({color: '#3B2A1E'}),
  blueprint: new THREE.LineBasicMaterial({color: '#E3F0FF', transparent: true, opacity: 0.9}),
};
const tepiCache = new Map<string, THREE.EdgesGeometry>();
const tepi = (g: THREE.BufferGeometry) => { let e = tepiCache.get(g.uuid); if (!e) { e = new THREE.EdgesGeometry(g, 14); tepiCache.set(g.uuid, e); } return e; };
// langit per gaya (menimpa LANGIT waktu untuk gaya non-clay)
const LANGIT_GAYA: Record<string, [string, string]> = {kertas: ['#F4E9D8', '#E9D6BA'], blueprint: ['#123E78', '#0C2C58'], neon: ['#0A0A1C', '#1A1035']};

type V3 = [number, number, number];
// bentuk dasar: kotak membulat (khas clay), silinder, bola
const RBox: React.FC<{p?: V3; s: V3; c: string; r?: number; rot?: V3}> = ({p = [0, 0, 0], s, c, r = 0.08, rot}) => {
  const geo = useMemo(() => {
    const [w, h, d] = s; const rr = Math.min(r, w / 2, h / 2, d / 2);
    const shape = new THREE.Shape(); const x = -w / 2 + rr, y = -h / 2 + rr, ww = w - 2 * rr, hh = h - 2 * rr;
    shape.moveTo(x, y - rr); shape.lineTo(x + ww, y - rr); shape.quadraticCurveTo(x + ww + rr, y - rr, x + ww + rr, y);
    shape.lineTo(x + ww + rr, y + hh); shape.quadraticCurveTo(x + ww + rr, y + hh + rr, x + ww, y + hh + rr);
    shape.lineTo(x, y + hh + rr); shape.quadraticCurveTo(x - rr, y + hh + rr, x - rr, y + hh); shape.lineTo(x - rr, y);
    shape.quadraticCurveTo(x - rr, y - rr, x, y - rr);
    const g = new THREE.ExtrudeGeometry(shape, {depth: d - 2 * rr, bevelEnabled: true, bevelThickness: rr, bevelSize: rr * 0.98, bevelSegments: GAYA === 'lowpoly' ? 1 : 4, curveSegments: GAYA === 'lowpoly' ? 1 : 6});
    g.translate(0, 0, -(d - 2 * rr) / 2); g.computeVertexNormals(); return g;
  }, [s[0], s[1], s[2], r, GAYA]);
  return (
    <mesh geometry={geo} material={clay(c)} position={p} rotation={rot} castShadow receiveShadow>
      {TEPI[GAYA] && <lineSegments geometry={tepi(geo)} material={TEPI[GAYA]!} />}
    </mesh>
  );
};
const Cyl: React.FC<{p?: V3; r: number; h: number; c: string; rot?: V3; seg?: number; rt?: number}> = ({p = [0, 0, 0], r, h, c, rot, seg = 28, rt}) => {
  const geo = useMemo(() => new THREE.CylinderGeometry(rt ?? r, r, h, GAYA === 'lowpoly' ? Math.min(seg, 7) : seg), [r, h, seg, rt, GAYA]);
  return (
    <mesh position={p} rotation={rot} geometry={geo} material={clay(c)} castShadow receiveShadow>
      {TEPI[GAYA] && <lineSegments geometry={tepi(geo)} material={TEPI[GAYA]!} />}
    </mesh>
  );
};
const Ball: React.FC<{p?: V3; r: number; c: string; s?: V3}> = ({p = [0, 0, 0], r, c, s}) => {
  const geo = useMemo(() => GAYA === 'lowpoly' ? new THREE.SphereGeometry(r, 7, 5) : GAYA === 'blueprint' ? new THREE.SphereGeometry(r, 10, 6) : new THREE.SphereGeometry(r, 28, 20), [r, GAYA]);
  return (
    <mesh position={p} scale={s} geometry={geo} material={clay(c)} castShadow receiveShadow>
      {GAYA === 'blueprint' && <lineSegments geometry={tepi(geo)} material={TEPI.blueprint!} />}
    </mesh>
  );
};

// ===== benda =====
const Koin: React.FC<{p: V3; n: number; t: number; mulai?: number}> = ({p, n, t, mulai = 0}) => (
  <group position={p}>
    {Array.from({length: n}).map((_, i) => {
      const at = mulai + i * 0.09; const k = Math.min(1, Math.max(0, (t - at) / 0.35));
      const y = 0.06 + i * 0.075 + (1 - k) * 1.2 - Math.sin(k * Math.PI) * 0.0; // jatuh lalu menumpuk
      return k <= 0 ? null : <Cyl key={i} p={[Math.sin(i * 2.1) * 0.012, y, Math.cos(i * 1.7) * 0.012]} r={0.21} h={0.065} c={i % 2 ? P.emas : P.kuning} seg={32} />;
    })}
  </group>
);
const Uang: React.FC<{p: V3; rot?: number; c?: string}> = ({p, rot = 0, c = P.pink}) => (
  <group position={p} rotation={[0, rot, 0]}>
    <RBox s={[0.95, 0.03, 0.46]} c={c} r={0.012} />
    <RBox p={[0, 0.02, 0]} s={[0.3, 0.012, 0.3]} c={P.putih} r={0.01} />
  </group>
);
const Pohon: React.FC<{p: V3; s?: number}> = ({p, s = 1}) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 0.3, 0]} r={0.07} h={0.6} c={P.kayu} />
    <Ball p={[0, 0.78, 0]} r={0.34} c={P.hijau} />
    <Ball p={[0.18, 0.62, 0.05]} r={0.22} c={P.hijauTua} />
  </group>
);
const Rumah: React.FC<{p: V3; c?: string; atap?: string; s?: number; rot?: number}> = ({p, c = P.krem, atap = P.bata, s = 1, rot = 0}) => (
  <group position={p} scale={s} rotation={[0, rot, 0]}>
    <RBox p={[0, 0.42, 0]} s={[1, 0.84, 0.9]} c={c} r={0.06} />
    <mesh position={[0, 1.02, 0]} rotation={[0, Math.PI / 4, 0]} material={clay(atap)} castShadow><coneGeometry args={[0.86, 0.5, 4]} /></mesh>
    <RBox p={[0, 0.25, 0.46]} s={[0.24, 0.42, 0.05]} c={P.kayu} r={0.03} />
    <RBox p={[0.3, 0.52, 0.46]} s={[0.2, 0.2, 0.04]} c={P.biru} r={0.03} />
    <RBox p={[-0.3, 0.52, 0.46]} s={[0.2, 0.2, 0.04]} c={P.biru} r={0.03} />
  </group>
);
const Celengan: React.FC<{p: V3; s?: number}> = ({p, s = 1}) => (
  <group position={p} scale={s}>
    <Ball p={[0, 0.62, 0]} r={0.6} c={P.pink} s={[1.15, 0.95, 0.95]} />
    <Cyl p={[0.68, 0.62, 0]} r={0.17} h={0.16} c={P.pink} rot={[0, 0, Math.PI / 2]} />
    <Ball p={[0.77, 0.66, 0.06]} r={0.03} c={P.gelap} /><Ball p={[0.77, 0.66, -0.06]} r={0.03} c={P.gelap} />
    <Ball p={[0.42, 0.95, 0.3]} r={0.05} c={P.gelap} /><Ball p={[0.42, 0.95, -0.3]} r={0.05} c={P.gelap} />
    <mesh position={[0.25, 1.14, 0.32]} rotation={[0.3, 0, -0.4]} material={clay(P.pink)} castShadow><coneGeometry args={[0.14, 0.24, 16]} /></mesh>
    <mesh position={[0.25, 1.14, -0.32]} rotation={[-0.3, 0, -0.4]} material={clay(P.pink)} castShadow><coneGeometry args={[0.14, 0.24, 16]} /></mesh>
    {[[-0.4, 0.3], [0.4, 0.3], [-0.4, -0.3], [0.4, -0.3]].map(([x, z], i) => <Cyl key={i} p={[x, 0.12, z]} r={0.11} h={0.24} c={P.pink} />)}
    <RBox p={[-0.05, 1.18, 0]} s={[0.36, 0.03, 0.06]} c={P.gelap} r={0.012} />
  </group>
);
const Lapak: React.FC<{p: V3; atap: string; isi: string[]; rot?: number}> = ({p, atap, isi, rot = 0}) => (
  <group position={p} rotation={[0, rot, 0]}>
    <RBox p={[0, 0.4, 0]} s={[1.4, 0.8, 0.8]} c={P.kayu} r={0.05} />
    {[-0.62, 0.62].map((x) => <Cyl key={x} p={[x, 1.1, 0.35]} r={0.04} h={1.4} c={P.kayu} />)}
    <RBox p={[0, 1.78, 0.15]} s={[1.6, 0.08, 1.1]} c={atap} r={0.04} rot={[0.18, 0, 0]} />
    {isi.map((c, i) => <Ball key={i} p={[-0.45 + (i % 4) * 0.3, 0.92, -0.15 + Math.floor(i / 4) * 0.28]} r={0.13} c={c} />)}
  </group>
);
const Mobil: React.FC<{p: V3; c: string; rot?: number}> = ({p, c, rot = 0}) => (
  <group position={p} rotation={[0, rot, 0]}>
    <RBox p={[0, 0.22, 0]} s={[0.9, 0.26, 0.48]} c={c} r={0.1} />
    <RBox p={[-0.05, 0.42, 0]} s={[0.5, 0.2, 0.42]} c={c} r={0.08} />
    <RBox p={[-0.05, 0.43, 0]} s={[0.46, 0.14, 0.44]} c={P.biru} r={0.05} />
    {[[-0.28, 0.24], [0.28, 0.24], [-0.28, -0.24], [0.28, -0.24]].map(([x, z], i) => <Cyl key={i} p={[x, 0.1, z]} r={0.1} h={0.08} c={P.gelap} rot={[Math.PI / 2, 0, 0]} />)}
  </group>
);


// ===== lingkungan: dunia mengisi frame sampai tepi (bukan diorama mengambang) =====
const acak = (seed: number) => { let x = seed * 9301 + 49297; return () => { x = (x * 9301 + 49297) % 233280; return x / 233280; }; };
const Luar: React.FC<{seed: number; malam: boolean}> = ({seed, malam}) => {
  const r = acak(seed); const benda: React.ReactNode[] = [];
  for (let i = 0; i < 46; i++) {
    const sudut = r() * Math.PI * 2, jari = 5.5 + r() * 11; const x = Math.cos(sudut) * jari, z = Math.sin(sudut) * jari - 3;
    if (z > 3.5) continue; // jangan menutup kamera
    benda.push(r() < 0.72 ? <Pohon key={i} p={[x, 0, z]} s={0.8 + r() * 0.9} /> :
      <Rumah key={i} p={[x, 0, z]} s={0.7 + r() * 0.5} rot={r() * 6} c={[P.krem, P.putih, P.pasir][i % 3]} atap={[P.bata, P.biru, P.merah, P.tanah][i % 4]} />);
  }
  return (<group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]} receiveShadow material={clay(malam ? '#33463A' : P.hijau)}><circleGeometry args={[60, 64]} /></mesh>
    {[[-14, -22, 9], [6, -26, 12], [22, -18, 8], [-26, -12, 7]].map(([x, z, rr], i) => (
      <Ball key={i} p={[x, -rr * 0.55, z]} r={rr} c={i % 2 ? P.hijauTua : '#6F9550'} s={[1.6, 1, 1]} />))}
    {!malam && [[-4, 7.5, -12], [5, 8.5, -14], [0.5, 9.5, -18]].map(([x, y, z], i) => (
      <group key={i} position={[x, y, z]}><Ball r={0.9} c={P.putih} s={[1.6, 0.8, 1]} /><Ball p={[0.9, -0.1, 0]} r={0.65} c={P.putih} /><Ball p={[-0.9, -0.15, 0]} r={0.55} c={P.putih} /></group>))}
    {benda}
  </group>);
};
const Dalam: React.FC<{malam: boolean}> = ({malam}) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.26, 0]} receiveShadow material={clay('#B98C62')}><planeGeometry args={[30, 30]} /></mesh>
    <RBox p={[0, 3.2, -4.2]} s={[18, 7, 0.3]} c={malam ? '#6C6A8A' : '#EBD2B0'} r={0.05} />
    <group position={[2.6, 3.0, -4.0]}>
      <RBox s={[2.4, 2.2, 0.12]} c={P.putih} r={0.06} />
      <RBox p={[0, 0, 0.05]} s={[2.1, 1.9, 0.06]} c={malam ? '#24345A' : '#BFE3F2'} r={0.04} />
      <RBox p={[0, 0, 0.1]} s={[0.08, 1.9, 0.06]} c={P.putih} r={0.02} /><RBox p={[0, 0, 0.1]} s={[2.1, 0.08, 0.06]} c={P.putih} r={0.02} />
    </group>
    <group position={[-3.2, 0, -3.4]}>
      <RBox p={[0, 1.2, 0]} s={[2.2, 2.4, 0.9]} c={P.kayu} r={0.06} />
      {[0, 1, 2, 3, 4].map((i) => <RBox key={i} p={[-0.8 + i * 0.4, 2.62, 0]} s={[0.26, 0.5, 0.6]} c={[P.merah, P.biru, P.kuning, P.hijau, P.pink][i]} r={0.04} />)}
    </group>
    <Pohon p={[5.2, -0.25, -2.8]} s={1.1} />
  </group>
);


// ===== tokoh clay (pemilik 16 Des 2026 23:13: karakter 3D yang berperan sesuai cerita) =====
const BAJU: Record<string, string> = {biru: '#4F7FB0', merah: '#C9503C', hijau: '#5E8F4E', kuning: '#E2A93B', ungu: '#8A6BB0', oranye: '#DE7F3E', abu: '#7C7F86'};
const Orang: React.FC<{p: V3; tk: CTokoh; t: number; rot?: number; s?: number; i: number}> = ({p, tk, t, rot = 0, s = 1, i}) => {
  const aksi = tk.aksi ?? 'diam'; const baju = BAJU[tk.baju ?? ''] ?? [BAJU.biru, BAJU.oranye, BAJU.hijau][i % 3];
  const kulit = tk.kulit ?? ['#E0A97E', '#C98C62', '#B47A52'][i % 3]; const rambut = tk.rambut ?? '#2E2420';
  const napas = Math.sin(t * 2.4 + i) * 0.015;
  const lompat = aksi === 'senang' ? Math.max(0, Math.sin(t * 6 + i)) * 0.12 : 0;
  const tunduk = aksi === 'sedih' ? 0.35 : aksi === 'pikir' ? -0.12 : 0;
  // lengan kanan: lambai/tunjuk/pikir; kiri: diam (senang: dua tangan naik)
  const kanan = aksi === 'lambai' ? -2.5 + Math.sin(t * 7) * 0.35 : aksi === 'tunjuk' ? -1.45 : aksi === 'senang' ? -2.6 : aksi === 'pikir' ? -2.2 : 0.15;
  const kiri = aksi === 'senang' ? 2.6 : aksi === 'sedih' ? -0.05 : -0.15;
  const kedip = (t + i * 1.3) % 3.2 < 0.12 ? 0.15 : 1;
  return (
    <group position={[p[0], p[1] + lompat, p[2]]} rotation={[0, rot, 0]} scale={s}>
      <Cyl p={[-0.1, 0.22, 0]} r={0.075} h={0.44} c={P.gelap} /><Cyl p={[0.1, 0.22, 0]} r={0.075} h={0.44} c={P.gelap} />
      <Ball p={[-0.1, 0.03, 0.05]} r={0.09} c={P.gelap} s={[1, 0.6, 1.4]} /><Ball p={[0.1, 0.03, 0.05]} r={0.09} c={P.gelap} s={[1, 0.6, 1.4]} />
      <group position={[0, 0.72 + napas, 0]}>
        <Ball r={0.27} c={baju} s={[1, 1.25, 0.85]} />
        <group position={[0.27, 0.18, 0]} rotation={[0, 0, kanan]}><Cyl p={[0, -0.18, 0]} r={0.065} h={0.36} c={baju} /><Ball p={[0, -0.38, 0]} r={0.075} c={kulit} /></group>
        <group position={[-0.27, 0.18, 0]} rotation={[0, 0, kiri]}><Cyl p={[0, -0.18, 0]} r={0.065} h={0.36} c={baju} /><Ball p={[0, -0.38, 0]} r={0.075} c={kulit} /></group>
        <group position={[0, 0.52, 0]} rotation={[tunduk, aksi === 'pikir' ? 0.25 : 0, 0]}>
          <Ball r={0.24} c={kulit} />
          {tk.jilbab ? <Ball p={[0, 0.02, -0.08]} r={0.27} c={baju} s={[1.05, 1.1, 1]} /> : <Ball p={[0, 0.09, -0.04]} r={0.235} c={rambut} s={[1.03, 0.8, 1]} />}
          <Ball p={[-0.08, 0.02, 0.215]} r={0.03} c={P.gelap} s={[1, kedip, 1]} /><Ball p={[0.08, 0.02, 0.215]} r={0.03} c={P.gelap} s={[1, kedip, 1]} />
          <mesh position={[0, -0.09, 0.215]} rotation={[0, 0, aksi === 'sedih' ? Math.PI : 0]} material={clay('#7A3B2E')}>
            <torusGeometry args={[0.05, 0.014, 8, 16, Math.PI]} />
          </mesh>
        </group>
      </group>
    </group>
  );
};
// posisi tokoh per set (di depan/samping benda utama, menghadap kamera)
const SPOT: Record<CSet, [V3, number][]> = {
  meja: [[[-0.95, 0, -1.25], 0.12], [[1.05, 0, -1.3], -0.12]], celengan: [[[-1.45, 0, -1.0], 0.2], [[1.5, 0, -1.05], -0.2]],
  grafik: [[[-0.6, 0, -1.4], 0.1], [[1.3, 0, -1.35], -0.15]], kota: [[[-0.9, 0, 1.5], 0.2], [[0.9, 0, 1.6], -0.2]],
  pasar: [[[-0.4, 0, 0.9], 0.1], [[1.0, 0, 1.3], -0.3]], rumah: [[[-1.1, 0, 1.6], 0.25], [[0.2, 0, 1.9], -0.1]],
};
const SKALA_TOKOH: Record<CSet, number> = {meja: 1.0, celengan: 1.0, grafik: 1.0, kota: 1.0, pasar: 1.05, rumah: 1.05};

// ===== set per adegan (t = detik lokal adegan) =====
const Diorama: React.FC<{a: CAdegan; t: number}> = ({a, t}) => {
  const s = a.seed ?? 1;
  switch (a.set) {
    case 'meja':
      return (<group>
        <RBox p={[0, -0.12, 0]} s={[5.2, 0.24, 3.4]} c={P.kayu} r={0.1} />
        <Koin p={[-0.6, 0, 0.2]} n={7} t={t} mulai={0.2} />
        <Koin p={[-0.1, 0, -0.25]} n={11} t={t} mulai={0.5} />
        <Koin p={[0.42, 0, 0.15]} n={15} t={t} mulai={0.8} />
        <Uang p={[1.3, 0.02, 0.5]} rot={0.35} />
        <Uang p={[1.25, 0.06, 0.45]} rot={0.15} c={P.biru} />
        <RBox p={[-1.55, 0.12, 0.35]} s={[0.9, 0.24, 0.62]} c={P.tanah} r={0.1} />
        <RBox p={[1.6, 0.05, -0.65]} s={[0.46, 0.06, 0.9]} c={P.gelap} r={0.06} />
        <Cyl p={[-1.4, 0.28, -0.75]} r={0.24} h={0.56} c={P.putih} />
        <Pohon p={[-2.1, 0, -1.2]} s={0.7} />
      </group>);
    case 'celengan':
      return (<group>
        <RBox p={[0, -0.12, 0]} s={[5.2, 0.24, 3.4]} c={P.pasir} r={0.1} />
        <Celengan p={[0, 0, 0]} s={1.1} />
        {[0, 1, 2].map((i) => { const at = 0.4 + i * 0.7; const k = ((t - at) % 2.1 + 2.1) % 2.1 / 0.6; const y = 2.6 - Math.min(1, k) * 1.25;
          return t < at || k > 1 ? null : <Cyl key={i} p={[-0.05, y, 0]} r={0.16} h={0.05} c={P.kuning} rot={[Math.PI / 2, 0, 0]} />; })}
        <Koin p={[1.5, 0, 0.6]} n={6} t={t} mulai={0.1} />
        <Koin p={[-1.5, 0, 0.5]} n={4} t={t} mulai={0.3} />
        <Pohon p={[2.0, 0, -1.1]} s={0.8} />
      </group>);
    case 'rumah':
      return (<group>
        <RBox p={[0, -0.12, 0]} s={[6, 0.24, 4.4]} c={P.hijau} r={0.12} />
        <Rumah p={[0, 0, -0.3]} s={1.35} />
        <RBox p={[0, 0.01, 1.35]} s={[0.6, 0.04, 1.4]} c={P.pasir} r={0.02} />
        <Pohon p={[-1.9, 0, -0.6]} /><Pohon p={[1.9, 0, -0.9]} s={0.85} />
        <Mobil p={[1.4, 0, 1.0]} c={P.merah} rot={-0.5} />
        {[-2.4, -1.8, 1.8, 2.4].map((x) => <RBox key={x} p={[x, 0.18, 1.9]} s={[0.08, 0.36, 0.08]} c={P.putih} r={0.02} />)}
      </group>);
    case 'kota':
      return (<group>
        <RBox p={[0, -0.12, 0]} s={[7, 0.24, 6]} c={P.hijau} r={0.12} />
        <RBox p={[0, 0.01, 0.4]} s={[7, 0.04, 1.1]} c={P.abu} r={0.02} />
        {[-2.4, -0.8, 0.8, 2.4].map((x, i) => <Rumah key={x} p={[x, 0, -1.3]} s={0.85 + ((i * s) % 3) * 0.12}
          c={[P.krem, P.putih, P.pasir, P.krem][i]} atap={[P.bata, P.biru, P.merah, P.tanah][i]} />)}
        {[-1.6, 1.6].map((x) => <Rumah key={x} p={[x, 0, 2.0]} s={0.8} rot={Math.PI} atap={P.hijauTua} />)}
        <Mobil p={[-3 + ((t * 0.9) % 6), 0.02, 0.15]} c={P.kuning} rot={0} />
        <Mobil p={[3 - ((t * 0.7 + 2) % 6), 0.02, 0.65]} c={P.biru} rot={Math.PI} />
        <Pohon p={[-3.1, 0, 1.5]} s={0.8} /><Pohon p={[3.1, 0, -2.4]} s={0.9} /><Pohon p={[0, 0, 2.3]} s={0.7} />
      </group>);
    case 'pasar':
      return (<group>
        <RBox p={[0, -0.12, 0]} s={[6.5, 0.24, 5]} c={P.pasir} r={0.12} />
        <Lapak p={[-1.6, 0, -0.6]} atap={P.merah} isi={[P.merah, P.merah, P.kuning, P.hijau, P.hijau, P.kuning, P.merah, P.hijau]} rot={0.25} />
        <Lapak p={[1.5, 0, -0.9]} atap={P.biru} isi={[P.kuning, P.kuning, P.tanah, P.tanah, P.hijau, P.kuning, P.tanah, P.hijau]} rot={-0.25} />
        {[0, 1, 2].map((i) => <RBox key={i} p={[0.1 + i * 0.25, 0.18 + i * 0.0, 1.1 - i * 0.05]} s={[0.5, 0.36, 0.4]} c={P.kayu} r={0.04} />)}
        <Koin p={[-0.6, 0, 1.2]} n={5} t={t} mulai={0.4} />
        <Pohon p={[2.8, 0, 1.4]} s={0.8} />
      </group>);
    case 'grafik':
    default: {
      const tinggi = [0.6, 0.9, 0.8, 1.3, 1.6, 2.1];
      return (<group>
        <RBox p={[0, -0.12, 0]} s={[5.6, 0.24, 3.6]} c={P.krem} r={0.12} />
        {tinggi.map((h, i) => { const k = Math.min(1, Math.max(0.02, (t - 0.2 - i * 0.18) / 0.6)); const e = 1 - Math.pow(1 - k, 3);
          return <RBox key={i} p={[-1.75 + i * 0.7, (h * e) / 2, 0]} s={[0.46, Math.max(0.05, h * e), 0.46]} c={i === tinggi.length - 1 ? P.hijau : P.biru} r={0.08} />; })}
        <Koin p={[2.1, 0, 0.9]} n={8} t={t} mulai={1.2} />
        <Uang p={[-2.0, 0.02, 1.1]} rot={-0.3} />
      </group>);
    }
  }
};

const LUAR = new Set<CSet>(['kota', 'pasar', 'rumah']);
const LANGIT = {pagi: ['#BFE3F2', '#FCE7C8'], sore: ['#F6B47C', '#FBE2B8'], malam: ['#22304A', '#4B4E6E']};

const Adegan3D: React.FC<{a: CAdegan; tl: number; dur: number; w: number; h: number}> = ({a, tl, dur, w, h}) => {
  const waktu = a.waktu ?? 'sore';
  const p = Math.min(1, Math.max(0, tl / Math.max(1, dur + XFADE)));
  const e = p * p * (3 - 2 * p);
  const g = a.gerak ?? 'masuk';
  const potong = !!RAGAM.potong && dur > 3 && tl > dur * 0.5;  // sudut kedua: lebih dekat, dari sisi berlawanan
  // kamera: tinggi 3/4 ke bawah (khas diorama), bergerak pelan
  const jarak = (g === 'masuk' ? 13.5 - 2.2 * e : g === 'keluar' ? 11.3 + 2.2 * e : 12.4) * (potong ? 0.84 : 1);
  const sudut = (g === 'kiri' ? 0.35 - 0.7 * e : g === 'kanan' ? -0.35 + 0.7 * e : 0.18 - 0.1 * e) * (potong ? -1.6 : 1);
  // nyata: kamera setinggi mata (lensa lebar, menatap lurus), bukan sudut atas
  const tinggi = (GAYA === 'nyata' ? 1.9 - 0.2 * e : (4.6 - 0.6 * e) * (RAGAM.tinggi ?? 1)) * (potong ? 0.8 : 1);
  const dekat = LUAR.has(a.set) ? 1 : 0.82;
  const cam: V3 = [Math.sin(sudut) * jarak * dekat, tinggi * dekat, Math.cos(sudut) * jarak * dekat];
  const [l1, l2] = LANGIT_GAYA[GAYA] ?? LANGIT[waktu];
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, ${l1} 0%, ${l2} 70%)`}}>
      <ThreeCanvas width={w} height={h} shadows camera={{fov: GAYA === 'nyata' ? 42 : RAGAM.fov ?? 30, position: cam, near: 0.1, far: 100}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace, preserveDrawingBuffer: true}}
        onCreated={({camera}) => camera.lookAt(0, 0.5, 0)}>{/* sama dengan CamLook: still dan video harus sama */}
        <CamLook p={cam} />
        <fog attach="fog" args={[l2, 18, 48]} />
        <hemisphereLight args={[l1, '#8a6a4a', GAYA === 'neon' ? 0.08 : waktu === 'malam' ? 0.45 : 0.85]} />
        {GAYA === 'neon' && <pointLight position={[0, 3, 2]} intensity={10} distance={12} color="#B48CFF" />}
        <directionalLight position={[4.5, 7, 3.5]} intensity={GAYA === 'neon' ? 0.3 : waktu === 'malam' ? 0.7 : 2.8} color={waktu === 'malam' ? '#9FB3FF' : '#FFE2B8'} castShadow
          shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-radius={6} shadow-bias={-0.0004}
          shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} />
        {waktu === 'malam' && <pointLight position={[0, 2.2, 1.2]} intensity={6} distance={6} color="#FFC77A" />}
        {LUAR.has(a.set) ? <Luar seed={a.seed ?? 1} malam={waktu === 'malam'} /> : <Dalam malam={waktu === 'malam'} />}
        <group scale={LUAR.has(a.set) ? 0.85 : 1.05}>
          <Diorama a={a} t={tl} />
          {(a.tokoh ?? []).slice(0, 2).map((tk, i) => { const [pp, rr] = SPOT[a.set][i];
            return <Orang key={i} p={[pp[0], LUAR.has(a.set) ? 0 : -0.25, pp[2]]} rot={rr} tk={tk} t={tl} i={i} s={SKALA_TOKOH[a.set]} />; })}
        </group>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// arahkan kamera ke pusat diorama setiap frame
const CamLook: React.FC<{p: V3}> = ({p}) => {
  const {camera} = useThree();
  camera.position.set(p[0], p[1], p[2]); camera.lookAt(0, 0.5, 0); camera.updateProjectionMatrix();
  return null;
};

/** Lapisan latar clay: satu diorama per adegan, potong silang, lalu vignette dan grain tipis (sama seperti sinema). */
export const ClayLayer: React.FC<{v: CSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, durs, t}) => {
  const {width, height} = useVideoConfig();
  GAYA = v.gaya ?? 'clay'; RAGAM = v.ragam ?? {};
  return (
    <AbsoluteFill>
      {starts.map((st, i) => {
        const tl = t - st; const a = v.adegan[Math.min(i, v.adegan.length - 1)];
        if (tl < -0.01 || tl > durs[i] + XFADE) return null;
        const o = i === 0 ? 1 : Math.min(1, tl / XFADE);
        return <AbsoluteFill key={i} style={{opacity: o}}><Adegan3D a={a} tl={tl} dur={durs[i]} w={width} h={height} /></AbsoluteFill>;
      })}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 65% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.4) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 80%, rgba(0,0,0,0.62) 100%)'}} />
      <Img src={staticFile('grain.png')} style={{position: 'absolute', width, height, opacity: 0.18}} />
    </AbsoluteFill>
  );
};
