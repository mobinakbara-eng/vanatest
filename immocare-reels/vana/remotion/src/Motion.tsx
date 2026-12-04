import React from 'react';
import {AbsoluteFill, Img, spring, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import data from '../public/data.json';
import {ICONS} from './icons';

// VANA brand
const INK = '#17202e', TEAL = '#065d53', DBLUE = '#063c5d', MUTED = '#6e7680', CREAM = '#f7f6f2', RED = '#c8463c';
const W = 1080, HEAD_Y = 545;

const fontCss = `
@font-face { font-family: 'Gabarito'; src: url('${staticFile('Gabarito.ttf')}'); font-weight: 400 900; }
@font-face { font-family: 'Ibarra'; src: url('${staticFile('IbarraRealNova.ttf')}'); font-weight: 400 700; }`;

type Layer = 'back' | 'front';
const clamp = (v: number) => Math.min(Math.max(v, 0), 1);
const easeOut = (p: number) => 1 - Math.pow(1 - clamp(p), 3);
const smooth = (u: number) => { const p = clamp(u); return p * p * (3 - 2 * p); };

// ---------------------------------------------------------------- primitives
const useT = () => { const f = useCurrentFrame(); const {fps} = useVideoConfig(); return {t: f / fps, f, fps}; };

/** life of a moment: fly-in (spring) at t0, whip-out at t1 */
const useLife = (t0: number, t1: number) => {
  const {t, fps} = useT();
  if (t < t0 || t > t1 + OUT) return null;
  const pin = spring({frame: Math.round((t - t0) * fps), fps, config: {damping: 12, mass: 0.5, stiffness: 170}});
  const pout = clamp((t - t1) / OUT);
  return {pin, pout, u: t - t0, t, t0, t1};
};
const OUT = 0.22;
const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const Icon: React.FC<{name: string; size: number; p: number; color?: string; width?: number; style?: React.CSSProperties}> = ({name, size, p, color = TEAL, width = 1.6, style}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" style={style}>
    {ICONS[name].map(([tag, attrs]: [string, any], i: number) =>
      React.createElement(tag, {...attrs, key: i, pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - clamp(p * 1.15 - i * 0.04)}))}
  </svg>
);

/** where a flying element is at time t: in from the nearest edge on an arc, drifting while it stays, whipped out the same way */
const pose = (t: number, t0: number, t1: number, x: number, y: number, tilt: number, seed: number) => {
  const fps = 30, dir = x < 400 ? -1 : x > 680 ? 1 : 0, dirY = y < 960 ? -1 : 1;
  const u = t - t0;
  const pin = u <= 0 ? 0 : spring({frame: u * fps, fps, config: {damping: 12, mass: 0.5, stiffness: 170}});
  const q = Math.pow(clamp((t - t1) / OUT), 2.2);
  const k = 1 - pin;
  let dx = dir ? dir * 820 * k : 0, dy = dir ? -160 * Math.sin(Math.PI * Math.min(k, 1)) + 60 * k : dirY * 760 * k;
  let rot = (dir || (seed > 0.5 ? 1 : -1)) * 38 * k + tilt * 0.6 + 3.2 * Math.sin(2.1 * u + seed * 6);
  const hold = Math.max(u, 0);
  dx += -(dir || (seed - 0.5)) * 26 * hold; dy += -20 * hold + 8 * Math.sin(2.6 * u + seed * 5);
  let sc = (0.72 + 0.28 * pin) * (1 + 0.035 * hold);
  if (dir) dx += dir * 980 * q; else dy += dirY * 980 * q;
  rot += (dir || 1) * 28 * q; sc *= 1 - 0.15 * q;
  return {dx, dy, rot, sc, op: clamp(u / 0.05) * (1 - q * q)};
};

const Pop: React.FC<{x: number; y: number; life: any; children: React.ReactNode; tilt?: number; bob?: number; burst?: boolean}> = ({x, y, life, children, tilt = 0, burst = true}) => {
  if (!life) return null;
  const {t, t0, t1, u} = life;
  const seed = hash(t0);
  const at = (tt: number) => pose(tt, t0, t1, x, y, tilt, seed);
  const p = at(t), pp = at(t - 1 / 30);
  const speed = Math.hypot(p.dx - pp.dx, p.dy - pp.dy) + 6 * Math.abs(p.rot - pp.rot);
  const blur = Math.min(16, speed / 9);
  const box = (q: any, op: number, key: string, b: number) => (
    <div key={key} style={{position: 'absolute', left: x + q.dx, top: y + q.dy, transform: `translate(-50%,-50%) rotate(${q.rot}deg) scale(${q.sc})`, opacity: q.op * op, filter: b > 0.5 ? `blur(${b}px)` : undefined}}>
      {children}
    </div>);
  const ghosts = speed > 25 ? [box(at(t - 2 / 30), 0.3, 'g2', blur + 6), box(at(t - 1 / 30), 0.45, 'g1', blur + 3)] : [];
  // landing burst: ring + pixel squares
  const bu = (u - 0.16) / 0.42;
  const fx = burst && bu > 0 && bu < 1 ? (
    <div style={{position: 'absolute', left: x + p.dx, top: y + p.dy}}>
      <div style={{position: 'absolute', left: -200, top: -200, width: 400, height: 400, borderRadius: 200, border: `${8 * (1 - bu)}px solid ${TEAL}`, opacity: 0.7 * (1 - bu),
        transform: `scale(${0.5 + 0.9 * easeOut(bu)})`}} />
      {[0, 1, 2, 3, 4, 5, 6, 7].map(i => {
        const a = 2 * Math.PI * (i / 8 + hash(t0 + i) * 0.1), r = 170 + 190 * easeOut(bu), s = 16 + 18 * hash(t0 * 3 + i);
        return <div key={i} style={{position: 'absolute', left: Math.cos(a) * r - s / 2, top: Math.sin(a) * r - s / 2, width: s, height: s, borderRadius: 4,
          background: [TEAL, DBLUE, '#0b8a79'][i % 3], opacity: (1 - bu) * ((Math.floor(t * 30) + i) % 4 ? 1 : 0.3), transform: `rotate(${45 * i + 200 * bu}deg)`}} />;
      })}
    </div>) : null;
  return <>{fx}{ghosts}{box(p, 1, 'm', blur)}</>;
};

const Card: React.FC<{children: React.ReactNode; pad?: number; style?: React.CSSProperties; dark?: string; plate?: string}> = ({children, pad = 40, style, dark, plate}) => (
  <div style={{position: 'relative'}}>
    <div style={{position: 'absolute', inset: 0, borderRadius: 44, background: plate ?? (dark ? CREAM : `linear-gradient(150deg, #0b8a79, ${TEAL})`), transform: 'translate(18px,20px) rotate(-6deg)',
      boxShadow: '0 20px 50px rgba(23,32,46,0.18)'}} />
    <div style={{position: 'relative', background: dark ? `linear-gradient(155deg, ${dark === DBLUE ? '#0a5585' : '#0b8a79'} 0%, ${dark} 100%)` : 'linear-gradient(160deg,#ffffff 0%,#f4f3ee 100%)',
      borderRadius: 44, padding: pad, border: '6px solid #fff', boxShadow: '0 30px 70px rgba(23,32,46,0.25), 0 4px 12px rgba(23,32,46,0.08)',
      display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, ...style}}>{children}</div>
  </div>
);
const Label: React.FC<{text: string; color?: string; size?: number}> = ({text, color = INK, size = 48}) => (
  <div style={{fontFamily: 'Gabarito', fontWeight: 800, fontSize: size, color, whiteSpace: 'nowrap', letterSpacing: -0.5}}>{text}</div>
);

// ---------------------------------------------------------------- keyword headlines (big word BEHIND him, small words in front)
const COLS = [INK, TEAL, DBLUE];
const Headline: React.FC<{h: any; layer: Layer}> = ({h, layer}) => {
  const {t} = useT();
  if (t < h.t0 || t > h.t1 + 0.25) return null;
  const pout = easeOut((t - h.t1) / 0.2);
  if (layer === 'front') {
    return (
      <div style={{position: 'absolute', top: h.smallY ?? 280, left: 0, width: W, display: 'flex', justifyContent: 'center', gap: 18}}>
        {h.small.map(([w, ts]: [string, number], i: number) => {
          const p = easeOut((t - ts + 0.05) / 0.16);
          return <span key={i} style={{fontFamily: 'Gabarito', fontWeight: 700, fontSize: 60, color: INK, opacity: p * (1 - pout),
            transform: `translateY(${-20 * (1 - p) - 40 * pout}px) scale(${1.25 - 0.25 * p})`, filter: `blur(${10 * (1 - p) + 14 * pout}px)`, display: 'inline-block'}}>{w}</span>;
        })}
      </div>
    );
  }
  const p = easeOut((t - h.bigT + 0.04) / 0.22);
  const hu = Math.max(t - h.bigT, 0);
  const drift = 1 + 0.022 * Math.min(hu, 2);
  const sc = (1.45 - 0.45 * p) * drift + 0.25 * pout;
  const sx = (h.n % 2 ? 1 : -1) * (18 * Math.min(hu, 2) - 14);
  const glow = 1 - easeOut(hu / 0.45);
  const common: React.CSSProperties = {position: 'absolute', left: W / 2 + sx, top: HEAD_Y - 120 * pout * pout, transform: `translate(-50%,-50%) scale(${sc}) scaleY(${1 + 0.35 * pout})`, opacity: p * (1 - pout),
    filter: `blur(${22 * (1 - p) + 30 * pout}px)${glow > 0.02 ? ` drop-shadow(0 0 ${50 * glow}px rgba(11,138,121,${0.9 * glow}))` : ''}`};
  // glitch pixels around the keyword while it lands
  const gu = (t - h.bigT + 0.05) / 0.5;
  const pix = gu > 0 && gu < 1 ? Array.from({length: 18}).map((_, i) => {
    const r1 = hash(h.n * 31 + i), r2 = hash(h.n * 17 + i * 3), s = 26 + 50 * hash(h.n + i * 7);
    const on = (Math.floor(t * 30) + i) % 3 !== 0;
    return <div key={'px' + i} style={{position: 'absolute', left: W / 2 + (r1 - 0.5) * 980 - s / 2 + (r1 - 0.5) * 120 * gu, top: HEAD_Y + (r2 - 0.5) * 300 - s / 2 - 40 * gu, width: s, height: s,
      background: [TEAL, DBLUE, '#0b8a79', '#9fd3c7'][i % 4], opacity: on ? 0.9 * (1 - gu) : 0, borderRadius: 3}} />;
  }) : null;
  if (h.kind === 'logo') return <>{pix}<Img src={staticFile('logo.png')} style={{...common, width: 900}} /></>;
  const txt: string = h.kind === 'word' && h.big.length <= 7 && h.big !== 'KfW' ? h.big.toUpperCase() : h.big;
  const caps = txt === txt.toUpperCase() && /[A-Z]/.test(txt);
  const size = Math.min(290, (caps ? 1200 : 1650) / Math.max(txt.length, 3));
  const isNum = h.kind === 'num';
  return (<>{pix}
    <div style={{...common, fontFamily: 'Ibarra', fontWeight: 700, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', letterSpacing: -4,
      ...(isNum ? {backgroundImage: `linear-gradient(180deg, #0b8a79 0%, ${TEAL} 60%, #04463e 100%)`, WebkitBackgroundClip: 'text', color: 'transparent'} : {color: COLS[h.n % 3]}),
      textShadow: isNum ? 'none' : '0 10px 40px rgba(23,32,46,0.12)'}}>{txt}</div>
  </>);
};

// small outline shapes drifting around the keyword (front)
const Deco: React.FC<{h: any}> = ({h}) => {
  const {t} = useT();
  if (t < h.t0 || t > h.t1) return null;
  const u = t - h.t0, p = easeOut(u / 0.25);
  const items = [[-440, -150, 18, 'c'], [450, -60, 14, 's'], [-400, 130, 10, 'c'], [380, 170, 9, 'c']] as const;
  return <>{items.map(([dx, dy, r, k], i) => (
    <div key={i} style={{position: 'absolute', left: W / 2 + dx * (0.85 + 0.15 * p) + 10 * Math.sin(2 * u + i) - r, top: HEAD_Y + dy - 14 * u - r, width: 2 * r, height: 2 * r,
      border: `4px solid ${k === 's' ? TEAL : INK}`, borderRadius: k === 'c' ? '50%' : 6, opacity: 0.8 * p, transform: `rotate(${k === 's' ? 40 * u : 0}deg)`}} />))}</>;
};

// ---------------------------------------------------------------- icon / stat moments
const Tile: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const dp = easeOut((life.u - 0.05) / 0.6);
  const dark = m.accent === 'blue' ? DBLUE : m.accent ? TEAL : undefined;
  const col = dark ? '#fff' : INK;
  const icon = <Icon name={m.icon} size={m.bare ? 300 : 210} p={dp} color={m.bare ? TEAL : (dark ? '#fff' : TEAL)} width={m.bare ? 1.5 : 1.7}
    style={m.glow ? {filter: `drop-shadow(0 0 ${30 * dp}px rgba(255,200,60,${0.9 * dp}))`} : undefined} />;
  const check = m.check ? (
    <div style={{position: 'absolute', right: -18, top: -18, width: 90, height: 90, borderRadius: 45, background: TEAL, display: 'flex', alignItems: 'center', justifyContent: 'center',
      transform: `scale(${spring({frame: Math.round((life.u - 0.35) * 30), fps: 30, config: {damping: 9}})})`, boxShadow: '0 10px 24px rgba(6,93,83,0.4)'}}>
      <Icon name="check" size={64} p={easeOut((life.u - 0.45) / 0.25)} color="#fff" width={3} /></div>) : null;
  return (
    <Pop x={m.x} y={m.y} life={life} tilt={m.bare ? 0 : 8}>
      {m.bare ? icon : <div style={{position: 'relative'}}><Card dark={dark}>{icon}{m.label && <Label text={m.label} color={col} />}</Card>{check}</div>}
    </Pop>
  );
};

