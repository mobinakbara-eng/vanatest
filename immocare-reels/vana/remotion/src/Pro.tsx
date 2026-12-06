import React from 'react';
import {AbsoluteFill, Sequence, staticFile, useCurrentFrame, interpolate, Easing, spring, useVideoConfig} from 'remotion';
const INK = '#17202e', TEAL = '#065d53', NAVY = '#063c5d', CREAM = '#f7f6f2', LT = '#9fc7bf';
const css = `@font-face { font-family: 'Gabarito'; src: url('${staticFile('Gabarito.ttf')}'); font-weight: 400 900; }
@font-face { font-family: 'Ibarra'; src: url('${staticFile('IbarraRealNova.ttf')}'); font-weight: 400 700; }`;
const cl = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const io = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {...cl, easing: ease});
const Grain: React.FC = () => <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, rgba(255,255,255,0.0) 0%, rgba(0,0,0,0.10) 100%)'}} />;
const Kicker: React.FC<{t: number; text: string; color?: string}> = ({t, text, color = TEAL}) => (
  <div style={{fontFamily: 'Gabarito', fontWeight: 700, fontSize: 38, letterSpacing: 6, textTransform: 'uppercase', color,
    opacity: t, transform: `translateY(${(1 - t) * 30}px)`, filter: `blur(${(1 - t) * 8}px)`}}>{text}</div>);

// 1 — Energieeffizienz: scale bars + sliding marker + counter
const Energy: React.FC = () => {
  const f = useCurrentFrame();
  const cls = ['A+', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'];
  const cols = ['#065d53', '#0b6b5f', '#1f7d6c', '#4f9483', '#8fae9c', '#c9b98a', '#c9946b', '#b9684f', '#9b4436'];
  const pos = interpolate(f, [30, 75], [7, 2], {...cl, easing: Easing.bezier(0.65, 0, 0.35, 1)});
  const pct = Math.round(interpolate(f, [30, 75], [0, 60], {...cl, easing: Easing.bezier(0.65, 0, 0.35, 1)}));
  const out = io(f, 100, 112);
  return (
    <AbsoluteFill style={{background: CREAM, alignItems: 'center', opacity: 1 - out, transform: `scale(${1 + out * 0.06})`}}>
      <div style={{position: 'absolute', top: 330}}><Kicker t={io(f, 0, 14)} text="Energieklasse" /></div>
      <div style={{position: 'absolute', top: 430, left: 140, width: 800}}>
        {cls.map((c, i) => {
          const t = io(f, 4 + i * 2.5, 20 + i * 2.5);
          const w = 300 + i * 55;
          return (<div key={c} style={{height: 84, marginBottom: 14, width: w * t, background: cols[i], borderRadius: '10px 42px 42px 10px',
            display: 'flex', alignItems: 'center', paddingLeft: 26, overflow: 'hidden', opacity: Math.abs(i - pos) < 0.5 ? 1 : 0.9}}>
            <span style={{fontFamily: 'Gabarito', fontWeight: 800, fontSize: 44, color: CREAM, opacity: t}}>{c}</span></div>);
        })}
        <div style={{position: 'absolute', left: 300 + pos * 55 + 40, top: pos * 98 - 6, transition: 'none', opacity: io(f, 22, 30)}}>
          <svg width="140" height="96"><path d="M0 48 L40 6 H140 V90 H40 Z" fill={INK} /></svg>
          <div style={{position: 'absolute', left: 50, top: 14, fontFamily: 'Gabarito', fontWeight: 800, fontSize: 52, color: CREAM}}>{cls[Math.round(pos)]}</div>
        </div>
      </div>
      <div style={{position: 'absolute', top: 1420, display: 'flex', alignItems: 'baseline', gap: 18, opacity: io(f, 28, 40)}}>
        <span style={{fontFamily: 'Ibarra', fontWeight: 700, fontSize: 210, color: INK, letterSpacing: -6}}>−{pct}%</span>
      </div>
      <div style={{position: 'absolute', top: 1680, fontFamily: 'Gabarito', fontWeight: 600, fontSize: 52, color: INK, opacity: io(f, 50, 62)}}>Heizkosten nach Sanierung</div>
      <Grain />
    </AbsoluteFill>);
};

// 2 — Odometer price + line chart drawing with glowing dot
const Digit: React.FC<{v: number}> = ({v}) => (
  <span style={{display: 'inline-block', height: 300, overflow: 'hidden', verticalAlign: 'top'}}>
    <span style={{display: 'block', transform: `translateY(${-v * 300}px)`}}>
      {Array.from({length: 10}, (_, i) => <span key={i} style={{display: 'block', height: 300, lineHeight: '300px'}}>{i}</span>)}
    </span></span>);
const Price: React.FC = () => {
  const f = useCurrentFrame();
  const v = interpolate(f, [12, 62], [25, 65], {...cl, easing: Easing.bezier(0.33, 0, 0.1, 1)});
  const ones = v % 10, tens = Math.floor(v / 10) + Math.max(0, ones - 9);
  const draw = io(f, 8, 70);
  const pts = [[0, 330], [180, 300], [360, 240], [540, 170], [760, 40]];
  const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
  const len = 1000;
  const k = Math.min(pts.length - 2, Math.floor(draw * (pts.length - 1)));
  const lt = draw * (pts.length - 1) - k;
  const dot = [pts[k][0] + (pts[k + 1][0] - pts[k][0]) * lt, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * lt];
  const out = io(f, 100, 112);
  return (
    <AbsoluteFill style={{background: INK, alignItems: 'center', opacity: 1 - out}}>
      <div style={{position: 'absolute', top: 330}}><Kicker t={io(f, 0, 14)} text="CO₂-Preis 2026" color={LT} /></div>
      <svg style={{position: 'absolute', top: 520, left: 160}} width="800" height="380" viewBox="-10 0 800 380">
        {[80, 180, 280].map(y => <line key={y} x1="0" x2="780" y1={y} y2={y} stroke="rgba(247,246,242,0.08)" strokeWidth="2" />)}
        <path d={d} fill="none" stroke={LT} strokeWidth="10" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} pathLength={len} />
        <circle cx={dot[0]} cy={dot[1]} r={34 + 6 * Math.sin(f / 4)} fill={LT} opacity={0.18} />
        <circle cx={dot[0]} cy={dot[1]} r="16" fill={CREAM} />
      </svg>
      <div style={{position: 'absolute', top: 1000, fontFamily: 'Ibarra', fontWeight: 700, fontSize: 300, color: CREAM, display: 'flex', letterSpacing: -10,
        opacity: io(f, 6, 16), transform: `scale(${1.15 - 0.15 * io(f, 6, 24)})`}}>
        <Digit v={tens} /><Digit v={ones} /><span style={{marginLeft: 30, lineHeight: '300px'}}>€</span>
      </div>
      <div style={{position: 'absolute', top: 1330, overflow: 'hidden'}}>
        <div style={{position: 'relative', padding: '10px 34px', transform: 'rotate(-2deg)'}}>
          <div style={{position: 'absolute', inset: 0, background: TEAL, clipPath: `inset(0 ${100 - 100 * io(f, 60, 74)}% 0 0)`, borderRadius: 8}} />
          <span style={{position: 'relative', fontFamily: 'Gabarito', fontWeight: 800, fontSize: 64, color: CREAM}}>pro Tonne CO₂</span>
        </div></div>
      <Grain />
    </AbsoluteFill>);
};

