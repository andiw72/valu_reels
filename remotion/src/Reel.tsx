// Satu reel dari spec.json (ditulis pipeline/produksi.py): adegan berurutan, subtitle per kalimat, audio vo-mix.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {Background, C, Cap, Captions, FONT, SceneShell, TebakDulu, VW, tebakJendela, tebakSamar, XFADE, Z, fit, titikTekan, warna, zoomKamera} from './kit';
import {TPL} from './tpl';
import {Latar} from './tokoh';
import {KartuVoxel, Panel, VSpec, VoxelAdegan} from './voxel';
import {SSpec, SinemaLabel, SinemaLayer, Ticker} from './sinema';
import {CSpec, ClayLayer} from './clay';
import {TSpec, TierLayer} from './tier';
import {DATA3D_PENUH, DSpec, Data3DLayer, Lempeng} from './data3d';
import {PANGGUNG_TPL, PSpec, PanggungAdegan, PanggungLatar} from './panggung';
import {G2, Gaya2D, Notif, Papan, PapanHook} from './gaya2d';
import {TgSpec, TanggaLayer} from './tangga';
import {DuniaLayer, DuniaSpec} from './dunia';
import {KSpec, KlipLayer} from './klip';

export type Scene = {tpl: string; dur: number; caps: Cap[]; data: any; warna?: string};
export type Spec = {id: string; fps: number; tekan?: {at: number; tahan: number}[]; scenes: Scene[]; audio: string; disclaimer?: string; glow?: string; latar?: string; voxel?: VSpec; sinema?: SSpec; clay?: CSpec; tier?: TSpec; tangga?: TgSpec; dunia?: DuniaSpec; gaya2d?: G2; klip?: KSpec; panggung?: PSpec; data3d?: DSpec; tebak?: {warna?: string | null}; papan?: {warna?: string | null; label?: (string | null)[]; sub?: (string | null)[]; big?: (string | null)[]}};

const WEIGHTS: [string, string][] = [['500', 'Medium'], ['600', 'SemiBold'], ['700', 'Bold'], ['800', 'ExtraBold'], ['900', 'Black']];

const PapanSeq: React.FC<{sc: Scene; babak: number; warna?: string | null; label?: string | null; sub?: string | null; big?: string | null}> = ({sc, babak, warna, label, sub, big}) => {
  const {fps} = useVideoConfig(); const f = useCurrentFrame();
  return <Papan caps={sc.caps as any} t={f / fps} babak={babak} accent={warna ?? '#F2B544'} label={label} sub={sub} big={big} />;
};

// adegan i ditutup cuplikan nyata (tanpa dunia 3D di bawahnya): isi memakai panel, pembuka memakai papan ringkas supaya cuplikan terlihat
const adaKlip = (spec: Spec, i: number) => !spec.clay && !spec.sinema && !spec.gaya2d && !!spec.klip?.adegan.some((a) => a.i === i);

