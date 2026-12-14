// Panes never intersect (motion-principles.md "Panes never intersect"): glass panes stacked in depth keep each gap to
// a neighbour larger than its thickness plus half its width x sin(tilt), so a tilted pane's edge never cuts the next
// one. The template's families draw no 3D panes; a film that stacks panes declares them and calls checkPanes once
// (it throws, so the still or render fails) - like useJointCheck for assembled parts. Pure: node and the film.
export type Pane = {name: string; gap: number; thickness: number; width: number; tilt: number}; // gap to the next pane behind (world units), tilt in radians relative to it

/** The smallest gap a pane needs to the pane behind it. */
export const paneGapNeeded = (p: {thickness: number; width: number; tilt: number}) => p.thickness + 0.5 * p.width * Math.abs(Math.sin(p.tilt));

/** Problems for every pane whose gap is too small (empty = fine). */
export const paneProblems = (panes: Pane[]) => panes.filter((p) => !(p.gap > paneGapNeeded(p)))
  .map((p) => `pane "${p.name}": gap ${p.gap.toFixed(3)} <= thickness ${p.thickness} + ½ width ${p.width} × sin(tilt ${p.tilt.toFixed(3)}) = ${paneGapNeeded(p).toFixed(3)}`);

export const checkPanes = (panes: Pane[]) => {
  const bad = paneProblems(panes);
  if (bad.length) throw new Error(`panes intersect: ${bad.join('; ')}`);
};
