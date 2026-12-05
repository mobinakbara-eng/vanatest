import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Lottie} from '@remotion/lottie';
import {CANDS} from './lotCands';
export const LGrid: React.FC = () => (
  <AbsoluteFill style={{background: '#f7f6f2', display: 'flex', flexWrap: 'wrap', flexDirection: 'row'}}>
    {CANDS.map(([n, a]) => (
      <div key={n} style={{width: 270, height: 300, position: 'relative', border: '1px solid #ccc'}}>
        <div style={{position: 'absolute', inset: 0, padding: 10}}><Lottie animationData={a} style={{width: '100%', height: 240}} /></div>
        <div style={{position: 'absolute', bottom: 4, left: 6, fontSize: 18, color: '#c00', fontFamily: 'sans-serif'}}>{n}</div>
      </div>))}
  </AbsoluteFill>
);