const Houses: React.FC<{m: any}> = ({m}) => {
  const {t} = useT();
  if (t < m.t0 || t > m.t1 + 0.2) return null;
  const out = easeOut((t - m.t1) / 0.18);
  const els = [];
  for (let k = 0; k < 6; k++) {
    const side = k < 3 ? -1 : 1, j = k % 3, st = m.t0 + 0.07 * k;
    const p = easeOut((t - st) / 0.35);
    const filled = k % 3 !== 2;
    els.push(<div key={k} style={{position: 'absolute', left: W / 2 + side * 395 - 90, top: 930 + j * 205 - 90 + 4 * Math.sin(3 * t + k), opacity: clamp((t - st) / 0.1) * (1 - out),
      transform: `scale(${0.6 + 0.4 * spring({frame: Math.round((t - st) * 30), fps: 30, config: {damping: 10}})})`, filter: `blur(${12 * out}px)`}}>
      <Icon name="house" size={180} p={p} color={filled ? TEAL : MUTED} width={1.8} />
      {!filled && p > 0.8 && <div style={{position: 'absolute', left: 50, top: 150, fontFamily: 'Gabarito', fontWeight: 800, fontSize: 30, color: MUTED}}>leer</div>}
    </div>);
  }
  return <>{els}</>;
};

