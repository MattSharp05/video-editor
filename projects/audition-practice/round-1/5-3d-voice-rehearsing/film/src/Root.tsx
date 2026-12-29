import React from 'react';
import {Composition} from 'remotion';
import {END, Film} from './Film';
export const Root: React.FC = () => <Composition id="Film" component={Film} width={1080} height={1920} fps={30} durationInFrames={Math.floor(END * 30)} defaultProps={{still: ''}} />;
