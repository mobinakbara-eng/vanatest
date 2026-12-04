import React from 'react';
import {Composition} from 'remotion';
import {Motion} from './Motion';
import {Caps, Emoji} from './Caps';
import data from '../public/data.json';

export const Root: React.FC = () => (
  <>
    <Composition id="back" component={Motion} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} defaultProps={{layer: 'back' as const}} />
    <Composition id="front" component={Motion} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} defaultProps={{layer: 'front' as const}} />
    <Composition id="emoji" component={Emoji} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} />
    <Composition id="caps" component={Caps} durationInFrames={data.frames} fps={data.fps} width={1080} height={1920} />
  </>
);
