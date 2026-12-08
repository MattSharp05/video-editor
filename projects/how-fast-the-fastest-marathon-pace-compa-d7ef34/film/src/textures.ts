// Procedural canvas textures for the track set (seeded, so every render is identical).
import * as THREE from 'three';
import {fbm2, rng} from './kit/realism/noise';

const canvasTex = (w: number, h: number, fn: (u: number, v: number, x: number, y: number) => [number, number, number], srgb: boolean) => {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d')!;
  const d = g.createImageData(w, h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const [r, gg, b] = fn(x / w, y / h, x, y);
      const i = (y * w + x) * 4;
      d.data[i] = r; d.data[i + 1] = gg; d.data[i + 2] = b; d.data[i + 3] = 255;
    }
  g.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 16;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
const clamp = (x: number) => Math.max(0, Math.min(255, x));

// Polyurethane track with EPDM granules: one tile = 1 m. Brick-red base, darker and lighter
// granules a few mm across, faint wear down the middle of the lane (set by the caller's repeat).
export const trackTex = () => {
  const S = 1024, r = rng(3);
  const gran = new Float32Array(S * S);
  for (let i = 0; i < 90000; i++) {
    const x = Math.floor(r() * S), y = Math.floor(r() * S), k = (r() - 0.5) * 2, rad = 1 + Math.floor(r() * 2);
    for (let dy = -rad; dy <= rad; dy++) for (let dx = -rad; dx <= rad; dx++)
      if (dx * dx + dy * dy <= rad * rad) gran[((y + dy + S) % S) * S + ((x + dx + S) % S)] = k;
  }
  const color = canvasTex(S, S, (u, v, x, y) => {
    const g = gran[y * S + x], m = fbm2(u * 6, v * 6, 4, 3) * 12;
    return [clamp(168 + g * 34 + m), clamp(62 + g * 16 + m * 0.4), clamp(46 + g * 12 + m * 0.3)];
  }, true);
  const bump = canvasTex(S, S, (u, v, x, y) => {
    const h = 128 + gran[y * S + x] * 70 + fbm2(u * 40, v * 40, 8, 2) * 20;
    return [clamp(h), clamp(h), clamp(h)];
  }, false);
  const rough = canvasTex(256, 256, (u, v) => [0, clamp(205 + fbm2(u * 5, v * 5, 9, 3) * 40), 0], false);
  return {color, bump, rough};
};

// Infield grass seen at a grazing angle: mown stripes along the straight, clumps, a few bare spots.
export const grassTex = () => {
  const color = canvasTex(512, 512, (u, v) => {
    const stripe = Math.floor(u * 4) % 2 ? 8 : -8, n = fbm2(u * 30, v * 30, 12, 4) * 18, f = fbm2(u * 200, v * 200, 13, 2) * 14;
    return [clamp(40 + n * 0.6 + f * 0.5 + stripe * 0.4), clamp(78 + n + f + stripe), clamp(30 + n * 0.4 + f * 0.3)];
    return [clamp(64 + n + f * 0.6 + stripe * 0.5), clamp(104 + n + f + stripe), clamp(38 + n * 0.5 + f * 0.4)];
  }, true);
  return {color};
};

// Stadium seats: rows of blue plastic seats with a few empty-grey gaps and the odd spectator, read
// from 30-150 m away (one tile = 4 rows x 20 seats).
export const seatTex = () => {
  const r = rng(21), W = 512, H = 128;
  const seat: [number, number, number][] = [];
  for (let i = 0; i < 80; i++) seat.push(r() < 0.12 ? [180 + r() * 60, 120 + r() * 60, 90 + r() * 60] : [24 + r() * 14, 70 + r() * 20, 140 + r() * 30]);
  return canvasTex(W, H, (u, v) => {
    const row = Math.floor(v * 4), col = Math.floor(u * 20), lu = (u * 20) % 1, lv = (v * 4) % 1;
    if (lv > 0.72) return [70, 70, 74]; // concrete step
    if (lu < 0.08 || lu > 0.92) return [52, 54, 60];
    const c = seat[(row * 20 + col) % 80], s = lv < 0.3 ? 0.75 : 1; // back rest darker
    return [clamp(c[0] * s), clamp(c[1] * s), clamp(c[2] * s)];
  }, true);
};
