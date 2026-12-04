import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import caps from '../public/caps.json';
import data from '../public/data.json';

// v10: screen-space kinetic captions (word by word, smooth ease-out, blur in/out) + the two full-screen number scenes
const INK = '#17202e', TEAL = '#065d53', DBLUE = '#063c5d', CREAM = '#f7f6f2';
const W = 1080;
const fontCss = `
@font-face { font-family: 'Gabarito'; src: url('${staticFile('Gabarito.ttf')}'); font-weight: 400 900; }
@font-face { font-family: 'Emo'; src: url('${staticFile('NotoColorEmoji.ttf')}'); }
@font-face { font-family: 'Ibarra'; src: url('${staticFile('IbarraRealNova.ttf')}'); font-weight: 400 700; }`;
const clamp = (v: number) => Math.min(Math.max(v, 0), 1);
const eo = (p: number) => 1 - Math.pow(1 - clamp(p), 3);           // smooth ease-out, no bounce
const eio = (p: number) => { const x = clamp(p); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const useT = () => { const f = useCurrentFrame(); const {fps} = useVideoConfig(); return f / fps; };
const SH = '0 2px 4px rgba(0,0,0,0.55), 0 8px 28px rgba(0,0,0,0.45)';

const Word: React.FC<{w: any; t: number; q: number}> = ({w, t, q}) => {
  const p = eo((t - w.t + 0.04) / 0.26);
  if (p <= 0) return <span style={{display: 'inline-block', opacity: 0}}>{w.w}</span>;
  const base: React.CSSProperties = {display: 'inline-block', opacity: p, transform: `translateX(${34 * (1 - p)}px) scale(${1.12 - 0.12 * p})`,
    filter: `blur(${12 * (1 - p)}px)`, whiteSpace: 'nowrap'};
  if (!w.key) return <span style={{...base, fontFamily: 'Gabarito', fontWeight: 600, fontSize: 74, color: '#fff', textShadow: SH, margin: '0 10px'}}>{w.w}</span>;
  const k = eo((t - w.t + 0.02) / 0.3), bw = eio((t - w.t + 0.1) / 0.26);
  const keyBase: React.CSSProperties = {...base, transform: `translateY(${26 * (1 - k)}px) scale(${1.22 - 0.22 * k})`, filter: `blur(${16 * (1 - k)}px)`, opacity: k};
  if (w.kind === 'serif') {
    const sh = ((t - w.t) * 70) % 300;
    return <span style={{...keyBase, fontFamily: 'Ibarra', fontWeight: 700, fontSize: Math.min(200, 1500 / Math.max(w.w.length, 3)), lineHeight: 1.02, letterSpacing: -3,
      backgroundImage: `linear-gradient(100deg, #ffffff 0%, #ffffff ${sh - 40}%, #bfe6dc ${sh - 10}%, #ffffff ${sh + 20}%, #ffffff 100%)`, backgroundSize: '300% 100%',
      WebkitBackgroundClip: 'text', color: 'transparent', filter: `blur(${16 * (1 - k)}px) drop-shadow(0 6px 10px rgba(0,0,0,0.45)) drop-shadow(0 0 ${30 * (1 - eo((t - w.t) / 0.8)) + 8}px rgba(11,138,121,0.9))`}}>{w.w}</span>;
  }
  const glow = w.kind === 'glow';
  const bg = glow ? DBLUE : TEAL;
  return (
    <span style={{...keyBase, position: 'relative', margin: '6px 0', padding: '4px 26px 10px'}}>
      <span style={{position: 'absolute', inset: 0, borderRadius: 16, background: glow ? `linear-gradient(180deg,#0b5e8f,${DBLUE})` : `linear-gradient(180deg,#0b8a79,${TEAL})`,
        transform: `scaleX(${bw})`, transformOrigin: 'left center',
        boxShadow: glow ? `0 0 ${36 + 10 * Math.sin(6 * t)}px rgba(80,170,255,0.75), inset 0 0 0 2px rgba(160,215,255,0.6)` : '0 12px 34px rgba(0,0,0,0.35)'}} />
      <span style={{position: 'relative', fontFamily: 'Gabarito', fontWeight: 900, fontSize: Math.min(132, 1380 / Math.max(w.w.length, 3)), color: CREAM, letterSpacing: -1.5,
        textShadow: glow ? '0 0 18px rgba(170,220,255,0.8)' : 'none'}}>{w.w}</span>
    </span>);
};

const Line: React.FC<{ln: any}> = ({ln}) => {
  const t = useT();
  if (t < ln.t0 - 0.05 || t > ln.t1 + 0.16) return null;
  const q = eo((t - ln.t1 + 0.02) / 0.16);                               // exit: blur up and away
  const ki = ln.words.findIndex((w: any) => w.key);
  const rows: any[][] = ki < 0 ? [ln.words] : [ln.words.slice(0, ki), [ln.words[ki]], ln.words.slice(ki + 1)].filter(r => r.length);
  const al = ln.align === 'left' ? 'flex-start' : ln.align === 'right' ? 'flex-end' : 'center';
  const push = 1 + 0.025 * Math.max(t - ln.t0, 0);
  const lastT = ln.words[ln.words.length - 1].t, sp = eio((t - lastT - 0.1) / 0.5);
  return (
    <div style={{position: 'absolute', left: 80, right: 80, top: ln.y, display: 'flex', flexDirection: 'column', alignItems: al, gap: 0,
      transform: `translateY(${-30 * q}px) scale(${push + 0.06 * q})`, transformOrigin: `${al === 'center' ? 50 : al === 'flex-start' ? 0 : 100}% 0%`,
      opacity: 1 - q, filter: q > 0 ? `blur(${14 * q}px)` : undefined}}>
      {rows.map((r, i) => <div key={i} style={{display: 'flex', alignItems: 'baseline', lineHeight: 1.05}}>{r.map((w, j) => <Word key={j} w={w} t={t} q={q} />)}</div>)}
      {ln.streak && sp > 0 && sp < 1 && <div style={{position: 'relative', height: 6, width: 560, marginTop: 8}}>
        <div style={{position: 'absolute', left: 0, top: 0, height: 4, width: 560 * sp, background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.95))',
          boxShadow: '0 0 16px rgba(255,255,255,0.9)', opacity: 1 - eo((sp - 0.6) / 0.4), borderRadius: 3}} />
      </div>}
    </div>);
};

