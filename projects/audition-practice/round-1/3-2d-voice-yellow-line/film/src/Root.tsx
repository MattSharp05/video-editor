import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
import T from './timeline.json';
export const Root: React.FC = () => <Composition id="Film" component={Film} width={1080} height={1920} fps={30} durationInFrames={Math.round(T.total * 30)} defaultProps={{captions: true}} />;