const Calendar: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const fill = 6 * easeOut((life.u - 0.3) / 1.1);
  return (
    <Pop x={m.x ?? 260} y={m.y ?? 480} life={life} tilt={8}>
      <Card>
        <div style={{position: 'relative', width: 210, height: 210}}>
          <Icon name="calendar" size={210} p={easeOut(life.u / 0.45)} color={INK} />
          {[0, 1, 2, 3, 4, 5].map(i => <div key={i} style={{position: 'absolute', left: 46 + (i % 3) * 42, top: 108 + Math.floor(i / 3) * 42, width: 32, height: 32, borderRadius: 8,
            background: i < 3 ? TEAL : DBLUE, transform: `scale(${clamp(fill - i)})`}} />)}
        </div>
        <Label text={m.label} />
      </Card>
    </Pop>
  );
};

const Cross: React.FC<{m: any; layer: Layer}> = ({m, layer}) => {
  const {t} = useT();
  if (layer !== 'back' || t < m.t0 || t > m.t1) return null;
  const u = (t - m.t0) / (m.t1 - m.t0), x = -180 + (W + 360) * smooth(u);
  return <div style={{position: 'absolute', left: x - 150, top: m.y - 150 + 40 * Math.sin(6 * u), filter: `blur(${7 * Math.sin(Math.PI * u)}px)`, transform: `rotate(${-12 + 24 * u}deg)`}}>
    <Icon name={m.icon} size={300} p={1} color={DBLUE} width={1.6} /></div>;
};

