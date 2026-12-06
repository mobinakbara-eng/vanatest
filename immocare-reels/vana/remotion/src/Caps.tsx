import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Lottie} from '@remotion/lottie';
import lotCalendar from './lot/use_calendar_5.json';
import lotCalc from './lot/use_calculator_10.json';
import lotPct from './lot/use_percentage_12.json';
import lotGrow from './lot/use_growth_chart_4.json';
const LOTS: Record<string, any> = {calendar: lotCalendar, calc: lotCalc, pct: lotPct, grow: lotGrow};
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
// counters (EDITOR_PLAYBOOK 4 (R)): fast start, long slow landing on the final value (~ cubic-bezier(0.16, 1, 0.3, 1))
const exo = (p: number) => { const x = clamp(p); return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x); };
const eio = (p: number) => { const x = clamp(p); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const useT = () => { const f = useCurrentFrame(); const {fps} = useVideoConfig(); return f / fps; };
const SH = '0 2px 4px rgba(0,0,0,0.55), 0 8px 28px rgba(0,0,0,0.45)';

const Word: React.FC<{w: any; t: number; q: number; strike?: boolean}> = ({w, t, q, strike}) => {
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
  const ink = w.kind === 'glow' ? DBLUE : TEAL;
  const fs = Math.min(132, 1380 / Math.max(w.w.length, 3));
  return (
    <span style={{...keyBase, position: 'relative', margin: '6px 0', padding: '6px 30px 14px'}}>
      <Marker id={`mk${Math.round(w.t * 100)}`} p={bw} color={ink} />
      <span style={{position: 'relative', fontFamily: 'Gabarito', fontWeight: 900, fontSize: fs, color: CREAM, letterSpacing: -1.5, opacity: strike ? 1 - 0.35 * eio((t - w.t - 0.35) / 0.3) : 1}}>{w.w}</span>
      {strike && <svg viewBox="0 0 100 20" preserveAspectRatio="none" style={{position: 'absolute', left: 10, right: 10, top: '42%', width: 'calc(100% - 20px)', height: 26, overflow: 'visible'}}>
        <path d="M0 12 C30 8, 60 14, 100 7" stroke={CREAM} strokeWidth={5} vectorEffect="non-scaling-stroke" fill="none" strokeLinecap="round"
          pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - eio((t - w.t - 0.3) / 0.28)} style={{filter: 'drop-shadow(0 3px 6px rgba(0,0,0,0.4))'}} />
      </svg>}
    </span>);
};

// hand-drawn marker swipe: ragged brush ends, slight tilt, dry-brush streaks, drawn left -> right
const MARK = 'M3,30 C12,22 30,18 52,17 C72,16 88,14 97,9 L99,16 L95,22 L100,30 L96,40 L99,52 L94,62 L98,72 L93,80 C78,86 52,84 30,86 C18,87 9,90 2,94 L5,82 L0,72 L4,60 L1,48 L5,38 Z';
const Marker: React.FC<{id: string; p: number; color: string}> = ({id, p, color}) => (
  <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{position: 'absolute', left: -10, right: -10, top: 0, bottom: 0, width: 'calc(100% + 20px)', height: '100%',
    overflow: 'visible', transform: 'rotate(-2.2deg)', filter: 'drop-shadow(0 10px 22px rgba(0,0,0,0.28))'}}>
    <defs>
      <filter id={`${id}r`} x="-5%" y="-20%" width="110%" height="140%">
        <feTurbulence type="fractalNoise" baseFrequency="0.035 0.9" numOctaves={2} seed={7} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={5} xChannelSelector="R" yChannelSelector="G" />
      </filter>
      <clipPath id={`${id}c`}><rect x={-5} y={-10} width={110 * p} height={120} /></clipPath>
    </defs>
    <g clipPath={`url(#${id}c)`} filter={`url(#${id}r)`}>
      <path d={MARK} fill={color} />
      <path d="M6,40 C40,36 70,35 96,33" stroke="rgba(255,255,255,0.10)" strokeWidth={3} fill="none" />
      <path d="M4,66 C35,63 66,64 95,60" stroke="rgba(0,0,0,0.12)" strokeWidth={4} fill="none" />
      <path d="M10,52 C45,50 70,51 97,48" stroke="rgba(255,255,255,0.06)" strokeWidth={6} fill="none" />
    </g>
  </svg>);

