// What the world is doing at time t: one table read by the scene and the overlays.
import {T, CUT1, CUT2, ramp} from './timeline';
export const shotOf = (t: number) => (t < CUT1 ? 0 : t < CUT2 ? 1 : 2);
export const stateAt = (t: number) => {
  const on = (a: number, d = 0.35) => ramp(t, a, a + d);
  const off = (a: number, d = 0.4) => 1 - ramp(t, a, a + d);
  const shot = shotOf(t);
  // amber edge glow = "the thick edge" (one look all film)
  const edgeA = on(T.bottom - 0.05, 0.4) * off(T.myth - 0.2, 0.4) + on(T.why + 0.2, 0.4) * (t < CUT1 ? 1 : 0);
  // hook: the bottom-left pane slides out and turns its side to camera (wedge profile), then returns
  const show = on(0.25, 0.8) * off(T.myth - 0.6, 0.6);
  // the myth: the bottom-middle pane slumps and a drip grows under it; snaps back on "Nope"
  const sag = on(T.myth + 0.3, 2.2) * off(T.nope, 0.35);
  // time running: stars race, years count up (log scale), the pane holds still
  const time = on(T.room + 0.05, 0.5) * off(T.why - 0.35, 0.3);
  const years = ramp(t, T.room + 0.2, T.billion + 0.9);
  // the disc (shot 1): spreads, glows hot, cools, scribed, panes lift
  const spread = ramp(t, T.hot - 0.2, T.disc + 0.6);
  const heat = 1 - ramp(t, T.cut - 0.4, T.cut + 0.6);
  const spots = on(T.spots, 0.4) * off(T.cut - 0.2, 0.4);
  const scribe = ramp(t, T.cut + 0.2, T.cut + 1.0);
  const lift = ramp(t, T.uneven - 0.5, T.uneven + 0.6);
  // shot 2: panes fly into the frame; the last lands thick edge up
  const fly = (k: number) => ramp(t, CUT2 + 0.05 + k * 0.32, CUT2 + 0.95 + k * 0.32);
  const flyLast = ramp(t, T.top - 0.9, T.top + 0.1);
  const topTag = on(T.top + 0.05, 0.3);
  const finale = on(T.never - 0.1, 0.6);
  return {shot, show, edgeA, sag, time, years, spread, heat, spots, scribe, lift, fly, flyLast, topTag, finale};
};