const Queue: React.FC<{m: any; layer: Layer}> = ({m, layer}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  if (layer === 'front') return (
    <Pop x={m.x ?? W - 240} y={m.y ?? 440} life={life} tilt={-8}>
      <Card><Icon name="house" size={210} p={easeOut(life.u / 0.4)} color={TEAL} /><Label text={m.label} /></Card>
    </Pop>);
  const u = life.u / (m.t1 - m.t0);
  return <>{[0, 1, 2, 3, 4, 5, 6].map(i => (
    <div key={i} style={{position: 'absolute', left: -170 + 150 * i + 520 * u, top: 970 - 14 * Math.abs(Math.sin(9 * life.u + i)), opacity: (1 - life.pout) * clamp(life.u / 0.2)}}>
      <Icon name="user" size={140} p={1} color={INK} width={1.8} /></div>))}</>;
};

const Calc: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const n = Math.round(300000 * easeOut((life.u - 0.3) / 0.7)).toLocaleString('de-DE');
  return (
    <Pop x={m.x ?? 540} y={m.y ?? 440} life={life} tilt={6}>
      <Card style={{flexDirection: 'row', gap: 30}}>
        <Icon name="calculator" size={190} p={easeOut(life.u / 0.5)} color={INK} />
        <div style={{fontFamily: 'Ibarra', fontWeight: 700, fontSize: 96, color: TEAL, minWidth: 440, textAlign: 'right', whiteSpace: 'nowrap'}}>{n} €</div>
      </Card>
    </Pop>
  );
};