// "3–6 Monate": month track 1..6, a marker band sweeps 3 -> 6, the numbers light up one by one
const Months: React.FC<{ln: any}> = ({ln}) => {
  const t = useT();
  if (t < ln.t0 - 0.05 || t > ln.t1 + 0.2) return null;
  const u = t - ln.t0, q = eo((t - ln.t1 + 0.02) / 0.18);
  const a = eo(u / 0.35), band = exo((u - 0.25) / 0.8), mon = eo((t - ln.words[1].t + 0.05) / 0.3);
  const X0 = 140, X1 = 940, step = (X1 - X0) / 5, xs = [0, 1, 2, 3, 4, 5].map(i => X0 + i * step);
  const bandX0 = xs[2] - 46, bandX1 = bandX0 + (xs[5] + 46 - bandX0) * band;
  const big = eo((u - 0.02) / 0.35);
  const num = Math.min(6, 3 + Math.floor(band * 3.999));
  return <div style={{position: 'absolute', left: 0, width: W, top: ln.y - 60, height: 420, opacity: 1 - q, filter: `blur(${12 * q + 10 * (1 - a)}px)`,
    transform: `translateY(${-30 * q + 24 * (1 - a)}px)`}}>
    <div style={{position: 'absolute', left: 0, width: W, top: 0, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 22,
      opacity: big, transform: `scale(${1.15 - 0.15 * big})`}}>
      <span style={{fontFamily: 'Ibarra', fontWeight: 700, fontSize: 168, color: '#fff', letterSpacing: -3, textShadow: SH}}>{band <= 0 ? "3" : `3–${num}`}</span>
      <span style={{fontFamily: 'Gabarito', fontWeight: 700, fontSize: 70, color: '#fff', textShadow: SH, opacity: mon, transform: `translateX(${30 * (1 - mon)}px)`, display: 'inline-block'}}>Monate</span>
    </div>
    <svg width={W} height={200} viewBox={`0 0 ${W} 200`} style={{position: 'absolute', left: 0, top: 210, overflow: 'visible'}}>
      <line x1={X0} y1={70} x2={X0 + (X1 - X0) * a} y2={70} stroke="rgba(255,255,255,0.55)" strokeWidth={4} strokeLinecap="round" />
      {band > 0 && <g style={{filter: 'drop-shadow(0 8px 16px rgba(0,0,0,0.3))'}}>
        <svg x={bandX0} y={30} width={Math.max(bandX1 - bandX0, 1)} height={80} viewBox="0 0 100 100" preserveAspectRatio="none" overflow="visible">
          <path d={MARK} fill={TEAL} transform="rotate(-1.5 50 50)" />
        </svg></g>}
      {xs.map((x, i) => {
        const on = i >= 2 && band * 3.999 >= i - 2, d = eo((u - 0.04 * i) / 0.3);
        return <g key={i} opacity={d}>
          <circle cx={x} cy={70} r={on ? 15 : 11} fill={on ? CREAM : 'rgba(255,255,255,0.35)'} stroke={on ? CREAM : 'rgba(255,255,255,0.75)'} strokeWidth={3} />
          <text x={x} y={150} textAnchor="middle" fontFamily="Gabarito" fontWeight={on ? 800 : 600} fontSize={on ? 46 : 38} fill={on ? '#fff' : 'rgba(255,255,255,0.6)'}
            style={{textShadow: SH}}>{i + 1}</text>
        </g>;
      })}
    </svg>
  </div>;
};

