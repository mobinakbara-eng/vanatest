import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Lottie} from '@remotion/lottie';
import a1 from './lot/use_calendar_5.json';
import a2 from './lot/use_calculator_10.json';
import a3 from './lot/use_percentage_12.json';
import a4 from './lot/use_growth_chart_4.json';
const A: [string, any][] = [['cal', a1], ['calc', a2], ['pct', a3], ['grow', a4]];
export const LStrip: React.FC = () => (
  <AbsoluteFill style={{background: '#f7f6f2'}}>
    {A.map(([n, a], r) => (
      <div key={n} style={{position: 'absolute', left: 0, top: r * 210, width: 200, height: 210}}>
        <Lottie animationData={a} style={{width: 190, height: 190}} />
      </div>))}
  </AbsoluteFill>
);