// 3 — House line drawing that lights up
const House: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const draw = io(f, 4, 50);
  const L = 1000;
  const p = (dl: number) => ({fill: 'none', stroke: INK, strokeWidth: 12, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const,
    pathLength: L, strokeDasharray: L, strokeDashoffset: L * (1 - interpolate(draw, [dl, Math.min(1, dl + 0.55)], [0, 1], cl))});
  const win = (i: number) => spring({frame: f - 52 - i * 5, fps, config: {damping: 14, mass: 0.6}});
  const glow = io(f, 52, 80);
  return (
    <AbsoluteFill style={{background: CREAM, alignItems: 'center'}}>
      <div style={{position: 'absolute', top: 330}}><Kicker t={io(f, 0, 14)} text="Erst sanieren" /></div>
      <div style={{position: 'absolute', top: 560, width: 700, height: 700, borderRadius: 350,
        background: `radial-gradient(circle, rgba(6,93,83,${0.22 * glow}) 0%, rgba(6,93,83,0) 65%)`}} />
      <svg style={{position: 'absolute', top: 520}} width="760" height="760" viewBox="0 0 760 760">
        <path d="M80 360 L380 110 L680 360" {...p(0)} />
        <path d="M140 320 V660 H620 V320" {...p(0.15)} />
        <path d="M330 660 V500 H430 V660" {...p(0.35)} />
        <path d="M520 190 V120 H580 V240" {...p(0.25)} />
        {[[200, 400], [470, 400]].map(([x, y], i) => (
          <g key={i}>
            <rect x={x} y={y} width="90" height="90" rx="10" fill={TEAL} opacity={win(i)} transform={`translate(${x + 45} ${y + 45}) scale(${win(i)}) translate(${-x - 45} ${-y - 45})`} />
            <rect x={x} y={y} width="90" height="90" rx="10" {...p(0.4)} />
          </g>))}
      </svg>
      <div style={{position: 'absolute', top: 1330, fontFamily: 'Ibarra', fontWeight: 700, fontSize: 150, color: INK, letterSpacing: -4,
        opacity: io(f, 56, 70), transform: `translateY(${(1 - io(f, 56, 74)) * 40}px)`}}>dann heizen.</div>
      <div style={{position: 'absolute', top: 1560, fontFamily: 'Gabarito', fontWeight: 600, fontSize: 48, color: TEAL, opacity: io(f, 70, 82)}}>VANA rechnet beide Optionen</div>
      <Grain />
    </AbsoluteFill>);
};

export const Pro: React.FC = () => (
  <AbsoluteFill style={{background: INK}}>
    <style>{css}</style>
    <Sequence durationInFrames={112}><Energy /></Sequence>
    <Sequence from={112} durationInFrames={112}><Price /></Sequence>
    <Sequence from={224} durationInFrames={110}><House /></Sequence>
  </AbsoluteFill>);