// "up to 65 euros a ton": German CO2 price track ('21 25 € -> '24 45 € -> '25 55 € -> '26 up to 65 €), marker band sweeps, counter 25 -> 65 €
const CO2_PTS = [{y: "'21", v: 25}, {y: "'24", v: 45}, {y: "'25", v: 55}, {y: "'26", v: 65}];
const Co2: React.FC<{ln: any}> = ({ln}) => {
  const t = useT();
  if (t < ln.t0 - 0.05 || t > ln.t1 + 0.2) return null;
  const u = t - ln.t0, q = eo((t - ln.t1 + 0.02) / 0.18);
  const a = eo(u / 0.35), band = eio((u - 0.2) / 0.9);
  const tonW = ln.words.find((w: any) => /^ton/i.test(w.w)) || ln.words[ln.words.length - 1];
  const unit = eo((t - tonW.t + 0.05) / 0.3);
  const X0 = 170, X1 = 910, xs = CO2_PTS.map((_, i) => X0 + i * (X1 - X0) / (CO2_PTS.length - 1));
  const bandX0 = xs[0] - 46, bandX1 = bandX0 + (xs[xs.length - 1] + 46 - bandX0) * band;
  const big = eo((u - 0.02) / 0.35);
  const val = Math.round(25 + 40 * band);
  return <div style={{position: 'absolute', left: 0, width: W, top: ln.y - 60, height: 420, opacity: 1 - q, filter: `blur(${12 * q + 10 * (1 - a)}px)`,
    transform: `translateY(${-30 * q + 24 * (1 - a)}px)`}}>
    <div style={{position: 'absolute', left: 0, width: W, top: 0, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 18,
      opacity: big, transform: `scale(${1.15 - 0.15 * big})`}}>
      <span style={{fontFamily: 'Gabarito', fontWeight: 700, fontSize: 56, color: '#fff', textShadow: SH}}>up to</span>
      <span style={{fontFamily: 'Ibarra', fontWeight: 700, fontSize: 168, color: '#fff', letterSpacing: -3, textShadow: SH, minWidth: 250, textAlign: 'right'}}>{val} €</span>
      <span style={{fontFamily: 'Gabarito', fontWeight: 700, fontSize: 56, color: '#fff', textShadow: SH, opacity: unit, transform: `translateX(${30 * (1 - unit)}px)`, display: 'inline-block'}}>/ ton CO₂</span>
    </div>
    <svg width={W} height={200} viewBox={`0 0 ${W} 200`} style={{position: 'absolute', left: 0, top: 210, overflow: 'visible'}}>
      <line x1={X0} y1={70} x2={X0 + (X1 - X0) * a} y2={70} stroke="rgba(255,255,255,0.55)" strokeWidth={4} strokeLinecap="round" />
      {band > 0 && <g style={{filter: 'drop-shadow(0 8px 16px rgba(0,0,0,0.3))'}}>
        <svg x={bandX0} y={30} width={Math.max(bandX1 - bandX0, 1)} height={80} viewBox="0 0 100 100" preserveAspectRatio="none" overflow="visible">
          <path d={MARK} fill={TEAL} transform="rotate(-1.5 50 50)" />
        </svg></g>}
      {xs.map((x, i) => {
        const on = band * (CO2_PTS.length - 1) >= i - 0.02, d = eo((u - 0.05 * i) / 0.3), last = i === xs.length - 1;
        return <g key={i} opacity={d}>
          <circle cx={x} cy={70} r={on ? (last ? 18 : 14) : 11} fill={on ? CREAM : 'rgba(255,255,255,0.35)'} stroke={on ? CREAM : 'rgba(255,255,255,0.75)'} strokeWidth={3} />
          <text x={x} y={146} textAnchor="middle" fontFamily="Gabarito" fontWeight={on ? 800 : 600} fontSize={on ? 44 : 38} fill={on ? '#fff' : 'rgba(255,255,255,0.6)'}
            style={{textShadow: SH}}>{CO2_PTS[i].v} €</text>
          <text x={x} y={190} textAnchor="middle" fontFamily="Gabarito" fontWeight={600} fontSize={32} fill="rgba(255,255,255,0.75)" style={{textShadow: SH}}>{CO2_PTS[i].y}</text>
        </g>;
      })}
    </svg>
  </div>;
};


