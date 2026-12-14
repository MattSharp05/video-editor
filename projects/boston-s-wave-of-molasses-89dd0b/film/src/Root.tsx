// One composition, "Film", driven by src/spec.json. calculateMetadata runs the same check as `npm run validate`
// (schema, windows, text, the voice) and refuses to render an invalid spec; the length comes from the spec, which
// comes from the voice, so it is never typed twice.
import React from 'react';
import {Composition, type CalculateMetadataFunction} from 'remotion';
import {Film, type FilmProps} from './Film';
import {checkSpec} from './spec/check';
import type {Spec} from './spec/schema';
import type {Word} from './spec/words';
import specJson from './spec.json';
import words from './words.json';
import {canvas} from './brand/tokens';
import {WorldTest} from './pictures/molasses/test'; // phase-1 world test (throwaway)

const calculateMetadata: CalculateMetadataFunction<FilmProps> = ({props}) => {
  const r = checkSpec(props.spec, {words: words as Word[]});
  if (!r.ok) throw new Error(`spec.json is invalid (run npm run validate):\n${r.problems.map((p) => `  - ${p}`).join('\n')}`);
  return {durationInFrames: r.tl!.total, props: {...props, spec: r.spec!}};
};

export const Root: React.FC = () => (
  <>
  <Composition id="WorldTest" component={WorldTest} width={canvas.width} height={canvas.height} fps={canvas.fps} durationInFrames={300} defaultProps={{shot: 'hook'}} />
  <Composition id="Film" component={Film} width={canvas.width} height={canvas.height} fps={canvas.fps} durationInFrames={1}
    defaultProps={{spec: specJson as unknown as Spec, captions: true, qaHide: null}} calculateMetadata={calculateMetadata} />
  </>
);