const Body: React.FC<{sc: Scene; first: boolean; voxel?: boolean; g2?: G2; klip?: boolean; pg?: PSpec; d3?: DSpec; i: number}> = ({sc, first, voxel, g2, klip, pg, d3, i}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const T = TPL[sc.tpl];
  if (sc.tpl === 'tier' || sc.tpl === 'tangga' || sc.tpl === 'dunia') return null;  // tangga: dunia gerak utuh di TanggaLayer  // selingan kasta: semua gambar di TierLayer
  if (g2 && (sc.tpl === 'cerita' || sc.tpl === 'sinema')) return <Notif caps={sc.caps as any} t={f / fps} jenis={g2.jenis} accent={g2.warna ?? warna(sc.warna)} kartu={g2.kartu} />;
  if (sc.tpl === 'sinema') return <SinemaLabel d={sc.data} t={f / fps} fps={fps} caps={sc.caps} />;
  if (klip && sc.tpl === 'hook') return <PapanHook d={sc.data} caps={sc.caps as any} t={f / fps} accent={warna(sc.warna)} />;
  if (pg && sc.tpl === 'outro_app') return <><AbsoluteFill style={{background: 'rgba(8,14,30,0.86)'}} /><T d={sc.data} caps={sc.caps} t={f / fps} dur={sc.dur} accent={warna(sc.warna)} fps={fps} first={first} /></>;
  if (pg && PANGGUNG_TPL.has(sc.tpl)) return <PanggungAdegan v={pg} i={i} tpl={sc.tpl} d={sc.data} caps={sc.caps as any} t={f / fps} dur={sc.dur} fps={fps} />;
  if (d3 && !klip) { // sinema 3D dari data: data yang sudah jadi benda tidak ditulis lagi di panel
    const b = d3.adegan[Math.min(i, d3.adegan.length - 1)].bentuk;
    if (sc.tpl === 'hook') return <PapanHook d={sc.data} caps={sc.caps as any} t={f / fps} accent={warna(sc.warna)} />;
    if (sc.tpl === 'banding' && DATA3D_PENUH.has(b)) return null;
    if (sc.tpl === 'daftar' && b === 'lempeng') return <Lempeng d={sc.data} caps={sc.caps as any} t={f / fps} accent={warna(sc.warna)} />;
  }
  if (!T) throw new Error('template tidak dikenal: ' + sc.tpl);
  const t = f / fps;
  if (voxel && sc.tpl === 'cerita') return <KartuVoxel d={sc.data} t={t} fps={fps} caps={sc.caps} accent={warna(sc.warna)} />;
  const el = <T d={sc.data} caps={sc.caps} t={t} dur={sc.dur} accent={warna(sc.warna)} fps={fps} first={first} />;
  return voxel ? <Panel t={t} fps={fps}>{el}</Panel> : el;
};

// adegan voxel: latar + tokoh per adegan, potong silang 0,25 dtk
const VoxelLayer: React.FC<{spec: Spec; starts: number[]}> = ({spec, starts}) => {
  const {fps} = useVideoConfig(); const t = useCurrentFrame() / fps; const v = spec.voxel!; const S = spec.scenes;
  return (
    <AbsoluteFill>
      {S.map((sc, i) => {
        const tl = t - starts[i]; const a = v.adegan[Math.min(i, v.adegan.length - 1)];
        if (tl < -0.01 || tl > sc.dur + XFADE) return null;
        const o = i === 0 ? 1 : Math.min(1, tl / XFADE);
        return <AbsoluteFill key={i} style={{opacity: o}}><VoxelAdegan v={v} a={a} caps={sc.caps} tl={tl} dur={sc.dur} fps={fps} /></AbsoluteFill>;
      })}
    </AbsoluteFill>
  );
};

