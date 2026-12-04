// Constructors for the film's objects: the figurine (lathe, vertex-coloured), the bicorne, the measuring stick's two
// faces, the rulers' faces and the cartoon card, all drawn in code.
import * as THREE from 'three';
import {NAP_H, STICK_H, PIED, FOOT, POUCE, INCH, CARD_W, CARD_H} from './world';

// --- figurine: built at Napoleon's height (head top 1.69); others are scaled uniformly ---
const PROFILE: [number, number][] = [
  [0.0, 0], [0.2, 0], [0.205, 0.03], [0.2, 0.06], [0.15, 0.075], [0.125, 0.11], [0.115, 0.3], [0.118, 0.5],
  [0.14, 0.7], [0.175, 0.76], [0.2, 0.86], [0.205, 1.0], [0.195, 1.15], [0.205, 1.3], [0.215, 1.37], [0.19, 1.43],
  [0.11, 1.47], [0.055, 1.49], [0.05, 1.52], [0.0, 1.52],
];
const HEAD_R = 0.1, HEAD_Y = NAP_H - HEAD_R;
type Palette = {base: string; legs: string; coat: string; belt: string};
export const NAP_PAL: Palette = {base: '#1a120c', legs: '#ece4d4', coat: '#1d2c58', belt: '#e0b050'};
export const MAN_PAL: Palette = {base: '#4a4540', legs: '#8f8a84', coat: '#77726c', belt: '#8a847c'};
export const figureGeo = (pal: Palette) => {
  const g = new THREE.LatheGeometry(PROFILE.map(([r, y]) => new THREE.Vector2(r, y)), 64);
  const pos = g.attributes.position, col = new Float32Array(pos.count * 3), c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    c.set(y < 0.075 ? pal.base : y < 0.72 ? pal.legs : y < 0.78 ? pal.belt : pal.coat);
    col.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.computeVertexNormals();
  g.rotateY(Math.PI);   // the lathe's seam to the back
  return g;
};
export const HEAD = {r: HEAD_R, y: HEAD_Y};
export const ARM = {r: 0.048, len: 0.52, x: 0.225, y: 1.12};

// the bicorne, worn sideways: a half-disc arch seen from the front, black with a gold trim and a cockade
export const hatGeo = () => {
  const g = new THREE.CylinderGeometry(0.2, 0.2, 0.15, 48, 1, false, -Math.PI / 2, Math.PI);
  g.rotateX(Math.PI / 2); g.scale(1, 0.62, 1);
  g.computeBoundingBox(); if (g.boundingBox!.max.y < 0.05) g.rotateZ(Math.PI);   // arch up, flat brim down
  return g;
};
export const HAT_Y = NAP_H - 0.03;
export const hatTrimGeo = () => {
  const g = new THREE.TorusGeometry(0.2, 0.011, 8, 48, Math.PI);
  g.scale(1, 0.62, 1);
  return g;
};

// --- canvases ---
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const FONT = "'Hanken Grotesk', sans-serif";

// the measuring stick's face: ticks every small unit (pouce or inch), a long tick and number every foot
export const stickFace = (kind: 'fr' | 'en') => {
  const W = 256, H = 4096, c = canvas(W, H), x = c.getContext('2d')!;
  const fr = kind === 'fr';
  x.fillStyle = fr ? '#2a1a10' : '#e9e2d4'; x.fillRect(0, 0, W, H);
  const ink = fr ? '#ffcf70' : '#1a1410';
  const unit = fr ? 0.02707 : 0.0254, pxm = H / STICK_H;
  x.fillStyle = ink; x.strokeStyle = ink;
  for (let i = 0; i * unit <= STICK_H; i++) {
    const y = H - i * unit * pxm, big = i % 12 === 0;
    x.fillRect(0, y - (big ? 5 : 2.5), big ? 150 : i % 6 === 0 ? 95 : 60, big ? 10 : 5);
    if (big && i > 0) { x.font = `800 92px ${FONT}`; x.textAlign = 'center'; x.fillText(String(i / 12), 205, y + 32); }
  }
  x.save(); x.translate(200, H - 60); x.rotate(-Math.PI / 2); x.font = `800 56px ${FONT}`; x.textAlign = 'left';
  x.fillText(fr ? 'FRENCH FEET' : 'ENGLISH FEET', 0, 20); x.restore();
  return tex(c);
};

// a ruler's face, 10x life size and standing upright: one foot (pied or English foot) in small units numbered 0..12
// from the bottom. The French ruler stands on the left with its ticks on its right edge, the English one on the right
// with its ticks on its left edge, so the two scales meet across a small gap.
export const RULER_L = 3.6, RULER_W = 0.36, RULER_0 = 0.12;   // board height, width, height of the 0 mark
export const rulerFace = (kind: 'fr' | 'en') => {
  const W = 460, H = 4608, c = canvas(W, H), x = c.getContext('2d')!;
  const fr = kind === 'fr', len = fr ? PIED : FOOT, step = fr ? POUCE : INCH;
  const pxu = H / RULER_L, y0 = H - RULER_0 * pxu;
  x.fillStyle = fr ? '#2a1a10' : '#cfc5b3'; x.fillRect(0, 0, W, H);
  const ink = fr ? '#ffcf70' : '#1a1410';
  x.fillStyle = ink;
  for (let i = 0; i <= 96; i++) {
    const py = y0 - (i / 8) * step * pxu, k = i % 8 === 0 ? 1 : i % 4 === 0 ? 0.6 : i % 2 === 0 ? 0.42 : 0.28;
    const d = k * W * 0.5;
    x.fillRect(fr ? W - d : 0, py - (k === 1 ? 6 : 3), d, k === 1 ? 12 : 6);
    if (i % 8 === 0) { x.font = `800 ${i ? 110 : 90}px ${FONT}`; x.textAlign = 'center'; x.fillText(String(i / 8), fr ? W * 0.3 : W * 0.7, py + 38); }
  }
  x.save(); x.translate(fr ? W * 0.3 : W * 0.7, y0 - len * pxu - 60); x.rotate(-Math.PI / 2); x.font = `800 72px ${FONT}`; x.textAlign = 'left';
  x.fillText(fr ? 'FRENCH' : 'ENGLISH', 0, 26); x.restore();
  return tex(c);
};

