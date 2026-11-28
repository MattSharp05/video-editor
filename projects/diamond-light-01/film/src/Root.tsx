import React from 'react';
import {Composition} from 'remotion';
import './kit/fonts';
import {Lab} from './Lab';
export const Root: React.FC = () => (
  <Composition id="Lab" component={Lab} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={{preset: 'full', beat: 'hook'}} />
);
