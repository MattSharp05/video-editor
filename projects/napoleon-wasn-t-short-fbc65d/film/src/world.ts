// Where everything is. 1 unit = 1 m on the measuring stage.
//  STAGE at the origin: the figurine (head top at 1.69 m), the measuring stick beside it, the average men who slide in.
//  RULERS at R: two rulers standing upright side by side, 10x life size (1 French inch = 0.2707 units).
//  CARTOON at C: a paper cartoon card on a little gold easel.
import * as THREE from 'three';

export const NAP_H = 1.69;                 // Napoleon's height (head top), metres
export const AVG_H = 1.65;                 // average French man c. 1800
export const STICK = new THREE.Vector3(0.36, 0, 0.05);   // the measuring stick's foot
export const STICK_H = 2.05;
export const MEN = [                       // the lineup: x and height of each grey figurine (avg ~1.65)
  {x: -0.9, h: 1.63}, {x: -0.46, h: 1.66}, {x: 0.8, h: 1.64}, {x: 1.24, h: 1.67},
];
export const R = new THREE.Vector3(12, 0, 0);
export const PIED = 0.3248 * 10, FOOT = 0.3048 * 10;       // ruler lengths at 10x
export const POUCE = PIED / 12, INCH = FOOT / 12;
export const C = new THREE.Vector3(-12, 0, 0);
export const CARD_W = 1.5, CARD_H = 1.1;

// French and English readings of a height in metres
export const frenchFtIn = (m: number) => { const p = m / 0.02707; return {ft: Math.floor(p / 12), inch: p - 12 * Math.floor(p / 12)}; };
export const englishFtIn = (m: number) => { const p = m / 0.0254; return {ft: Math.floor(p / 12), inch: p - 12 * Math.floor(p / 12)}; };