export const Reel: React.FC<{spec: Spec}> = ({spec}) => {
  const {fps} = useVideoConfig(); const f = useCurrentFrame(); const tAbs = f / fps;
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all(WEIGHTS.map(([w, n]) => loadFont({family: 'Inter', url: staticFile(`fonts/Inter-${n}.otf`), weight: w})))
      .then(() => continueRender(handle)).catch((e) => cancelRender(e));
  }, [handle]);
  const S = spec.scenes; let s = 0; const starts = S.map((x) => { const v = s; s += x.dur; return v; });
  const idx = Math.max(0, starts.findIndex((st, i) => tAbs >= st && tAbs < st + S[i].dur));
  // zoom penekanan (16 Des 2026): latar + adegan ikut zoom; subtitle tidak ikut supaya tetap di pita aman
  const [tekan] = useState(() => spec.tekan ?? titikTekan(S));  // spec.tekan dari pipeline/sfx.py (bunyi zoom ikut titik yang sama)
  const z = zoomKamera(tAbs, tekan);
  const samar = spec.tebak ? tebakSamar(tAbs, tebakJendela(tekan, s, S)) : 0;  // variasi tebak: isi disamarkan sampai angka diucapkan
  return (
    <AbsoluteFill style={{fontVariantNumeric: 'tabular-nums'}}>
      <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: '50% 38%', filter: samar > 0.01 ? `blur(${(14 * samar).toFixed(1)}px) brightness(${(1 - 0.35 * samar).toFixed(2)})` : undefined}}>
      {spec.data3d ? <Data3DLayer v={spec.data3d} scenes={S as any} starts={starts} durs={S.map((x) => x.dur)} t={tAbs} xf={XFADE} /> : spec.panggung ? <PanggungLatar v={spec.panggung} t={tAbs} idx={idx} mulai={starts[idx]} /> : spec.dunia ? <DuniaLayer v={spec.dunia} starts={starts} durs={S.map((x) => x.dur)} t={tAbs} /> : spec.tangga ? <TanggaLayer v={spec.tangga} starts={starts} durs={S.map((x) => x.dur)} t={tAbs} /> : spec.gaya2d ? <Gaya2D v={spec.gaya2d} t={tAbs} /> : spec.tier ? <TierLayer v={spec.tier} starts={starts} durs={S.map((x) => x.dur)} t={tAbs} /> : spec.clay ? <ClayLayer v={spec.clay} starts={starts} durs={S.map((x) => x.dur)} t={tAbs} /> : spec.sinema ? <SinemaLayer v={spec.sinema} starts={starts} durs={S.map((x) => x.dur)} t={tAbs} /> : spec.voxel ? <VoxelLayer spec={spec} starts={starts} /> : spec.latar ? (() => {
        // latar adegan hangat: terang saat adegan cerita, diredupkan di adegan data supaya kartu terbaca (transisi halus 0,4 dtk)
        const r = (i: number) => (S[i].tpl === 'cerita' ? 0 : 0.66);
        const tIn = tAbs - starts[idx]; const prev = idx > 0 ? r(idx - 1) : r(idx);
        const redup = prev + (r(idx) - prev) * Math.min(1, Math.max(0, tIn / 0.4));
        return <Latar jenis={spec.latar} t={tAbs} redup={redup} />;
      })() : <Background glow={spec.glow ?? C.hijau} glow2={warna(S[idx].warna)} />}
      {spec.klip && !spec.dunia && !spec.tangga && !spec.tier && !spec.gaya2d && <KlipLayer v={spec.klip} starts={starts} durs={S.map((x) => x.dur)} />}
      {S.map((sc, i) => {
        const last = i === S.length - 1;
        return (
          <Sequence key={i} from={Math.round(starts[i] * fps)} durationInFrames={Math.round(sc.dur * fps) + (last ? 0 : Math.round(XFADE * fps))} name={`${i}-${sc.tpl}`}>
            <SceneShell dur={sc.dur} last={last} first={i === 0}><Body sc={sc} first={i === 0} klip={adaKlip(spec, i)} voxel={!!spec.voxel || !!spec.sinema || !!spec.clay || (!!spec.data3d && sc.tpl !== 'outro_app') || adaKlip(spec, i)} g2={spec.gaya2d} pg={spec.panggung} d3={spec.data3d} i={i} /></SceneShell>
            {spec.papan && !spec.tier && !spec.tangga && !spec.dunia && (sc.tpl === 'sinema' || sc.tpl === 'cerita') && <PapanSeq sc={sc} babak={i + 1} warna={spec.papan.warna} label={spec.papan.label?.[i]} sub={spec.papan.sub?.[i]} big={spec.papan.big?.[i]} />}
          </Sequence>
        );
      })}
      </AbsoluteFill>
      {S.map((sc, i) => (
        <Sequence key={'c' + i} from={Math.round(starts[i] * fps)} durationInFrames={Math.round(sc.dur * fps)} name={`${i}-sub`}>
          <Captions caps={sc.caps} accent={warna(sc.warna)} />
        </Sequence>
      ))}
      {spec.tebak && <TebakDulu tekan={tekan} total={s} accent={spec.tebak.warna || C.hijau} scenes={S} />}
      {(spec.clay?.ticker ?? spec.sinema?.ticker) && S[idx].tpl === 'sinema' && <Ticker tk={spec.clay?.ticker ?? spec.sinema?.ticker} t={tAbs - (idx > 0 && S[idx - 1].tpl !== 'sinema' ? starts[idx] : 0)} fps={fps} />}
      {/* disclaimer kecil di video dihapus (pemilik 12 Des 2026): cukup di caption */}
      <Audio src={staticFile(spec.audio)} />
    </AbsoluteFill>
  );
};