const Energy: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const cols = ['#065d53', '#3c8c5a', '#aab446', '#dc963c', '#c8503c'], labs = ['A+', 'A', 'B', 'C', 'D'];
  const pa = easeOut((life.u - 0.55) / 0.3);
  return (
    <Pop x={m.x ?? 540} y={m.y ?? 380} life={life} tilt={5}>
      <Card style={{alignItems: 'flex-start', width: 560, gap: 6}}>
        {labs.map((l, i) => {
          const p = easeOut((life.u - 0.07 * i) / 0.35);
          return <div key={l} style={{display: 'flex', alignItems: 'center', gap: 20, height: 62}}>
            <div style={{width: (200 + 62 * i) * p, height: 54, background: cols[i], borderRadius: '6px 28px 28px 6px', color: '#fff', fontFamily: 'Gabarito', fontWeight: 900, fontSize: 38,
              display: 'flex', alignItems: 'center', paddingLeft: 18, overflow: 'hidden'}}>{p > 0.4 ? l : ''}</div>
            {i === 0 && <div style={{fontSize: 54, color: INK, opacity: pa, transform: `translateX(${40 * (1 - pa)}px)`}}>◀</div>}
          </div>;
        })}
        <Label text="Effizienzhaus" />
      </Card>
    </Pop>
  );
};