// ---------------------------------------------------------------- full-screen number scenes (cream, sweeping teal ribbon, wavy badge)
const In: React.FC<{t0: number; t1: number; y: number; children: React.ReactNode; from?: number}> = ({t0, t1, y, children, from = 30}) => {
  const t = useT();
  if (t < t0 - 0.02 || t > t1 + 0.2) return null;
  const p = eo((t - t0) / 0.3), q = eo((t - t1) / 0.2);
  return <div style={{position: 'absolute', left: 0, width: W, top: y, display: 'flex', justifyContent: 'center',
    transform: `translateY(${from * (1 - p) - 60 * q}px) scale(${(1.1 - 0.1 * p) * (1 + 0.02 * Math.max(t - t0, 0))})`, opacity: p * (1 - q), filter: `blur(${14 * (1 - p) + 16 * q}px)`, whiteSpace: 'nowrap'}}>{children}</div>;
};
const Ribbon: React.FC<{t0: number; t1: number; d: string}> = ({t0, t1, d}) => {
  const t = useT();
  if (t < t0 || t > t1 + 0.3) return null;
  const p = eio((t - t0) / 0.7), q = eio((t - t1) / 0.3);
  return <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}} viewBox="0 0 1080 1920" fill="none">
    <path d={d} stroke="rgba(6,60,93,0.25)" strokeWidth={26} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p + q} transform="translate(8,14)" style={{filter: 'blur(6px)'}} />
    <path d={d} stroke={TEAL} strokeWidth={18} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p + q} />
    <path d={d} stroke="#0b8a79" strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p + q} transform="translate(-3,-4)" />
  </svg>;
};
const Badge: React.FC<{t0: number; t1: number; cy: number}> = ({t0, t1, cy}) => {
  const t = useT();
  if (t < t0 || t > t1 + 0.25) return null;
  const p = eio((t - t0) / 0.7), q = eo((t - t1) / 0.25);
  const n = 18, R = 300, pts: string[] = [];
  for (let i = 0; i <= 360; i++) { const a = (i / 360) * 2 * Math.PI, r = R + 16 * Math.sin(n * a); pts.push(`${540 + r * Math.cos(a)},${cy + r * Math.sin(a)}`); }
  return <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: 1 - q, transform: `rotate(${8 * (t - t0)}deg)`, transformOrigin: `540px ${cy}px`}} viewBox="0 0 1080 1920" fill="none">
    <polyline points={pts.join(' ')} stroke={TEAL} strokeWidth={7} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} style={{filter: 'drop-shadow(0 0 12px rgba(11,138,121,0.55))'}} />
  </svg>;
};
const BIG = (s: number, c = INK): React.CSSProperties => ({fontFamily: 'Gabarito', fontWeight: 900, fontSize: s, color: c, letterSpacing: -2, lineHeight: 1});
const SMALL: React.CSSProperties = {fontFamily: 'Gabarito', fontWeight: 600, fontSize: 64, color: INK};

