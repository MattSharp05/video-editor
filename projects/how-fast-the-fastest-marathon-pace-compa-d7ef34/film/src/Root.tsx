import React from 'react';
import {Composition, Still} from 'remotion';
import './kit/fonts';
import {Style} from './Style';
import {Film} from './Film';
import {TOTAL} from './lib';

export const Root: React.FC = () => (
  <>
    <Composition id="Film" component={Film} width={1080} height={1920} fps={30} durationInFrames={TOTAL} defaultProps={{captions: true}} />
    <Still id="style" component={Style} width={1080} height={1920} defaultProps={{}} />
  </>
);