// rolling odometer digits (each column spins continuously: lower digits spin faster, like a real counter)
const Odo: React.FC<{v: number; fmt: string; size: number; color?: string}> = ({v, fmt, size, color = '#fff'}) => {
  const digits = fmt.replace(/[^0-9]/g, '').length; let k = digits; const H = Math.round(size * 1.12);
  const box: React.CSSProperties = {display: 'inline-block', position: 'relative', height: H, lineHeight: `${H}px`, overflow: 'hidden', verticalAlign: 'top'};
  return <span style={{display: 'inline-flex', alignItems: 'flex-start', fontFamily: 'Ibarra', fontWeight: 700, fontSize: size, color, letterSpacing: 0, height: H, whiteSpace: 'nowrap'}}>
    {fmt.split('').map((ch, i) => {
      if (!/[0-9]/.test(ch)) return <span key={i} style={{...box, width: ch === ' ' ? '0.25em' : ch === '.' ? '0.26em' : undefined}}>{ch === ' ' ? ' ' : ch}</span>;
      k -= 1; const P = Math.pow(10, k), base = Math.floor(v / P) % 10, rem = (v % P) / P, fr = k === 0 ? v % 1 : Math.max(0, rem * 10 - 9), pos = base + fr;
      const bl = Math.min(5, Math.sin(Math.PI * fr) * (k < digits - 2 ? 5 : 2));
      const lead = k > 0 && Math.floor(v / P) === 0 && fr === 0;
      return <span key={i} style={{...box, width: '0.58em', opacity: lead ? 0 : 1}}>
        {[0, 1].map(o => <span key={o} style={{position: 'absolute', left: 0, right: 0, textAlign: 'center', top: Math.round((o - fr) * H), height: H, lineHeight: `${H}px`,
          filter: bl > 0.3 ? `blur(${bl}px)` : undefined}}>{(Math.floor(pos) + o) % 10}</span>)}
      </span>;
    })}</span>;
};

// "über 40.000 Wohnungen leer": odometer 0 -> 40.000, a facade of lit windows that switch off on "leer"
const Count40k: React.FC<{ln: any}> = ({ln}) => {
  const t = useT();
  if (t < ln.t0 - 0.05 || t > ln.t1 + 0.2) return null;
  const u = t - ln.t0, q = eo((t - ln.t1 + 0.02) / 0.18), a = eo(u / 0.3);
  const wN = ln.words.find((w: any) => w.key) || ln.words[1];
  const wLeer = ln.words[ln.words.length - 1];
  const cnt = exo((t - wN.t + 0.05) / 0.9), v = Math.round(40000 * cnt);
  const off = eo((t - wLeer.t + 0.05) / 0.55);
  const lab = eo((t - ln.words[2]?.t + 0.05) / 0.3);
  const C = 14, R = 3, gw = 860, cw = gw / C;
  const rnd = (i: number) => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); };
  return <div style={{position: 'absolute', left: 0, width: W, top: ln.y - 70, height: 460, opacity: 1 - q, filter: `blur(${12 * q + 10 * (1 - a)}px)`,
    transform: `translateY(${-30 * q + 24 * (1 - a)}px)`}}>
    <div style={{position: 'absolute', left: 0, width: W, top: 0, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 20, textShadow: SH}}>
      <span style={{fontFamily: 'Gabarito', fontWeight: 700, fontSize: 56, color: '#fff', opacity: a}}>über</span>
      <span style={{filter: 'drop-shadow(0 6px 12px rgba(0,0,0,0.45))'}}><Odo v={v} fmt="40.000" size={176} /></span>
    </div>
    <svg width={W} height={170} viewBox={`0 0 ${W} 170`} style={{position: 'absolute', left: 0, top: 205, overflow: 'visible', filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.35))'}}>
      {Array.from({length: C * R}, (_, i) => {
        const c = i % C, r = Math.floor(i / C), x = (W - gw) / 2 + c * cw + 6, y = r * 50 + 6;
        const app = eo((u - 0.15 - 0.012 * i) / 0.25), dark = off > rnd(i) * 0.85 + 0.05 ? 1 : 0;
        return <rect key={i} x={x} y={y} width={cw - 12} height={38} rx={6} opacity={app}
          fill={dark ? 'rgba(23,32,46,0.55)' : '#f3e7c4'} stroke={dark ? 'rgba(255,255,255,0.45)' : 'none'} strokeWidth={2} />;
      })}
    </svg>
    <div style={{position: 'absolute', left: 0, width: W, top: 380, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 6, opacity: lab,
      transform: `translateY(${20 * (1 - lab)}px)`}}>
      <span style={{fontFamily: 'Gabarito', fontWeight: 600, fontSize: 64, color: '#fff', textShadow: SH, marginRight: 8}}>Wohnungen</span>
      <span style={{position: 'relative', padding: '2px 26px 10px', opacity: eo((t - wLeer.t + 0.02) / 0.25)}}>
        <Marker id="mk40k" p={eio((t - wLeer.t + 0.1) / 0.26)} color={TEAL} />
        <span style={{position: 'relative', fontFamily: 'Gabarito', fontWeight: 900, fontSize: 84, color: CREAM}}>leer</span>
      </span>
    </div>
  </div>;
};

