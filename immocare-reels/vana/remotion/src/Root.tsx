import React from 'react';
import {Composition} from 'remotion';
import {Motion} from './Motion';
import {Caps, Emoji} from './Caps';
import {LGrid} from './LGrid';
import {LStrip} from './LStrip';
import {Pro} from './Pro';
import data from '../public/data.json';

export const Root: React.FC = () => (
  <>
    <Composition id="back" component={Motion} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} defaultProps={{layer: 'back' as const}} />
    <Composition id="front" component={Motion} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} defaultProps={{layer: 'front' as const}} />
    <Composition id="emoji" component={Emoji} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} />
    <Composition id="caps" component={Caps} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} />
    <Composition id="lgrid" component={LGrid} durationInFrames={300} fps={30} width={1620} height={1500} />
    <Composition id="pro" component={Pro} durationInFrames={334} fps={30} width={1080} height={1920} />
    <Composition id="lstrip" component={LStrip} durationInFrames={300} fps={30} width={200} height={840} />
  </>
);
