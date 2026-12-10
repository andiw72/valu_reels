import React from 'react';
import {Composition} from 'remotion';
import {Reel, Spec} from './Reel';
import {Cover} from './Cover';

const contoh: Spec = {id: 'contoh', fps: 30, audio: 'contoh.wav', scenes: [{tpl: 'hook', dur: 2, caps: [{at: 0, dur: 2, sp: 1.5, show: 'Contoh'}], data: {big: 'Rp1'}}]};

export const RemotionRoot: React.FC = () => (
  <>
  <Composition id="Cover" component={Cover as any} fps={30} width={1080} height={1920} durationInFrames={1}
    defaultProps={{judul: 'Cicilan **2,95%** itu kecil?', seri: 'hitung-hitungan', warna: 'emas'}} />
  <Composition id="Reel" component={Reel as any} fps={30} width={1080} height={1920} durationInFrames={60} defaultProps={{spec: contoh}}
    calculateMetadata={({props}: any) => {
      const sp: Spec = props.spec;
      return {fps: sp.fps, durationInFrames: Math.round(sp.scenes.reduce((a, b) => a + b.dur, 0) * sp.fps)};
    }} />
  </>
);
