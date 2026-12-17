// Selingan "kasta" (pemilik 17 Des 2026 17:01): simulasi fisika gabung-naik-tingkat ala reel merge yang viral (koin jatuh ke labu
// bundar, dua koin sekasta bersentuhan lalu melebur jadi satu koin kasta di atasnya). Isinya tingkatan jenis instrumen atau jenis
// emiten IHSG. Kasta ke-i baru boleh terbentuk saat adegan ke-i mulai, jadi koin besar muncul tepat saat narasi menyebutnya.
// Fisika 2D deterministik (Verlet + substep), dihitung sekali dari frame 0 dan disimpan, jadi render paralel tetap sama hasilnya.
import React, {useMemo} from 'react';
import {AbsoluteFill, Img, interpolate, Easing, staticFile, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {FONT} from './kit';

export type TTier = {nama: string; kode: string; warna: string};
export type TSpec = {judul: string; tiers: TTier[]; seed?: number; satuan?: string};

// ===== dunia (satuan dunia) =====
const R = 4.2;          // jari-jari labu
const HW = 0.82;        // setengah lebar leher labu
const YJ = Math.sqrt(R * R - HW * HW); // tinggi sambungan leher
const YSPAWN = Math.sqrt(R * R - HW * HW) + 1.75; // tepat di mulut leher
const R0 = 0.3, FAK = 1.3;
const rad = (k: number) => R0 * Math.pow(FAK, k);
const MAKS_BOLA = 70;

type Bola = {id: number; k: number; x: number; y: number; vx: number; vy: number; a: number; lahir: number};
type Potret = {id: number; k: number; x: number; y: number; a: number; lahir: number}[];
type Hasil = {frames: Potret[]; puncak: number[]; jatuh: number[]; bentuk: number[]};

const cache = new Map<string, Hasil>();

function simulasi(starts: number[], total: number, fps: number, K: number, seed: number): Hasil {
  const key = JSON.stringify([starts, total, fps, K, seed]);
  const ada = cache.get(key); if (ada) return ada;
  let s = (seed * 9301 + 49297) % 233280 || 1;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const B: Bola[] = []; let nid = 1; let acc = 0; let maks = 0; let jatuh = 0;
  const bentuk: number[] = new Array(K).fill(-1); bentuk[0] = 0;
  const paksa: boolean[] = new Array(K).fill(false);
  const frames: Potret[] = []; const puncak: number[] = []; const jatuhF: number[] = [];
  const N = Math.ceil(total * fps) + 1; const SUB = 6; const dt = 1 / fps / SUB; const G = -13;
  const boleh = (t: number) => { let a = 0; for (let i = 0; i < K; i++) if (starts[i] <= t + 1e-6) a = i; return a; };
  for (let f = 0; f < N; f++) {
    const t = f / fps; const al = boleh(t);
    // kucuran koin kasta 0 dari atas leher, makin deras menjelang akhir
    const laju = 1.6 + 4.2 * Math.min(1, t / Math.max(1, total));
    acc += laju / fps;
    while (acc >= 1) {
      acc -= 1;
      if (B.length < MAKS_BOLA && t < total - 1.2) {
        B.push({id: nid++, k: 0, x: (rnd() - 0.5) * 0.7, y: YSPAWN + rnd() * 0.4, vx: (rnd() - 0.5) * 0.6, vy: -3 - rnd() * 2, a: rnd() * 6.28, lahir: -1});
        jatuh++;
      }
    }
    // jaminan alur: kasta baru wajib terbentuk di awal adegannya. Kalau pasangan kasta di bawahnya kurang, jatuhkan di dalam labu.
    for (let i = 1; i <= al; i++) {
      if (bentuk[i] >= 0 || paksa[i] || t < starts[i] + 0.15) continue;
      paksa[i] = true;
      const c = B.filter((b) => b.k === i - 1).length;
      for (let j = c; j < 2; j++) {
        const r = rad(i - 1);
        B.push({id: nid++, k: i - 1, x: (j === 0 ? -1 : 1) * Math.min(R - r - 0.1, r + 0.2), y: Math.min(YJ - r - 0.05, R - r - 0.4), vx: 0, vy: -1, a: rnd() * 6.28, lahir: t});
      }
    }
    for (let sub = 0; sub < SUB; sub++) {
      const ts = t + sub * dt;
      // magnet: pasangan kasta (al-1) yang belum melahirkan kasta al saling tarik supaya lahir tepat waktu; kasta lain tarik lemah
      for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) {
        const p = B[i], q = B[j]; if (p.k !== q.k || p.k + 1 > al) continue;
        const dx = q.x - p.x, dy = q.y - p.y; const d = Math.hypot(dx, dy) || 1e-6;
        const urgen = bentuk[p.k + 1] < 0;
        const kuat = urgen ? 42 : (d < 3 * (rad(p.k) * 2) ? 3 : 0);
        if (!kuat) continue;
        const ax = (dx / d) * kuat * dt, ay = (dy / d) * kuat * dt;
        p.vx += ax; p.vy += ay; q.vx -= ax; q.vy -= ay;
      }
      for (const b of B) {
        b.vy += G * dt; b.vx *= 0.9995; b.vy *= 0.9995;
        b.x += b.vx * dt; b.y += b.vy * dt; b.a -= (b.vx / rad(b.k)) * dt;
      }
      for (let it = 0; it < 3; it++) {
        for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) {
          const p = B[i], q = B[j]; const rp = rad(p.k), rq = rad(q.k);
          const dx = q.x - p.x, dy = q.y - p.y; const d2 = dx * dx + dy * dy; const rr = rp + rq;
          if (d2 >= rr * rr) continue;
          const d = Math.sqrt(d2) || 1e-6; const nx = dx / d, ny = dy / d; const lap = rr - d;
          const mp = rp * rp, mq = rq * rq; const wp = mq / (mp + mq), wq = mp / (mp + mq);
          p.x -= nx * lap * wp; p.y -= ny * lap * wp; q.x += nx * lap * wq; q.y += ny * lap * wq;
          const vn = (q.vx - p.vx) * nx + (q.vy - p.vy) * ny;
          if (vn < 0) { const im = vn * 1.15; p.vx += nx * im * wp; p.vy += ny * im * wp; q.vx -= nx * im * wq; q.vy -= ny * im * wq; }
        }
        for (const b of B) {
          const r = rad(b.k);
          if (b.y > YJ - 0.02 && Math.abs(b.x) < HW + r) {
            // leher: dinding tegak
            const lim = Math.max(0, HW - r);
            if (b.x > lim) { b.x = lim; if (b.vx > 0) b.vx *= -0.25; }
            if (b.x < -lim) { b.x = -lim; if (b.vx < 0) b.vx *= -0.25; }
          } else {
            const d = Math.hypot(b.x, b.y) || 1e-6;
            if (d + r > R) {
              const nx = b.x / d, ny = b.y / d; b.x = nx * (R - r); b.y = ny * (R - r);
              const vn = b.vx * nx + b.vy * ny; if (vn > 0) { b.vx -= nx * vn * 1.3; b.vy -= ny * vn * 1.3; }
              b.vx *= 0.985; b.vy *= 0.985;
            }
          }
        }
      }
      // lebur: dua koin sekasta bersentuhan dan kasta berikutnya sudah boleh
      for (let i = 0; i < B.length; i++) {
        for (let j = i + 1; j < B.length; j++) {
          const p = B[i], q = B[j]; if (p.k !== q.k || p.k + 1 > al || p.k + 1 >= K) continue;
          const d = Math.hypot(q.x - p.x, q.y - p.y); if (d > rad(p.k) * 2 + 0.03) continue;
          const k = p.k + 1;
          const nb: Bola = {id: nid++, k, x: (p.x + q.x) / 2, y: (p.y + q.y) / 2, vx: (p.vx + q.vx) / 2, vy: (p.vy + q.vy) / 2 + 1.5, a: (p.a + q.a) / 2, lahir: ts};
          B.splice(j, 1); B.splice(i, 1); B.push(nb);
          if (bentuk[k] < 0) bentuk[k] = ts;
          maks = Math.max(maks, k);
          i = -1; break;
        }
      }
    }
    frames.push(B.map((b) => ({id: b.id, k: b.k, x: b.x, y: b.y, a: b.a, lahir: b.lahir})));
    puncak.push(maks); jatuhF.push(jatuh);
  }
  const h = {frames, puncak, jatuh: jatuhF, bentuk};
  cache.set(key, h); return h;
}