const travelX = (u: number) => {        // snap in from the right, hold beside him (left), then glide across behind him and out right
  if (u < 0.18) return 1.15 + (-0.54 - 1.15) * easeOut(u / 0.18);
  if (u < 0.7) return -0.54 + 0.08 * ((u - 0.18) / 0.52);
  return -0.46 + 1.8 * Math.pow((u - 0.7) / 0.3, 2);
};
const Card40: React.FC<{m: any; layer: Layer}> = ({m, layer}) => {
  const {t} = useT();
  if (layer !== 'back' || t < m.t0 || t > m.t1) return null;
  const u = (t - m.t0) / (m.t1 - m.t0), x = W / 2 + travelX(u) * W / 2;
  const v = Math.abs(travelX(Math.min(u + 0.02, 1)) - travelX(u)) * 400;
  const p = easeOut((t - m.t0) / 0.5);
  return (
    <div style={{position: 'absolute', left: x, top: 1000, transform: `translate(-50%,-50%) perspective(900px) rotateY(${-15 + 30 * u}deg) rotate(-4deg)`, filter: `blur(${Math.min(v, 12)}px)`}}>
      <Card>
        <div style={{fontFamily: 'Ibarra', fontWeight: 700, fontSize: 150, color: TEAL, lineHeight: 1}}>{Math.round(40 * p)} %</div>
        <Label text="Tilgungszuschuss" />
        <div style={{width: 380, height: 24, borderRadius: 12, background: '#e4e2dc'}}><div style={{width: 380 * Math.max(0.4 * p, 0.05), height: 24, borderRadius: 12, background: TEAL}} /></div>
      </Card>
    </div>
  );
};

const PillM: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  return <Pop x={m.x ?? 540} y={m.y} life={life} bob={4}><div style={{background: INK, color: '#fff', fontFamily: 'Gabarito', fontWeight: 900, fontSize: 60, padding: '22px 46px', borderRadius: 60,
    letterSpacing: 2, boxShadow: '0 20px 50px rgba(23,32,46,0.3)'}}>{m.text}</div></Pop>;
};

const Plan: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const d = easeOut(life.u / 0.7), p60 = easeOut((life.t - m.t60) / 0.25);
  const s = {pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - d} as any;
  return (
    <Pop x={m.x ?? 540} y={m.y ?? 470} life={life} tilt={5}>
      <Card>
        <svg width={520} height={400} viewBox="0 0 130 100" fill="none" stroke={INK} strokeWidth={2.2} strokeLinecap="round">
          <rect x={8} y={8} width={114} height={76} rx={2} {...s} />
          <path d="M70 8 V40 M70 54 V84 M8 52 H40 M52 52 H70" {...s} />
          <path d="M8 94 H122 M8 90 V98 M122 90 V98" stroke={TEAL} {...s} />
        </svg>
        <div style={{position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center', fontFamily: 'Ibarra', fontWeight: 700, fontSize: 130, color: TEAL,
          opacity: p60, transform: `scale(${0.6 + 0.4 * p60})`}}>60 m²</div>
      </Card>
    </Pop>
  );
};

const Coins: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const n = 1 + Math.floor(5 * easeOut(life.u / 0.9));
  return (
    <Pop x={m.x ?? 240} y={m.y ?? 540} life={life} tilt={8}>
      <Card>
        <svg width={240} height={300} viewBox="0 0 240 300">
          {Array.from({length: n}).map((_, i) => {
            const y = 260 - i * 42;
            return <g key={i}><ellipse cx={120} cy={y + 14} rx={100} ry={32} fill={DBLUE} /><ellipse cx={120} cy={y} rx={100} ry={32} fill={TEAL} stroke="#fff" strokeWidth={4} /></g>;
          })}
          <text x={120} y={260 - (n - 1) * 42 + 16} textAnchor="middle" fontFamily="Gabarito" fontWeight={900} fontSize={44} fill="#fff">€</text>
        </svg>
        <Label text={m.label} color={TEAL} />
      </Card>
    </Pop>
  );
};

