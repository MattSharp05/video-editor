// The lock in scene units (1 = ~4 mm): plug (the "cylinder") along x, pins above it, key enters from +x.
// Pure functions of time: the 3D scene and the HTML overlays read the same numbers.
import {T, ramp} from './timeline';
export const R = 0.62;                 // plug radius; its top edge is the shear line (y = R)
export const PX0 = -1.5, PX1 = 1.45;   // plug ends (key enters at PX1)
export const CH = 1.95;                // top of the pin chambers
export const XS = [-1.0, -0.5, 0, 0.5, 1.0];
export const PIN_R = 0.11, DRIVER = 0.62, REST = -0.3;
export const L = [0.78, 0.5, 0.66, 0.44, 0.6];          // bottom (key) pin lengths
export const TOPS = L.map((l) => R - l);                 // the right key's cut heights
export const WRONG = TOPS.map((v, i) => (i === 1 ? v + 0.17 : i === 3 ? v - 0.21 : v)); // pin 2 too high, pin 4 too low
export const DEPTH = TOPS.map((v) => Math.round((0.25 - v) / 0.05)); // cut numbers shown on the key (8 3 6 1 5)

// key profile: blade top y at key-local u (tip at -1.45, shoulder at 1.5)
export const profile = (tops: number[]): [number, number][] => {
  const p: [number, number][] = [[-1.45, -0.4], [-1.22, tops[0] + 0.02]];
  tops.forEach((v, i) => {
    p.push([XS[i] - 0.055, v], [XS[i] + 0.055, v]);
    if (i < 4) p.push([(XS[i] + XS[i + 1]) / 2, Math.max(v, tops[i + 1]) + 0.1]);
  });
  p.push([1.22, tops[4] + 0.12], [1.5, 0.3]);
  return p;
};
export const bladeTop = (prof: [number, number][], u: number) => {
  if (u < prof[0][0] || u > prof[prof.length - 1][0]) return -9;
  for (let i = 0; i < prof.length - 1; i++) {
    const [a, ya] = prof[i], [b, yb] = prof[i + 1];
    if (u >= a && u <= b) return ya + (yb - ya) * (u - a) / (b - a);
  }
  return -9;
};
export const PROF_OK = profile(TOPS), PROF_BAD = profile(WRONG);
const sm = (t: number, a: number, b: number) => ramp(t, a, b);

// right key's offset along +x (0 = fully in), wrong key's offset
export const keyX = (t: number) => {
  const out = 3.6;
  let x = 0.9 * (1 - sm(t, 0, 1.6)) + out * sm(t, T.inside + 0.1, T.inside + 1.1); // hook: the key slides home under the pins                 // pulled out to show the bare lock
  x = x * (1 - sm(t, T.slide + 0.15, T.notch + 1.1));                   // slid back in, riding the pins
  x += out * sm(t, T.wrong - 0.15, T.wrong + 0.55);                    // out again for the wrong key
  return x;
};
export const wrongX = (t: number) => {
  const out = 3.6;
  if (t < T.wrong + 0.3) return 99;
  return out * (1 - sm(t, T.wrong + 0.45, T.high + 0.1)) + out * sm(t, T.five - 0.4, T.five + 0.4);
};
// plug rotation (radians, about x): a jam in l02, the turn in l07, a jam with the wrong key
export const plugRot = (t: number) => {
  const jam = (at: number) => { const u = (t - at) / 0.5; return u > 0 && u < 1 ? 0.09 * Math.sin(u * Math.PI) * (1 - u) : 0; };
  const turn = 1.45 * sm(t, T.turns - 0.15, T.turns + 0.9) * (1 - sm(t, T.wrong - 0.6, T.wrong - 0.15));
  return turn + jam(T.turn + 0.15) + jam(T.turn + 0.75) + jam(T.nothingT + 0.1) + jam(T.nothingT + 0.65);
};
// l09: each bottom pin flicks through ten lengths, then lands back
export const flick = (t: number, i: number) => {
  const a = T.ten + i * 0.22, b = a + 1.4;
  if (t < a || t > b) return 0;
  const k = Math.floor((t - a) / 0.14) % 10;
  return (k - 4.5) * 0.045 * (1 - sm(t, b - 0.3, b));
};
export type PinState = {keyBot: number; keyTop: number; drvBot: number; drvTop: number};
// pin stack i in plug-local coordinates (before the plug's rotation)
export const pinAt = (t: number, i: number): PinState => {
  const rot = plugRot(t);
  const len = L[i] + flick(t, i);
  const kx = keyX(t), wx = wrongX(t);
  let lift = REST;
  lift = Math.max(lift, bladeTop(PROF_OK, XS[i] - kx));
  if (wx < 50) lift = Math.max(lift, bladeTop(PROF_BAD, XS[i] - wx));
  const keyTop = lift + len;
  const drvBot = rot > 0.2 ? R : keyTop;
  return {keyBot: lift, keyTop, drvBot, drvTop: drvBot + DRIVER};
};
