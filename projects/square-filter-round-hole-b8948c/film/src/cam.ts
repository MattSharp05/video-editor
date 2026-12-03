// The camera as a pure function of time, one rig per shot (kit shots()); no spline runs across a CUT.
import * as THREE from 'three';
import {shots, type CamPose} from './kit/motion/camera';
import {T, DUR_S} from './timeline';
import {FPS} from './lib';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const f = (s: number) => s * FPS;
// world anchors: each shot has its own set, far apart so nothing leaks between them
export const STAGE = V(0, 0, 0);
export const SPACE = V(0, 0, -5000);     // the docked stack's centre
export const CABIN = V(5000, 0, 0);
export const HOME = V(-5000, 0, 0);
const S = SPACE, C = CABIN, H = HOME;
const rig = shots([
  {at: 0, keys: [
    {at: 0, pos: V(0.5, 2.7, 9.6), look: V(0.1, 0.8, 0), mm: 31},
    {at: f(T.save), pos: V(-0.5, 2.4, 8.6), look: V(0.0, 0.9, 0), mm: 32},
    {at: f(T.space), pos: V(-1.2, 2.2, 7.9), look: V(-0.1, 1.0, 0), mm: 33},
  ]},
  {at: f(T.space), keys: [
    {at: f(T.space), pos: S.clone().add(V(8, 6, 78)), look: S.clone().add(V(-1, -3, 0)), mm: 30},
    {at: f(T.blew), pos: S.clone().add(V(5, 4, 50)), look: S.clone().add(V(-1, -1, 0)), mm: 30},
    {at: f(T.crew), pos: S.clone().add(V(3, 4, 42)), look: S.clone().add(V(0, 0, 0)), mm: 30},
    {at: f(T.built), pos: S.clone().add(V(-6, 6, 34)), look: S.clone().add(V(1, 2, 0)), mm: 32},
    {at: f(T.cabin), pos: S.clone().add(V(-10, 7, 28)), look: S.clone().add(V(2, 3, 0)), mm: 34},
  ]},
  {at: f(T.cabin), keys: [
    {at: f(T.cabin), pos: C.clone().add(V(0.4, 3.0, 5.6)), look: C.clone().add(V(0, 2.4, -2)), mm: 22},
    {at: f(T.socket), pos: C.clone().add(V(-0.6, 3.4, 4.4)), look: C.clone().add(V(0, 3.0, -2)), mm: 22},
  ]},
  {at: f(T.socket), keys: [
    {at: f(T.socket), pos: V(5.2, 6.8, 8.4), look: V(0, 1.2, 0), mm: 38},
    {at: f(T.round), pos: V(3.8, 5.8, 7.6), look: V(0, 1.4, 0), mm: 34},
    {at: f(T.table), pos: V(3.0, 5.2, 7.0), look: V(0, 1.2, 0), mm: 36},
  ]},
  {at: f(T.table), keys: [
    {at: f(T.table), pos: V(5.5, 11.5, 8.5), look: V(0, 0, -0.2), mm: 32},
    {at: f(T.build), pos: V(-5.5, 10.5, 8.0), look: V(0, 0, -0.2), mm: 34},
  ]},
  {at: f(T.build), keys: [
    {at: f(T.build), pos: V(4.2, 4.6, 8.8), look: V(0, 1.7, 0), mm: 38},
    {at: f(T.drain), pos: V(-2.6, 4.0, 8.2), look: V(0, 1.6, 0), mm: 40},
  ]},
  {at: f(T.drain), keys: [
    {at: f(T.drain), pos: C.clone().add(V(0.6, 3.1, 4.4)), look: C.clone().add(V(-3.8, 2.3, 0.3)), mm: 22},
    {at: f(T.home), pos: C.clone().add(V(0.1, 3.0, 4.0)), look: C.clone().add(V(-3.8, 2.2, 0.3)), mm: 23},
  ]},
  {at: f(T.home), keys: [
    {at: f(T.home), pos: H.clone().add(V(0, 15, 60)), look: H.clone().add(V(0, 25, 0)), mm: 30},
    {at: f(DUR_S), pos: H.clone().add(V(-5, 12, 54)), look: H.clone().add(V(0, 21, 0)), mm: 31},
  ]},
]);
export const camAt = (t: number): CamPose => rig(f(t));
const cam = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.05, 6000);
export const setCam = (c: THREE.PerspectiveCamera, p: CamPose) => {
  c.filmGauge = 36; c.setFocalLength(p.mm); c.position.copy(p.pos); c.up.set(0, 1, 0); c.lookAt(p.look); c.updateMatrixWorld(); c.updateProjectionMatrix();
};
export const project = (t: number, p: THREE.Vector3) => {
  setCam(cam, camAt(t)); const q = p.clone().project(cam);
  return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
