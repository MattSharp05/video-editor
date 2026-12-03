// Where everything is, as pure functions of time (shared by the 3D scene, the overlays and the sound).
import * as THREE from 'three';
import {random} from 'remotion';
import {T, ramp} from './timeline';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const GATE = V(0, 0, -1.5);           // the station's middle arch
export const SPOT = V(0.55, 0, -0.45);        // where he waits (and where the statue stands)
export const FACE_GATE = Math.atan2(GATE.x - SPOT.x, GATE.z - SPOT.z) + 0.55; // a little turned toward camera
export const lerpAng = (a: number, b: number, k: number) => a + (Math.atan2(Math.sin(b - a), Math.cos(b - a))) * k;

// light state per beat: 0 night-warm, morning, evening, dusk, cold, summer, today
export const light = (t: number) => {
  const morning = ramp(t, T.morning - 0.3, T.morning + 0.4) * (1 - ramp(t, T.evening - 0.4, T.evening + 0.2));
  const cold = ramp(t, T.but - 0.2, T.but + 0.6) * (1 - ramp(t, T.people - 0.3, T.people + 1.2));
  const summer = ramp(t, T.summer - 0.1, T.summer + 0.25) * (1 - ramp(t, T.more + 0.2, T.more + 0.8));
  const dim = ramp(t, T.never - 0.2, T.never + 0.8) * (1 - ramp(t, T.people, T.people + 1.2));
  // the amber pool around him: forms on "ten years", dims at "never came back", shrinks in the cold, rises into bronze
  const pool = ramp(t, T.ten - 0.2, T.ten + 0.5) * (1 - 0.35 * morning) * (1 - 0.45 * dim) * (1 + 0.6 * ramp(t, T.built - 0.3, T.built + 0.4) * (1 - ramp(t, T.where + 0.4, T.today)));
  const poolR = 0.75 - 0.32 * cold + 0.15 * ramp(t, T.today, T.today + 1);
  const rain = ramp(t, T.rain - 0.15, T.rain + 0.1) * (1 - ramp(t, T.snow - 0.15, T.snow + 0.05));
  const snow = ramp(t, T.snow - 0.1, T.snow + 0.15) * (1 - ramp(t, T.summer - 0.1, T.summer + 0.1));
  const city = ramp(t, T.today - 0.3, T.today + 0.8);
  return {morning, cold, summer, dim, pool, poolR, rain, snow, city};
};

// The dog: position, facing, pose (0 sit .. 1 stand), walk phase, tail wag phase, bronze front height
const WALK_FROM = V(-1.0, 0, 1.1);
export const walkPath = (u: number) => V(WALK_FROM.x + (SPOT.x - WALK_FROM.x) * u, 0, WALK_FROM.z + (SPOT.z - WALK_FROM.z) * u + 0.25 * Math.sin(Math.PI * u));
export const WALK_END = () => T.ten + 0.2;
export const HOME = V(2.7, 0, 0.1);
export const dogAt = (t: number) => {
  let pos = SPOT.clone(), rot = FACE_GATE, stand = 0, walk = 0, wag = 0;
  const we = WALK_END();
  if (t < we + 0.6) {
    const u = ramp(t, -0.4, we) * 0.85 + Math.min(1, Math.max(0, t / we)) * 0.15;
    pos = walkPath(Math.min(1, u)); const d = walkPath(Math.min(1, u + 0.02)).sub(walkPath(Math.max(0, u - 0.02)));
    rot = lerpAng(Math.atan2(d.x, d.z), FACE_GATE, ramp(t, we - 0.3, we + 0.4));
    stand = 1 - ramp(t, we, we + 0.5); walk = 1 - ramp(t, we - 0.3, we + 0.1);
  }
  // l04: he stands when Ueno comes out, wags, they walk home together (toward camera, right)
  if (t > T.walkHome - 0.6 && t < T.then) {
    stand = ramp(t, T.walkHome - 0.6, T.walkHome - 0.1);
    const u = ramp(t, T.walkHome + 0.2, T.then + 0.6);
    const dir = Math.atan2(HOME.x - SPOT.x, HOME.z - SPOT.z);
    rot = lerpAng(FACE_GATE, dir, ramp(t, T.walkHome, T.walkHome + 0.4));
    pos = SPOT.clone().lerp(HOME, u); walk = ramp(t, T.walkHome + 0.1, T.walkHome + 0.3);
  }
  // wag: happy at evening, slowing to still in 1925
  const wagAmt = (ramp(t, T.evening, T.evening + 0.4) * (1 - ramp(t, T.then, T.then + 0.01)) + ramp(t, T.then, T.then + 0.01) * (1 - ramp(t, T.died, T.never + 0.4)));
  wag = Math.sin(t * 14) * wagAmt * 1.6;
  // head turns toward each passing commuter in 1925 (searching), then back
  const search = ramp(t, T.then + 0.3, T.then + 0.6) * (1 - ramp(t, T.never + 0.2, T.never + 0.8));
  const look = search * 0.35 * Math.sin((t - T.then) * 3.2);
  const lift = plinthAt(t) * PLINTH_H;
  pos.y += lift;
  return {pos, rot, stand, walk, ph: t * 13, wag, look};
};
export const PLINTH_H = 0.3;
export const plinthAt = (t: number) => ramp(t, T.built - 0.1, T.built + 0.9);
// bronze front: climbs from the plinth up to the ears (metres above the dog's floor)
export const bronzeAt = (t: number) => ramp(t, T.built + 0.1, T.where + 0.7) * 0.95;