// ===== bahan =====
const bump = (() => {
  let tex: THREE.CanvasTexture | null = null;
  return () => {
    if (tex) return tex;
    const n = 256; const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d')!;
    const img = g.createImageData(n, n); let s = 11;
    const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    for (let i = 0; i < n * n; i++) { const v = 116 + rnd() * 24; img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v; img.data[i * 4 + 3] = 255; }
    g.putImageData(img, 0, 0); g.globalAlpha = 0.2; g.strokeStyle = '#fff'; g.lineWidth = 3;
    for (let k = 0; k < 30; k++) { g.beginPath(); g.arc(rnd() * n, rnd() * n, 6 + rnd() * 20, rnd() * 6, rnd() * 6 + 2); g.stroke(); }
    tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; return tex;
  };
})();

const gelap = (hex: string, f: number) => { const c = new THREE.Color(hex); c.multiplyScalar(f); return '#' + c.getHexString(); };
const sisi = new Map<string, THREE.MeshStandardMaterial>();
const matSisi = (w: string) => {
  let m = sisi.get(w);
  if (!m) { m = new THREE.MeshStandardMaterial({color: gelap(w, 0.72), roughness: 0.88, bumpMap: bump(), bumpScale: 0.02}); sisi.set(w, m); }
  return m;
};
const muka = new Map<string, THREE.MeshStandardMaterial>();
const matMuka = (tr: TTier) => {
  const key = tr.warna + tr.kode;
  let m = muka.get(key);
  if (!m) {
    const n = 512; const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d')!;
    g.fillStyle = tr.warna; g.fillRect(0, 0, n, n);
    // relief cincin koin
    g.strokeStyle = gelap(tr.warna, 0.7); g.lineWidth = 22; g.beginPath(); g.arc(n / 2, n / 2, n * 0.4, 0, Math.PI * 2); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 6; g.beginPath(); g.arc(n / 2, n / 2, n * 0.43, Math.PI * 1.05, Math.PI * 1.6); g.stroke();
    const t = tr.kode; const fs = t.length <= 2 ? 210 : t.length === 3 ? 160 : t.length === 4 ? 125 : 100;
    g.font = `900 ${fs}px Inter, "Helvetica Neue", Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = gelap(tr.warna, 0.55); g.fillText(t, n / 2 + 5, n / 2 + 9);
    g.fillStyle = '#FFF8EC'; g.fillText(t, n / 2, n / 2 + 3);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    m = new THREE.MeshStandardMaterial({map: tex, roughness: 0.82, bumpMap: bump(), bumpScale: 0.015});
    muka.set(key, m);
  }
  return m;
};
const geoKoin = new Map<number, THREE.CylinderGeometry>();
const koinGeo = (k: number) => {
  let g = geoKoin.get(k);
  if (!g) { const r = rad(k); g = new THREE.CylinderGeometry(r, r, Math.max(0.12, r * 0.34), 44); geoKoin.set(k, g); }
  return g;
};

const Koin: React.FC<{b: Potret[number]; tr: TTier; t: number}> = ({b, tr, t}) => {
  const umur = b.lahir < 0 ? 9 : t - b.lahir;
  const pop = umur < 0.45 ? 1 + 0.38 * Math.sin((umur / 0.45) * Math.PI) * (1 - umur / 0.45) + (umur < 0.08 ? -0.25 * (1 - umur / 0.08) : 0) : 1;
  const ms = matSisi(tr.warna);
  return (
    <group position={[b.x, b.y, 0]} rotation={[0, 0, b.a * 0.25]} scale={pop}>
      <mesh geometry={koinGeo(b.k)} material={[ms, matMuka(tr), ms]} rotation={[Math.PI / 2, 0, 0]} castShadow receiveShadow />
    </group>
  );
};

const Labu: React.FC<{t: number}> = ({t}) => {
  const a = Math.asin(HW / R) + 0.06;
  const hue = (t * 0.08) % 1;
  const mat = useMemo(() => new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.3, emissiveIntensity: 1.6}), []);
  mat.emissive.setHSL(hue, 0.85, 0.55); mat.color.setHSL(hue, 0.6, 0.7);
  const tinggi = 1.7;
  return (
    <group>
      <mesh rotation={[0, 0, Math.PI / 2 + a]} material={mat}><torusGeometry args={[R + 0.13, 0.11, 18, 180, Math.PI * 2 - 2 * a]} /></mesh>
      {[-1, 1].map((sg) => (
        <mesh key={sg} position={[sg * (HW + 0.13), YJ + tinggi / 2 - 0.05, 0]} material={mat}><cylinderGeometry args={[0.11, 0.11, tinggi, 16]} /></mesh>
      ))}
      {/* kaca: piringan tipis sedikit lebih terang di dalam labu */}
      <mesh position={[0, 0, -0.62]}><circleGeometry args={[R + 0.05, 96]} /><meshStandardMaterial color="#2A3A5C" roughness={0.6} /></mesh>
    </group>
  );
};

const Kamera: React.FC<{z: number; y: number}> = ({z, y}) => {
  const {camera} = useThree();
  camera.position.set(0, y, z); camera.lookAt(0, y, 0); camera.updateProjectionMatrix();
  return null;
};

/** Lapisan selingan kasta: menggantikan latar, satu simulasi utuh dari awal sampai akhir reel. */
export const TierLayer: React.FC<{v: TSpec; starts: number[]; durs: number[]; t: number}> = ({v, starts, durs, t}) => {
  const {width, height, fps} = useVideoConfig();
  const K = v.tiers.length; const total = starts[starts.length - 1] + durs[durs.length - 1];
  const sim = useMemo(() => simulasi(starts.slice(0, K), total, fps, K, v.seed ?? 7), [JSON.stringify(starts), total, fps, K, v.seed]);
  const f = Math.min(sim.frames.length - 1, Math.max(0, Math.round(t * fps)));
  const bola = sim.frames[f]; const pk = sim.puncak[f];
  // kamera: pusat labu di y 760 px (area aman 250-1040), dorong pelan saat kasta tertinggi lahir
  const ahir = sim.bentuk[K - 1]; const dorong = ahir >= 0 ? interpolate(t, [ahir, ahir + 1.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)}) : 0;
  const zc = 33 - 2.4 * dorong;
  const fov = 45.6; const pxPerUnit = height / (2 * zc * Math.tan((fov / 2) * Math.PI / 180));
  const yc = -(height / 2 - 770) / pxPerUnit; // kamera di bawah pusat labu: labu tampil di y 770 px, di atas pita subtitle
  const tr = v.tiers[pk]; const lahirPk = sim.bentuk[pk] ?? 0;
  const pop = interpolate(t - lahirPk, [0, 0.18, 0.4], [0.6, 1.12, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 90% 70% at 50% 40%, #22304F 0%, #0B1222 75%)'}}>
      <ThreeCanvas width={width} height={height} shadows camera={{fov, position: [0, yc, zc], near: 0.1, far: 100}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace, preserveDrawingBuffer: true}}
        onCreated={({camera}) => { camera.position.set(0, yc, zc); camera.lookAt(0, yc, 0); }}>
        <Kamera z={zc} y={yc} />
        <hemisphereLight args={['#BFD4FF', '#3A2A20', 0.9]} />
        <directionalLight position={[-4, 7, 9]} intensity={2.6} color="#FFE6C4" castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048}
          shadow-radius={5} shadow-bias={-0.0005} shadow-camera-left={-7} shadow-camera-right={7} shadow-camera-top={9} shadow-camera-bottom={-7} />
        <pointLight position={[3, -2, 5]} intensity={8} distance={14} color="#8FB4FF" />
        <mesh position={[0, 0, -0.7]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#1B2741" roughness={0.95} bumpMap={bump()} bumpScale={0.02} /></mesh>
        <Labu t={t} />
        {bola.map((b) => <Koin key={b.id} b={b} tr={v.tiers[b.k]} t={t} />)}
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 65% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.45) 100%)'}} />
      <Img src={staticFile('grain.png')} style={{position: 'absolute', width, height, opacity: 0.14}} />
      {/* kepala: judul seri + kasta tertinggi yang sudah lahir */}
      <div style={{position: 'absolute', left: 120, right: 120, top: 165, textAlign: 'center', fontFamily: FONT}}>
        <div style={{color: '#B4BCC6', fontSize: 30, fontWeight: 700, letterSpacing: 3, textTransform: 'uppercase'}}>{v.judul}</div>
        <div style={{marginTop: 6, color: '#fff', fontSize: 64, fontWeight: 900, lineHeight: 1.05, transform: `scale(${pop})`, textShadow: '0 4px 18px rgba(0,0,0,0.55)'}}>
          <span style={{color: tr.warna}}>{pk + 1}/{K}</span> {tr.nama}
        </div>
      </div>
      {/* tangga kasta di kiri: yang sudah lahir menyala */}
      <div style={{position: 'absolute', left: 112, top: 430, display: 'flex', flexDirection: 'column-reverse', gap: 14, fontFamily: FONT}}>
        {v.tiers.map((x, i) => {
          const nyala = i <= pk; const baru = i === pk ? pop : 1;
          return (
            <div key={i} style={{width: 64, height: 64, borderRadius: 9999, background: nyala ? x.warna : 'rgba(255,255,255,0.08)', border: `3px solid ${nyala ? '#fff' : 'rgba(255,255,255,0.18)'}`,
              display: 'flex', alignItems: 'center', justifyContent: 'center', color: nyala ? '#fff' : 'rgba(255,255,255,0.35)', fontSize: x.kode.length > 3 ? 15 : 19, fontWeight: 900,
              transform: `scale(${baru})`, boxShadow: nyala ? `0 0 18px ${x.warna}` : 'none'}}>{x.kode}</div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, textAlign: "center", top: 292, color: 'rgba(255,255,255,0.7)', fontFamily: FONT, fontSize: 28, fontWeight: 800}}>
        {sim.jatuh[f]} {v.satuan ?? 'koin'}
      </div>
    </AbsoluteFill>
  );
};
