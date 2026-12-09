// Template adegan berbasis data. Tiap template hanya menampilkan isi `data` dari spec (angka sudah dihitung pipeline Python),
// muncul mengikuti waktu kalimat (`caps`). Area visual: y 250-1040, x 120-960.
import React from 'react';
import {interpolate} from 'remotion';
import {Big, C, Cap, CX, FONT, Kicker, MAXW, Para, Stamp, VW, Z, fit, fmtAngka, prog, revealAt, springAt, warna} from './kit';

export type TplProps = {d: any; caps: Cap[]; t: number; dur: number; accent: string; fps: number; first: boolean};

const at = (caps: Cap[], i: number) => (caps[Math.min(i, caps.length - 1)] ?? {at: 0}).at;

// ------------------------------------------------------------------ hook: angka/klaim besar, opsional dicoret lalu diganti
export const Hook: React.FC<TplProps> = ({d, caps, t, fps, accent, first}) => {
  const k = first ? 0.85 + 0.15 * springAt(t, 0, fps) : springAt(t, 0.05, fps);
  const has2 = !!d.big2; const t2 = at(caps, 1);
  const s = has2 ? prog(t, t2, t2 + 0.35) : 0; const k2 = has2 ? springAt(t, t2 + 0.15, fps, {damping: 11}) : 0;
  const y1 = has2 ? 560 - 120 * prog(t, t2, t2 + 0.5) : 600;
  return (
    <>
      {d.kicker && <Kicker y={y1 - 150} text={d.kicker} opacity={first ? 1 : Math.min(1, k)} />}
      <Big y={y1} text={d.big} max={220} color={has2 ? C.text : accent} glow={!has2} scale={first ? k : Math.max(0.01, k)}
        opacity={1 - 0.45 * s} strike={d.strike ? s : 0} />
      {has2 && d.kicker2 && <Kicker y={620} text={d.kicker2} color={accent} opacity={Math.min(1, k2 * 1.5)} />}
      {has2 && <Big y={780} text={d.big2} max={230} color={accent} glow scale={Math.max(0.01, k2)} opacity={Math.min(1, k2 * 1.5)} />}
      {d.sub && <Para y={has2 ? 920 : 790} text={d.sub} size={44} color={C.sub} weight={700} opacity={prog(t, at(caps, has2 ? 2 : 1) - 0.1, at(caps, has2 ? 2 : 1) + 0.3)} />}
    </>
  );
};

