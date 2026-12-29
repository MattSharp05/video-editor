import React from 'react';
import {Composition} from 'remotion';
import {Film, plan, type Props} from './Film';
export const Root: React.FC = () => (
  <Composition id="Film" component={Film} width={1080} height={1920} fps={30} durationInFrames={800}
    defaultProps={{bpm: 90} as Props} calculateMetadata={({props}) => ({durationInFrames: Math.round(plan(props.bpm).end * 30)})} />
);
