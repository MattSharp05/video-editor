import React from 'react';
import {Composition} from 'remotion';
import './kit/fonts';
import {Film, DUR, FPS} from './Film';
import {Probe} from './Probe';
export const Root: React.FC = () => <>
  <Composition id="Film" component={Film} durationInFrames={DUR} fps={FPS} width={1080} height={1920} />
  <Composition id="Probe" component={Probe} durationInFrames={1} fps={30} width={1080} height={1280} />
</>;