// ------------------------------------------------------------------ angka: hitung naik ke satu angka, opsional batang komposisi
export const Angka: React.FC<TplProps> = ({d, caps, t, fps, accent}) => {
  const c0 = caps[0] ?? {at: 0, sp: 1};
  const p = prog(t, c0.at, c0.at + 1.1); // hitung naik cepat (1,1 dtk) supaya angka akhir terlihat saat diucapkan
  const v = (d.dari ?? 0) + ((d.nilai ?? 0) - (d.dari ?? 0)) * p;
  const txt = p >= 1 ? d.teks : fmtAngka(v, d.fmt ?? 'num', p >= 1 ? d.dec ?? 0 : 0);
  const k = springAt(t, c0.at, fps);
  const parts: any[] = d.bagian ?? []; const tb = at(caps, 1); const tot = parts.reduce((a, b) => a + b.nilai, 0) || 1;
  let x = Z.x0 + (VW - MAXW) / 2;
  return (
    <>
      {d.label && <Kicker y={370} text={d.label} opacity={Math.min(1, k * 1.5)} />}
      {/* lebar angka dikunci ke teks akhir supaya ukuran huruf tidak berubah saat menghitung */}
      <Big y={510} text={txt} max={180} size={fit(d.teks, MAXW, 180)} color={accent} glow scale={0.9 + 0.1 * k} opacity={prog(t, c0.at - 0.1, c0.at + 0.15)} />
      {d.sub && <Para y={610} text={d.sub} size={42} color={C.sub} weight={700} opacity={prog(t, c0.at + 0.4, c0.at + 0.8)} />}
      {parts.length > 0 && parts.map((b, i) => {
        const w = (MAXW * b.nilai) / tot; const g = prog(t, tb + i * 0.35, tb + i * 0.35 + 0.6); const x0 = x; x += w;
        const col = warna(b.warna);
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: x0, top: 800, width: Math.max(0, w * g - (i < parts.length - 1 ? 6 : 0)), height: 76, background: col,
              borderRadius: 12}} />
            <div style={{position: 'absolute', left: x0, width: Math.max(w, 200), top: 900, fontFamily: FONT, opacity: g, textAlign: i === parts.length - 1 && i > 0 ? 'right' : 'left',
              transform: i === parts.length - 1 && i > 0 ? `translateX(${w - Math.max(w, 200)}px)` : undefined}}>
              <div style={{fontSize: 30, fontWeight: 700, color: C.sub}}>{b.label}</div>
              <div style={{fontSize: 40, fontWeight: 900, color: col}}>{b.teks}</div>
            </div>
          </React.Fragment>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ banding: batang horizontal per baris
export const Banding: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const rows: any[] = d.rows ?? []; const n = rows.length;
  const max = Math.max(...rows.map((r) => r.nilai), 1);
  const h = Math.min(140, 640 / Math.max(1, n)); const y0 = d.judul ? 380 : 330;
  const lw = 270, bx = Z.x0 + lw + 20, bw = Z.x1 - bx;
  return (
    <>
      {d.judul && <Kicker y={300} text={d.judul} />}
      {rows.map((r, i) => {
        const ta = revealAt(caps, i, n); const k = springAt(t, ta, fps); const g = prog(t, ta + 0.1, ta + 0.8);
        if (t < ta - 0.05) return null;
        const col = warna(r.warna); const y = y0 + i * h; const bh = Math.min(84, h - 30);
        const w = Math.max(8, (bw * r.nilai) / max) * g; const inside = w > bw * 0.55;
        return (
          <div key={i} style={{position: 'absolute', left: 0, top: y, width: 1080, height: h, opacity: Math.min(1, k * 1.5),
            transform: `translateX(${(1 - k) * -40}px)`}}>
            <div style={{position: 'absolute', left: Z.x0, top: (h - bh) / 2, width: lw, height: bh, borderRadius: 12, background: r.sorot ? `${col}33` : C.card,
              border: `2px solid ${r.sorot ? col : C.cardBorder}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT,
              fontSize: fit(r.label, lw - 24, 40, 28, 0.58), fontWeight: 800, color: C.text, boxSizing: 'border-box'}}>{r.label}</div>
            <div style={{position: 'absolute', left: bx, top: (h - bh) / 2 + 8, width: w, height: bh - 16, borderRadius: 10, background: col}} />
            <div style={{position: 'absolute', left: inside ? bx + w - 16 : bx + w + 14, top: (h - bh) / 2, height: bh, display: 'flex', alignItems: 'center',
              transform: inside ? 'translateX(-100%)' : undefined, fontFamily: FONT, fontSize: 40, fontWeight: 900, color: inside ? '#07130E' : col,
              opacity: prog(t, ta + 0.5, ta + 0.8), whiteSpace: 'nowrap'}}>{r.teks}</div>
          </div>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ daftar: checklist, baris muncul bertahap (tanpa placeholder)
export const Daftar: React.FC<TplProps> = ({d, caps, t, fps, accent}) => {
  const items: any[] = d.items ?? []; const n = items.length;
  const h = Math.min(108, 700 / Math.max(1, n)); const y0 = d.judul ? 360 : 300;
  return (
    <>
      {d.judul && <Kicker y={290} text={d.judul} />}
      {items.map((it, i) => {
        const ta = revealAt(caps, i, n); if (t < ta - 0.05) return null;
        const k = springAt(t, ta, fps); const next = i + 1 < n ? revealAt(caps, i + 1, n) : 1e9;
        const done = prog(t, next, next + 0.3); const aktif = t >= ta && t < next;
        const y = y0 + i * h; const bh = h - 14;
        return (
          <div key={i} style={{position: 'absolute', left: Z.x0, top: y, width: VW, height: bh, borderRadius: 14, boxSizing: 'border-box',
            background: aktif ? `${accent}22` : C.card, border: `2px solid ${aktif ? accent : C.cardBorder}`, display: 'flex', alignItems: 'center',
            gap: 22, padding: '0 24px', fontFamily: FONT, opacity: Math.min(1, k * 1.5), transform: `translateY(${(1 - k) * 24}px)`}}>
            <div style={{width: 54, height: 54, borderRadius: 27, flexShrink: 0, background: done > 0 ? accent : 'transparent',
              border: `3px solid ${accent}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#07130E', fontSize: 30, fontWeight: 900}}>
              {done > 0.5 ? '✓' : <span style={{color: accent}}>{i + 1}</span>}
            </div>
            <div style={{flex: 1, minWidth: 0}}>
              <div style={{fontSize: fit(it.t, VW - 140, 42, 30, 0.56), fontWeight: 800, color: C.text, whiteSpace: 'nowrap'}}>{it.t}</div>
              {it.s && bh > 80 && <div style={{fontSize: 28, fontWeight: 600, color: C.sub, whiteSpace: 'nowrap', overflow: 'hidden'}}>{it.s}</div>}
            </div>
          </div>
        );
      })}
    </>
  );
};

// ------------------------------------------------------------------ mitos lawan fakta
export const Mitos: React.FC<TplProps> = ({d, caps, t, fps}) => {
  const ta = at(caps, 0), tb = at(caps, Math.max(1, caps.length - 1));
  const k1 = springAt(t, ta, fps), k2 = springAt(t, tb, fps); const x = prog(t, tb, tb + 0.4);
  const card = (y: number, h: number, col: string, label: string, text: string, k: number, dim: number) => (
    <div style={{position: 'absolute', left: Z.x0, top: y, width: VW, height: h, borderRadius: 18, boxSizing: 'border-box', padding: '64px 36px 24px',
      background: `${col}14`, border: `3px solid ${col}`, opacity: Math.min(1, k * 1.5) * (1 - 0.45 * dim), transform: `scale(${0.92 + 0.08 * k})`,
      fontFamily: FONT, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
      <div style={{position: 'absolute', left: 28, top: 18, fontSize: 30, fontWeight: 900, letterSpacing: 4, color: col}}>{label}</div>
      <div style={{fontSize: Math.max(36, Math.min(52, Math.floor((VW - 72) * 3 / Math.max(1, text.length * 0.56)))), fontWeight: 800, color: C.text, lineHeight: 1.18}}>{text}</div>
    </div>
  );
  return (
    <>
      {card(300, 320, C.merah, 'MITOS', d.mitos, k1, x)}
      {x > 0 && <Stamp x={CX + 300} y={330} k={x} color={C.merah} rot={10}>SALAH</Stamp>}
      {t >= tb - 0.05 && card(680, 330, C.hijau, 'FAKTA', d.fakta, k2, 0)}
    </>
  );
};

// ------------------------------------------------------------------ cta: pertanyaan + kolom komentar mengetik
export const Cta: React.FC<TplProps> = ({d, caps, t, fps, accent}) => {
  const ta = at(caps, 0); const k = springAt(t, ta, fps); const kb = springAt(t, ta + 0.3, fps);
  const msg: string = d.ketik ?? ''; const tt = ta + 0.6;
  const nch = Math.floor(interpolate(t, [tt, tt + 1.2], [0, msg.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const cursor = Math.floor(t * 2.5) % 2 === 0;
  return (
    <>
      <Para y={360} text={d.tanya} size={76} weight={900} opacity={Math.min(1, k * 1.5)} />
      <div style={{position: 'absolute', left: CX - 400, top: 720, width: 800, height: 124, borderRadius: 62, background: '#141B26',
        border: '2px solid rgba(255,255,255,0.14)', display: 'flex', alignItems: 'center', gap: 24, padding: '0 32px', boxSizing: 'border-box',
        transform: `scale(${0.6 + 0.4 * kb})`, opacity: Math.min(1, kb * 1.4), fontFamily: FONT}}>
        <div style={{width: 66, height: 66, borderRadius: 33, background: accent, flexShrink: 0}} />
        <div style={{flex: 1, color: C.text, fontSize: 40, fontWeight: 700, whiteSpace: 'nowrap', overflow: 'hidden'}}>
          {msg.slice(0, nch)}<span style={{color: accent, opacity: cursor ? 1 : 0}}>|</span>
        </div>
        <div style={{color: accent, fontSize: 32, fontWeight: 800}}>Kirim</div>
      </div>
    </>
  );
};

export const TPL: Record<string, React.FC<TplProps>> = {hook: Hook, angka: Angka, banding: Banding, daftar: Daftar, mitos: Mitos, cta: Cta};