// the cartoon card: an original ink drawing in the manner of a period print (not a copy of one): a giant gentleman
// holding a tiny furious figure in a huge bicorne on his palm. Cream paper, hatching, a ruled border.
export const cartoonCard = () => {
  const W = 1500, H = 1100, c = canvas(W, H), x = c.getContext('2d')!;
  x.fillStyle = '#efe3c8'; x.fillRect(0, 0, W, H);
  // paper tone and foxing
  for (let i = 0; i < 260; i++) { const r = ((i * 9301 + 49297) % 233280) / 233280, s = ((i * 4253 + 1931) % 1000) / 1000;
    x.fillStyle = `rgba(150,110,60,${0.03 + 0.05 * s})`; x.beginPath(); x.arc(r * W, s * H, 6 + 30 * ((r * 7) % 1), 0, 7); x.fill(); }
  x.strokeStyle = '#2b1d12'; x.lineWidth = 6; x.strokeRect(40, 40, W - 80, H - 80); x.lineWidth = 2; x.strokeRect(56, 56, W - 112, H - 112);
  x.lineCap = 'round'; x.lineJoin = 'round';
  const ink = (w: number) => { x.strokeStyle = '#21160d'; x.lineWidth = w; };
  // ground line and hatching
  ink(4); x.beginPath(); x.moveTo(90, 960); x.lineTo(1410, 960); x.stroke();
  ink(2); for (let i = 0; i < 60; i++) { x.beginPath(); x.moveTo(90 + i * 22, 1000); x.lineTo(120 + i * 22, 965); x.stroke(); }
  // the giant: a tall gentleman from the knees up, leaning in, his open palm held out at chest height
  ink(7);
  x.beginPath(); x.moveTo(330, 960); x.bezierCurveTo(300, 760, 310, 560, 350, 430); x.bezierCurveTo(390, 330, 560, 300, 640, 380);
  x.bezierCurveTo(700, 450, 700, 700, 690, 960); x.stroke();                                                    // coat
  x.beginPath(); x.arc(500, 250, 95, 0, Math.PI * 2); x.stroke();                                                // head
  x.beginPath(); x.moveTo(395, 175); x.lineTo(605, 175); x.moveTo(420, 175); x.lineTo(430, 60); x.lineTo(580, 60); x.lineTo(585, 175); x.stroke(); // top hat
  x.beginPath(); x.arc(540, 255, 9, 0, 7); x.fill(); x.beginPath(); x.arc(560, 300, 22, 0.2, 2.6); x.stroke();     // eye, grin
  x.beginPath(); x.moveTo(640, 420); x.bezierCurveTo(760, 470, 830, 520, 900, 560); x.stroke();                   // arm
  x.beginPath(); x.moveTo(890, 540); x.bezierCurveTo(960, 560, 1060, 570, 1120, 555); x.bezierCurveTo(1110, 585, 980, 600, 900, 590); x.stroke(); // palm
  ink(2.5); for (let i = 0; i < 26; i++) { x.beginPath(); x.moveTo(360 + i * 12, 520 + (i % 3) * 8); x.lineTo(340 + i * 12, 940); x.stroke(); } // coat hatching
  // the tiny figure standing on the palm: huge bicorne, stamping, fists up
  const bx = 1030, by = 556;
  ink(5);
  x.beginPath(); x.moveTo(bx - 10, by); x.lineTo(bx - 4, by - 40); x.lineTo(bx + 6, by); x.stroke();            // legs
  x.beginPath(); x.ellipse(bx - 2, by - 58, 16, 22, 0, 0, 7); x.stroke();                                       // body
  x.beginPath(); x.moveTo(bx - 14, by - 66); x.lineTo(bx - 34, by - 92); x.moveTo(bx + 10, by - 66); x.lineTo(bx + 30, by - 94); x.stroke(); // fists up
  x.beginPath(); x.arc(bx - 2, by - 92, 11, 0, 7); x.stroke();                                                 // head
  x.fillStyle = '#21160d'; x.beginPath(); x.ellipse(bx - 2, by - 104, 62, 34, 0, Math.PI, 2 * Math.PI); x.fill(); // the giant bicorne
  // anger marks and a magnifying-glass ring the giant peers through
  ink(3); [[-50, -150], [0, -165], [48, -150]].forEach(([dx, dy]) => { x.beginPath(); x.moveTo(bx + dx, by + dy); x.lineTo(bx + dx * 1.25, by + dy - 26); x.stroke(); });
  ink(6); x.beginPath(); x.arc(760, 300, 70, 0, 7); x.stroke(); x.beginPath(); x.moveTo(710, 350); x.lineTo(660, 420); x.stroke();
  return tex(c);
};
export {CARD_W, CARD_H};