// Ueno: a faceless figurine with a bowler hat
export const uenoAt = (t: number) => {
  const side = SPOT.clone().add(V(-0.55, 0, -0.2));
  if (t < T.morning) { const k = ramp(t, T.name - 0.9, T.name + 0.3); return {pos: side.clone().add(V(-1.8 * (1 - k), 0, 0.6 * (1 - k))), rot: k < 0.95 ? Math.atan2(1.8, -0.6) : FACE_GATE - 0.5, o: t > T.name - 0.9 ? 1 : 0, walk: k > 0 && k < 1 ? 1 : 0}; }
  if (t < T.evening) { // walks into the gate
    const u = ramp(t, T.morning + 0.2, T.train + 0.3);
    const p = side.clone().lerp(GATE.clone().add(V(0, 0, -0.25)), u);
    const d = GATE.clone().sub(side);
    return {pos: p, rot: Math.atan2(d.x, d.z), o: t < T.train + 0.3 ? 1 : 0, walk: u > 0 && u < 1 ? 1 : 0};
  }
  if (t < T.then) { // comes out on "walk him home", then walks home beside the dog
    const out = ramp(t, T.walkHome - 1.0, T.walkHome - 0.1);
    const p = GATE.clone().add(V(0, 0, -0.2)).lerp(SPOT.clone().add(V(-0.35, 0, 0.15)), out);
    const u = ramp(t, T.walkHome + 0.2, T.then + 0.6);
    p.lerp(HOME.clone().add(V(-0.4, 0, 0.1)), u);
    const d = u > 0.001 ? HOME.clone().sub(SPOT) : SPOT.clone().sub(GATE);
    return {pos: p, rot: Math.atan2(d.x, d.z), o: t > T.walkHome - 1.0 ? 1 : 0, walk: 1};
  }
  return {pos: side, rot: 0, o: 0, walk: 0};
};