// live calculation card: rows arrive on their spoken word, the Tilgung row gets the marker swipe
const Ledger: React.FC<{ln: any}> = ({ln}) => {
  const t = useT();
  if (t < ln.t0 - 0.05 || t > ln.t1 + 0.25) return null;
  const u = t - ln.t0, q = eo((t - ln.t1 + 0.02) / 0.22), a = eo(u / 0.35);
  const rows = ln.rows as any[], RH = 84, top = Math.min(ln.y - 30, 1920 - 290 - (rows.length * RH + 78));
    return <div style={{position: 'absolute', left: 80, width: 830, top, padding: '26px 40px 22px', borderRadius: 34, background: 'rgba(247,246,242,0.96)',
    boxShadow: '0 34px 70px rgba(23,32,46,0.38), 0 8px 18px rgba(23,32,46,0.2)', opacity: a * (1 - q),
    transform: `translateY(${40 * (1 - a) - 40 * q}px) scale(${0.94 + 0.06 * a}) rotate(${-1.2 + 1.2 * a}deg)`, filter: `blur(${10 * (1 - a) + 14 * q}px)`,
    height: 78 + rows.reduce((acc, r) => acc + eo((t - r.t + 0.08) / 0.3), 0) * RH, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 40, top: 22, fontFamily: 'Gabarito', fontWeight: 800, fontSize: 28, letterSpacing: 5, color: TEAL}}>VANA RECHNUNG</div>
    {rows.map((r, i) => {
      const p = eo((t - r.t + 0.08) / 0.3);
      if (p <= 0) return null;
      const col = r.tone === 'p' ? TEAL : r.tone === 'm' ? DBLUE : INK;
      return <div key={i} style={{position: 'absolute', left: 40, right: 40, top: 62 + i * RH, height: RH, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        borderTop: i ? '2px solid rgba(23,32,46,0.08)' : 'none', opacity: p, transform: `translateX(${40 * (1 - p)}px)`, filter: `blur(${8 * (1 - p)}px)`}}>
        <span style={{fontFamily: 'Gabarito', fontWeight: 600, fontSize: 44, color: 'rgba(23,32,46,0.75)'}}>{r.l}</span>
        <span style={{position: 'relative', padding: r.tone === 'k' ? '0 22px 6px' : 0}}>
          {r.tone === 'k' && <Marker id={`ld${i}`} p={eio((t - r.t - 0.05) / 0.3)} color={TEAL} />}
          <span style={{position: 'relative', fontFamily: 'Ibarra', fontWeight: 700, fontSize: 64, letterSpacing: -1, color: r.tone === 'k' ? CREAM : col}}>{r.v}</span>
        </span>
      </div>;
    })}
  </div>;
};