const Equity: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  const f = easeOut((life.t - m.tf) / 0.8);
  return (
    <Pop x={m.x ?? W - 230} y={m.y ?? 1000} life={life} tilt={-8}>
      <Card>
        <svg width={220} height={220} viewBox="0 0 24 24">
          <defs><clipPath id="hs"><path d="M3 10 L12 3 L21 10 V21 H3 Z" /></clipPath></defs>
          <rect x={0} y={21 - 11 * f} width={24} height={24} fill={TEAL} opacity={0.35} clipPath="url(#hs)" />
          <path d="M3 10 L12 3 L21 10 V21 H3 Z" fill="none" stroke={TEAL} strokeWidth={1.6} strokeLinejoin="round" />
          <path d="M10 21 V15 H14 V21" fill="none" stroke={TEAL} strokeWidth={1.6} />
        </svg>
        <Label text={m.label} color={TEAL} />
      </Card>
    </Pop>
  );
};

const CrossOut: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  return (
    <Pop x={m.x ?? W - 230} y={m.y ?? 1000} life={life} tilt={-8}>
      <Card>
        <div style={{position: 'relative', width: 210, height: 210}}>
          <Icon name="house" size={210} p={easeOut(life.u / 0.3)} color={MUTED} />
          <div style={{position: 'absolute', inset: 0}}><Icon name="x" size={210} p={easeOut((life.u - 0.2) / 0.2)} color={RED} width={2.6} /></div>
        </div>
        <Label text={m.label} color={MUTED} />
      </Card>
    </Pop>
  );
};

const Bubble: React.FC<{m: any}> = ({m}) => {
  const life = useLife(m.t0, m.t1);
  if (!life) return null;
  return (
    <Pop x={m.x ?? 220} y={m.y ?? 1000} life={life} tilt={8}>
      <Card>
        <div style={{position: 'relative', width: 210, height: 210}}>
          <Icon name="message-circle" size={210} p={easeOut(life.u / 0.4)} color={INK} />
          {[0, 1, 2].map(i => <div key={i} style={{position: 'absolute', left: 62 + i * 34, top: 96, width: 20, height: 20, borderRadius: 10, background: TEAL,
            transform: `translateY(${-10 * Math.max(0, Math.sin(9 * life.u - i))}px)`}} />)}
        </div>
        <Label text="Kommentare" />
      </Card>
    </Pop>
  );
};

