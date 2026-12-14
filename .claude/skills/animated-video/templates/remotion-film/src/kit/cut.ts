// Cut hygiene for the one brand wipe (motion-principles.md "At the wipe, each scene is clean on its own"), as pure
// functions the film draws with and scripts/test-cuts.mts checks frame by frame around every cut:
//   - states switch on the cut frame: the incoming scene exists from its first frame (wipe frame 0) and not one frame
//     earlier; the outgoing scene and the bar are gone exactly WF frames later;
//   - no sampling across the cut: a scene's clock never reads a frame before its own first frame (on twos packs the
//     12 fps step is counted from the scene's cut, so an odd cut frame doesn't show the scene at frame -1), and every
//     value a scene draws comes from its own clock (pictures get `since`/`t`, never a neighbour time).
// Pure: no React, no remotion; imported by the film (webpack) and node.

export type CutScene = {from: number; to: number};
export type Layer = {i: number; frame: number; lf: number; wipe: number | null};

/** The frame a scene samples at absolute frame `fr`: on twos, held for 2 frames counted from the scene's first frame. */
export const sceneFrame = (fr: number, from: number, twos: boolean) => (twos ? fr - ((fr - from) % 2) : fr);

/** Which scenes are drawn at frame `fr`, bottom to top: each with the frame it samples, its local frame, and
 *  `wipe` = the wipe's frame 0..wf-1 while it is being revealed (null when fully shown). The outgoing scene keeps
 *  playing under the wipe for wf frames after its window ends. */
export const layersAt = (scenes: CutScene[], fr: number, wf: number, twos = false): Layer[] => {
  const out: Layer[] = [];
  scenes.forEach((s, i) => {
    const last = i === scenes.length - 1;
    if (fr < s.from || fr >= s.to + (last ? 0 : wf)) return;
    const frame = sceneFrame(fr, s.from, twos);
    out.push({i, frame, lf: frame - s.from, wipe: i > 0 && fr < s.from + wf ? fr - s.from : null});
  });
  return out;
};