const Line: React.FC<{ln: any}> = ({ln}) => {
  const t = useT();
  if (ln.special === 'months') return <Months ln={ln} />;
  if (ln.special === 'co2') return <Co2 ln={ln} />;
  if (ln.special === 'count40k') return <Count40k ln={ln} />;
  if (ln.special === 'ledger') return <Ledger ln={ln} />;
  if (ln.special === 'skip') return null;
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
      {rows.map((r, i) => <div key={i} style={{display: 'flex', alignItems: 'baseline', lineHeight: 1.05}}>{r.map((w, j) => <Word key={j} w={w} t={t} q={q} strike={ln.special === 'strike' && w.key} />)}</div>)}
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
  if (!(caps as any).fs?.length || ((caps as any).fsKind ?? 'leerstand') !== 'leerstand') return null;   // the bank/KfW scene belongs to the Leerstand video only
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
    <In t0={kfw.tb} t1={kfw.b - 0.2} y={985}><Odo v={150000 * exo((t - kfw.tb + 0.05) / 0.9)} fmt="150.000 €" size={150} color={TEAL} /></In>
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
// photo sticker behind him: rounded photo with a white border, tilted, slides up with blur, slow zoom inside, whips out upward
const Emo: React.FC<{m: any}> = ({m}) => {
  const t = useT();
  const u = t - m.t, D = 1.25;
  if (u < -0.02 || u > D + 0.2) return null;
  const p = eo(u / 0.32), q = eio((u - D) / 0.2);
  const x = 540 + m.side * 315, y = 470 + 90 * (1 - p) - 30 * u - 260 * q;
  const rot = m.side * (2.5 - 6 * (1 - p)) + m.side * 4 * q;   // clean, almost straight card (no polaroid tilt)
  const Wd = 380, Hd = 484;
  return <div style={{position: 'absolute', left: x - Wd / 2, top: y - Hd / 2, width: Wd, height: Hd, borderRadius: 26, overflow: 'hidden',
    border: '4px solid #fbfaf6', boxShadow: '0 28px 50px rgba(23,32,46,0.32), 0 6px 14px rgba(23,32,46,0.18)', opacity: clamp(u / 0.08) * (1 - q),
    transform: `rotate(${rot}deg) scale(${(0.86 + 0.14 * p) * (1 - 0.1 * q)})`, filter: `blur(${10 * (1 - p) + 16 * q}px)`, background: '#ddd'}}>
    <Img src={staticFile(m.img)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.12 - 0.06 * Math.min(u / D, 1)})`}} />
  </div>;
};
// brand-recoloured Lottie on a cream tile: same fast in / out as the photo cards, sits behind him
const Lot: React.FC<{m: any}> = ({m}) => {
  const t = useT(); const {fps} = useVideoConfig();
  const u = t - m.t, D = m.d;
  if (u < -0.02 || u > D + 0.2) return null;
  const p = eo(u / 0.3), q = eio((u - D) / 0.2);
  const x = 540 + m.side * 300, y = 520 + 80 * (1 - p) - 20 * u - 240 * q;
  const S = 330;
  const base = LOTS[m.a]; const anim = m.hold ? {...base, op: m.hold + 1} : base;
  return <div style={{position: 'absolute', left: x - S / 2, top: y - S / 2, width: S, height: S, borderRadius: 44, background: '#fbfaf6',
    boxShadow: '0 26px 48px rgba(23,32,46,0.26), 0 5px 12px rgba(23,32,46,0.14)', opacity: clamp(u / 0.08) * (1 - q),
    transform: `rotate(${m.side * (2 - 5 * (1 - p)) + m.side * 4 * q}deg) scale(${(0.84 + 0.16 * p) * (1 - 0.1 * q)})`,
    filter: `blur(${10 * (1 - p) + 16 * q}px)`, overflow: 'hidden'}}>
    <Sequence from={Math.round(m.t * fps)} layout="none">
      <div style={{position: 'absolute', inset: 34, transform: `scale(${m.a === 'calc' ? 1.3 : 1})`}}><Lottie animationData={anim} playbackRate={m.rate} style={{width: '100%', height: '100%'}} /></div>
    </Sequence>
    {m.a === 'pct' && <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontFamily: 'Gabarito', fontWeight: 800, fontSize: 64, color: INK, letterSpacing: -1}}>
      {Math.round(Math.min(Math.max(u, 0) * fps * m.rate, m.hold) / 2.5)}<span style={{fontSize: 40, marginLeft: 2}}>%</span></div>}
  </div>;
};
export const Emoji: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'transparent'}}>
    <style>{fontCss}</style>
    {((caps as any).emoji as any[]).map((m, i) => <Emo key={i} m={m} />)}
    {((caps as any).lot as any[]).map((m, i) => <Lot key={'l' + i} m={m} />)}
  </AbsoluteFill>
);