// Commuters: faceless figurines streaming out of the gate (l04, l05), standing to look (l08), gathering (l09)
export const N_PEOPLE = 18;
export const PEOPLE = Array.from({length: N_PEOPLE}, (_, i) => {
  const a = -1.55 + 1.75 * random(`pa${i}`);
  return {
    out: V(GATE.x + Math.sin(a) * 4.2, 0, GATE.z + Math.cos(a) * 4.2 + 0.4), lane: (random(`pl${i}`) - 0.5) * 0.7,
    d0: random(`pd${i}`), d1: random(`pe${i}`), sp: 0.85 + 0.3 * random(`ps${i}`), tone: random(`pt${i}`), hat: random(`ph${i}`) > 0.5,
    ring: (i / N_PEOPLE) * Math.PI * 2 + 0.3 * random(`pr${i}`), rr: 1.15 + 0.5 * random(`pq${i}`),
  };
});
const stream = (q: (typeof PEOPLE)[number], t: number, t0: number, span: number) => {
  const st = t0 + q.d0 * span, u = (t - st) / (2.6 / q.sp);
  if (u <= 0 || u >= 1) return null;
  const start = GATE.clone().add(V(q.lane * 0.5, 0, -0.25));
  // they pass around the dog's spot, never through it
  const p = start.clone().lerp(q.out, u);
  const away = p.clone().sub(SPOT); away.y = 0; const dd = away.length();
  if (dd < 0.72) p.add(away.normalize().multiplyScalar(0.72 - dd));
  const d = q.out.clone().sub(start);
  return {pos: p, rot: Math.atan2(d.x, d.z), o: 1, walk: 1};
};
export const personAt = (i: number, t: number) => {
  const q = PEOPLE[i];
  if (t > T.evening && t < T.walkHome + 0.4) { const s = stream(q, t, T.evening - 0.2, T.walkHome - T.evening - 0.6); if (s) return s; }
  if (t > T.then && t < T.but) { const s = stream(q, t, T.then - 0.1, T.never - T.then + 0.4); if (s) return s; }
  if (t > T.people - 0.3 && t < T.today) { // they stop around him and turn to look
    const ap = ramp(t, T.people - 0.4 + q.d0 * 0.6, T.people + 0.4 + q.d0 * 0.6);
    // they gather behind him, then walk back into the station as the plinth rises (no fades: they exit through the arches)
    const a = Math.PI + (q.ring - Math.PI) * 0.4, r = q.rr + 0.4 + 1.2 * (1 - ap);
    const p = SPOT.clone().add(V(Math.sin(a) * r, 0, Math.cos(a) * r));
    if (p.z < GATE.z + 0.3) p.z = GATE.z + 0.3 + 0.25 * q.tone;
    const lv = ramp(t, T.built - 0.2 + q.d1 * 0.4, T.built + 1.0 + q.d1 * 0.4);
    const exit = GATE.clone().add(V((q.lane - 0.0) * 1.6, 0, -0.5));
    p.lerp(exit, lv);
    const d = lv > 0.01 ? exit.clone().sub(p) : SPOT.clone().sub(p);
    const o = (ap > 0.001 ? 1 : 0) * (p.z > GATE.z - 0.15 ? 1 : 0);
    return {pos: p, rot: Math.atan2(d.x, d.z), o, walk: (ap > 0 && ap < 1) || (lv > 0 && lv < 1) ? 1 : 0};
  }
  if (t >= T.today && t < T.famous + 1.25) { // today: they arrive from all over and meet at the statue
    const a = q.ring, far = 3.4 + q.d1 * 1.5, near = 0.95 + 0.45 * q.tone;
    const u = ramp(t, T.today + q.d0 * 0.9, T.today + q.d0 * 0.9 + 1.6);
    const r = far + (near - far) * u;
    const p = SPOT.clone().add(V(Math.sin(a) * r, 0, Math.cos(a) * r));
    const d = SPOT.clone().sub(p);
    return {pos: p, rot: Math.atan2(d.x, d.z) + (u >= 1 ? (q.tone - 0.5) * 2 : 0), o: (u > 0.001 ? 1 : 0) * (t < T.famous + 1.0 ? 1 : 0), walk: u > 0 && u < 1 ? 1 : 0};
  }
  return null;
};

// paw prints: the walk in (l01), then one print-pair per evening, piling up around his spot (l06-l07)
export const N_DAYS = 3100;
export const daysAt = (t: number) => Math.floor(N_DAYS * Math.pow(ramp(t, T.but + 0.2, T.people - 0.2), 1.4));
export const PRINTS = Array.from({length: N_DAYS}, (_, i) => {
  const a = random(`ka${i}`) * Math.PI * 2, r = 0.42 + Math.pow(random(`kr${i}`), 0.6) * 2.4;
  return {x: SPOT.x + Math.sin(a) * r, z: SPOT.z + Math.cos(a) * r * 0.9, rot: a + Math.PI + (random(`ko${i}`) - 0.5) * 0.6};
});
export const WALK_PRINTS = Array.from({length: 26}, (_, i) => {
  const u = i / 26, p = walkPath(u), q = walkPath(Math.min(1, u + 0.01)), d = q.sub(p);
  const rot = Math.atan2(d.x, d.z), side = i % 2 ? 1 : -1;
  return {x: p.x + Math.cos(rot) * 0.06 * side, z: p.z - Math.sin(rot) * 0.06 * side, rot, u};
});

// the clock: hour angle (radians, clockwise from 12)
export const clockAt = (t: number) => {
  let h = 18; // evening
  if (t >= T.morning && t < T.evening) h = 8 + (t - T.morning) * 0.05;
  else if (t >= T.evening) h = 18 + (t - T.evening) * 0.05;
  if (t > T.but) h += Math.pow(Math.max(0, Math.min(t, T.people) - T.but), 1.5) * 9; // days fly by
  return h;
};