// ---------------------------------------------------------------- full-screen number swaps (he reads from the floor there)
const Swap: React.FC<{t0: number; t1: number; y: number; children: React.ReactNode}> = ({t0, t1, y, children}) => {
  const {t, fps} = useT();
  if (t < t0 || t > t1 + 0.12) return null;
  const pin = spring({frame: Math.round((t - t0) * fps), fps, config: {damping: 10, mass: 0.5}}), pout = easeOut((t - t1) / 0.12);
  return <div style={{position: 'absolute', left: W / 2, top: y - 160 * pout, transform: `translate(-50%,-50%) scale(${0.6 + 0.4 * pin})`, opacity: clamp((t - t0) / 0.06) * (1 - pout),
    filter: `blur(${16 * pout}px)`, whiteSpace: 'nowrap'}}>{children}</div>;
};
const big = (c: string, s = 250): React.CSSProperties => ({fontFamily: 'Ibarra', fontWeight: 700, fontSize: s, color: c, lineHeight: 1});
const FsBlock: React.FC<{fs: any}> = ({fs}) => {
  const {t} = useT();
  if (t < fs.a || t >= fs.b) return null;
  const pill = (txt: string, bg: string, s: number) => <div style={{background: bg, color: '#fff', fontFamily: 'Gabarito', fontWeight: 900, fontSize: s, padding: `${s * 0.3}px ${s * 0.7}px`, borderRadius: 999,
    boxShadow: '0 20px 50px rgba(23,32,46,0.25)'}}>{txt}</div>;
  if (fs.kind === 'bank') {
    const v = 4 * easeOut((t - fs.a - 0.05) / 0.35);
    const txt = t < fs.tg ? v.toFixed(1).replace('.', ',') + ' %' : '4–4,5 %';
    const d = easeOut((t - fs.a) / 0.9);
    return <>
      <Swap t0={fs.a} t1={fs.b - 0.1} y={520}>{pill('BANKKREDIT', INK, 58)}</Swap>
      <Swap t0={fs.a + 0.05} t1={fs.b - 0.1} y={820}><div style={big(INK, 260)}>{txt}</div></Swap>
      <Swap t0={fs.tg - 0.1} t1={fs.b - 0.1} y={1030}><div style={{fontFamily: 'Gabarito', fontWeight: 800, fontSize: 64, color: TEAL}}>Zinsen pro Jahr</div></Swap>
      <Swap t0={fs.a + 0.1} t1={fs.b - 0.1} y={1300}>
        <svg width={760} height={300} viewBox="0 0 760 300" fill="none"><path d="M20 270 L180 240 L330 230 L470 170 L600 120 L740 40" stroke={TEAL} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} /><path d="M20 285 H740" stroke="#d8d6cf" strokeWidth={4} /></svg>
      </Swap>
    </>;
  }
  const n = Math.round(150000 * easeOut((t - fs.tb + 0.05) / 0.5)).toLocaleString('de-DE');
  return <>
    <Swap t0={fs.a} t1={fs.tb - 0.12} y={800}>{pill('KfW 261', DBLUE, 130)}</Swap>
    <Swap t0={fs.a + 0.05} t1={fs.tb - 0.12} y={1180}><Icon name="house" size={300} p={easeOut((t - fs.a) / 0.6)} color={TEAL} width={1.5} /></Swap>
    <Swap t0={fs.tb - 0.05} t1={fs.b - 0.1} y={540}>{pill('KfW 261', DBLUE, 58)}</Swap>
    <Swap t0={fs.tb - 0.05} t1={fs.b - 0.1} y={800}><div style={big(INK, 160)}>bis {n} €</div></Swap>
    <Swap t0={fs.tw - 0.1} t1={fs.b - 0.1} y={990}><div style={{fontFamily: 'Gabarito', fontWeight: 800, fontSize: 76, color: TEAL}}>pro Wohnung</div></Swap>
  </>;
};

// ---------------------------------------------------------------- composition
export const Motion: React.FC<{layer: Layer}> = ({layer}) => {
  const front = layer === 'front';
  return (
    <AbsoluteFill style={{backgroundColor: 'transparent'}}>
      <style>{fontCss}</style>
      {data.heads.map((h: any, i: number) => <React.Fragment key={i}><Headline h={h} layer={layer} />{front && <Deco h={h} />}</React.Fragment>)}
      {data.moments.map((m: any, i: number) => {
        switch (m.type) {
          case 'cross': return <Cross key={i} m={m} layer={layer} />;
          case 'queue': return <Queue key={i} m={m} layer={layer} />;
          case 'card40': return <Card40 key={i} m={m} layer={layer} />;
        }
        if (!front) return null;
        switch (m.type) {
          case 'houses': return <Houses key={i} m={m} />;
          case 'calendar': return <Calendar key={i} m={m} />;
          case 'tile': return <Tile key={i} m={m} />;
          case 'calc': return <Calc key={i} m={m} />;
          case 'energy': return <Energy key={i} m={m} />;
          case 'pill': return <PillM key={i} m={m} />;
          case 'plan': return <Plan key={i} m={m} />;
          case 'coins': return <Coins key={i} m={m} />;
          case 'equity': return <Equity key={i} m={m} />;
          case 'crossout': return <CrossOut key={i} m={m} />;
          case 'bubble': return <Bubble key={i} m={m} />;
        }
        return null;
      })}
      {front && data.fs.map((fs: any, i: number) => <FsBlock key={i} fs={fs} />)}
    </AbsoluteFill>
  );
};