const Fs: React.FC = () => {
  const t = useT();
  const [bank, kfw] = data.fs as any[];
  if (t < bank.a || t >= kfw.b + 0.05) return null;
  const v = 4 * eo((t - bank.a - 0.1) / 0.5);
  const rate = t < bank.tg ? v.toFixed(1).replace('.', ',') + ' %' : '4–4,5 %';
  const n = Math.round(150000 * eo((t - kfw.tb + 0.05) / 0.55)).toLocaleString('de-DE');
  return <>
    <Ribbon t0={bank.a} t1={kfw.b - 0.3} d="M -60 560 C 220 320, 520 860, 760 560 S 1000 220, 1160 360" />
    <In t0={bank.a + 0.04} t1={bank.b - 0.15} y={760}><div style={{...SMALL, fontWeight: 800, color: '#fff', background: INK, padding: '14px 40px', borderRadius: 999, fontSize: 54, letterSpacing: 2}}>BANKKREDIT</div></In>
    <In t0={bank.a + 0.1} t1={bank.b - 0.15} y={890}><div style={BIG(250, TEAL)}>{rate}</div></In>
    <In t0={bank.tg - 0.05} t1={bank.b - 0.15} y={1170}><div style={SMALL}>Zinsen pro Jahr</div></In>
    <Badge t0={kfw.a + 0.05} t1={kfw.b - 0.2} cy={1060} />
    <In t0={kfw.a + 0.15} t1={kfw.tb - 0.1} y={930} from={60}><div style={BIG(190, DBLUE)}>KfW 261</div></In>
    <In t0={kfw.a + 0.3} t1={kfw.tb - 0.1} y={1140}><div style={SMALL}>Förderkredit</div></In>
    <In t0={kfw.tb - 0.05} t1={kfw.b - 0.2} y={900}><div style={{...SMALL, fontSize: 58}}>bis zu</div></In>
    <In t0={kfw.tb} t1={kfw.b - 0.2} y={990}><div style={BIG(158, TEAL)}>{n} €</div></In>
    <In t0={kfw.tw - 0.08} t1={kfw.b - 0.2} y={1170}><div style={{...SMALL, color: '#fff', background: TEAL, padding: '10px 34px', borderRadius: 14}}>pro Wohnung</div></In>
  </>;
};

export const Caps: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'transparent'}}>
    <style>{fontCss}</style>
    {(caps.lines as any[]).map((ln, i) => <Line key={i} ln={ln} />)}
    <Fs />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- emojis that pop up behind him on their word (composited under the person)
const Emo: React.FC<{m: any}> = ({m}) => {
  const t = useT();
  const u = t - m.t, D = 1.05;
  if (u < -0.02 || u > D + 0.16) return null;
  // squash & stretch pop: fast scale-up with overshoot, settles in ~0.35 s, gentle float + tilt, quick blur-out upward
  const p = clamp(u / 0.16);
  const sc = u < 0.16 ? 1.15 * eo(p) : 1 + 0.15 * Math.exp(-(u - 0.16) * 10) * Math.cos((u - 0.16) * 24);
  const sq = u < 0.3 ? 0.12 * Math.sin(u / 0.3 * Math.PI * 2) * (1 - u / 0.3) : 0;
  const q = eo((u - D) / 0.16);
  const x = 540 + m.side * 330, y = 430 - 30 * u - 140 * q;
  const g = eo(u / 0.25) * (1 - q);
  return <>
    <div style={{position: 'absolute', left: x - 190, top: y - 190, width: 380, height: 380, borderRadius: 190, opacity: 0.55 * g,
      background: 'radial-gradient(circle, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0.5) 40%, rgba(255,255,255,0) 70%)'}} />
    <Img src={staticFile('emoji/' + m.img)} style={{position: 'absolute', left: x - 140, top: y - 140, width: 280, height: 280, opacity: clamp(u / 0.05) * (1 - q),
      transform: `rotate(${m.side * (-18 * (1 - eo(u / 0.3)) + 5 * Math.sin(4.5 * u))}deg) scale(${Math.max(sc, 0) * (1 + sq) * (1 - 0.45 * q)}, ${Math.max(sc, 0) * (1 - sq) * (1 - 0.45 * q)})`,
      filter: `blur(${7 * (1 - clamp(u / 0.12)) + 14 * q}px) drop-shadow(0 22px 26px rgba(23,32,46,0.28))`}} />
  </>;
};
export const Emoji: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'transparent'}}>
    <style>{fontCss}</style>
    {((caps as any).emoji as any[]).map((m, i) => <Emo key={i} m={m} />)}
  </AbsoluteFill>
);
