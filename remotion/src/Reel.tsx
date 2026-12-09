// Satu reel dari spec.json (ditulis pipeline/produksi.py): adegan berurutan, subtitle per kalimat, audio vo-mix.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {Background, C, Cap, Captions, FONT, SceneShell, VW, XFADE, Z, fit, warna} from './kit';
import {TPL} from './tpl';
import {Latar} from './tokoh';

export type Scene = {tpl: string; dur: number; caps: Cap[]; data: any; warna?: string};
export type Spec = {id: string; fps: number; scenes: Scene[]; audio: string; disclaimer?: string; glow?: string; latar?: string};

const WEIGHTS: [string, string][] = [['500', 'Medium'], ['600', 'SemiBold'], ['700', 'Bold'], ['800', 'ExtraBold'], ['900', 'Black']];

const Body: React.FC<{sc: Scene; first: boolean}> = ({sc, first}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const T = TPL[sc.tpl];
  if (!T) throw new Error('template tidak dikenal: ' + sc.tpl);
  return <T d={sc.data} caps={sc.caps} t={f / fps} dur={sc.dur} accent={warna(sc.warna)} fps={fps} first={first} />;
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
  const disc = spec.disclaimer ?? '';
  return (
    <AbsoluteFill>
      {spec.latar ? (() => {
        // latar adegan hangat: terang saat adegan cerita, diredupkan di adegan data supaya kartu terbaca (transisi halus 0,4 dtk)
        const r = (i: number) => (S[i].tpl === 'cerita' ? 0 : 0.66);
        const tIn = tAbs - starts[idx]; const prev = idx > 0 ? r(idx - 1) : r(idx);
        const redup = prev + (r(idx) - prev) * Math.min(1, Math.max(0, tIn / 0.4));
        return <Latar jenis={spec.latar} t={tAbs} redup={redup} />;
      })() : <Background glow={spec.glow ?? C.hijau} glow2={warna(S[idx].warna)} />}
      {S.map((sc, i) => {
        const last = i === S.length - 1;
        return (
          <Sequence key={i} from={Math.round(starts[i] * fps)} durationInFrames={Math.round(sc.dur * fps) + (last ? 0 : Math.round(XFADE * fps))} name={`${i}-${sc.tpl}`}>
            <SceneShell dur={sc.dur} last={last} first={i === 0}><Body sc={sc} first={i === 0} /></SceneShell>
          </Sequence>
        );
      })}
      {S.map((sc, i) => (
        <Sequence key={'c' + i} from={Math.round(starts[i] * fps)} durationInFrames={Math.round(sc.dur * fps)} name={`${i}-sub`}>
          <Captions caps={sc.caps} accent={warna(sc.warna)} />
        </Sequence>
      ))}
      {disc && idx >= 1 && (
        <div style={{position: 'absolute', left: Z.x0, width: VW, top: 1030, textAlign: 'center', fontFamily: FONT, fontSize: fit(disc, VW, 28, 28, 0.5),
          fontWeight: 600, color: C.dim, whiteSpace: 'nowrap'}}>{disc}</div>
      )}
      <Audio src={staticFile(spec.audio)} />
    </AbsoluteFill>
  );
};
