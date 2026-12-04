// A procedural glossy lemming figurine (Norway lemming colours: black head and shoulders, orange-brown back, cream
// belly). Scene units: about 0.3 long. Built once per instance; pose() sets it per frame. Faces +z in local space.
import * as THREE from 'three';

export type LPose = {
  pos: THREE.Vector3; yaw: number;
  hop: number;    // gait phase (radians); feet shuffle and body bobs when moving
  move: number;   // 0 still .. 1 scurrying
  tilt: number;   // pitch (radians): tumbling, sniffing (negative = nose down)
  roll: number;   // roll (radians): tumbling
  sc: number;     // scale (0 = hidden)
  sink: number;   // 0..1 how far under the water (fades the figurine)
};

const phys = (env: THREE.Texture, c: string, r: number, extra: Partial<THREE.MeshPhysicalMaterialParameters> = {}) =>
  new THREE.MeshPhysicalMaterial({color: c, roughness: r, clearcoat: 1, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 1.2, ...extra});

export const lemmingMats = (env: THREE.Texture) => ({
  coat: phys(env, '#7e4620', 0.4, {sheen: 1, sheenColor: new THREE.Color('#ffb060'), sheenRoughness: 0.35}),
  dark: phys(env, '#1c1410', 0.3, {sheen: 1, sheenColor: new THREE.Color('#8a6038'), sheenRoughness: 0.4}),
  belly: phys(env, '#ecd9b8', 0.32),
  pink: phys(env, '#d79a84', 0.35),
  eye: phys(env, '#050302', 0.04, {envMapIntensity: 2.2}),
});
type Mats = ReturnType<typeof lemmingMats>;

const S = new THREE.SphereGeometry(1, 28, 20);
export const makeLemming = (m: Mats) => {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const add = (mat: THREE.Material, sx: number, sy: number, sz: number, x: number, y: number, z: number, parent: THREE.Object3D = body) => {
    const o = new THREE.Mesh(S, mat); o.scale.set(sx, sy, sz); o.position.set(x, y, z); parent.add(o); return o; };
  add(m.coat, 0.1, 0.088, 0.145, 0, 0.1, -0.02);            // body
  add(m.belly, 0.085, 0.05, 0.12, 0, 0.065, 0.0);          // belly
  add(m.dark, 0.082, 0.07, 0.07, 0, 0.13, 0.08);           // shoulders (dark saddle)
  const head = new THREE.Group(); head.position.set(0, 0.12, 0.14); body.add(head);
  add(m.dark, 0.074, 0.068, 0.075, 0, 0, 0, head);           // head
  add(m.coat, 0.045, 0.035, 0.04, 0, -0.012, 0.055, head);  // muzzle
  add(m.pink, 0.012, 0.01, 0.01, 0, -0.005, 0.093, head);   // nose
  [-1, 1].forEach((s) => {
    add(m.eye, 0.014, 0.014, 0.014, 0.042 * s, 0.015, 0.045, head);
    add(m.coat, 0.022, 0.02, 0.012, 0.045 * s, 0.05, -0.01, head);   // ears
  });
  add(m.coat, 0.02, 0.015, 0.03, 0, 0.09, -0.17);           // stub tail
  const feet = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([sx, sz]) => add(m.pink, 0.024, 0.014, 0.034, 0.06 * sx, 0.012, 0.07 * sz, g));
  const pose = (p: LPose) => {
    g.visible = p.sc > 0.01;
    g.position.copy(p.pos); g.rotation.set(0, p.yaw, 0); g.scale.setScalar(Math.max(0.001, p.sc));
    const bob = p.move * Math.abs(Math.sin(p.hop)) * 0.035;
    body.position.set(0, bob, 0); body.rotation.set(-p.tilt + 0.1 * p.move * Math.sin(p.hop * 2), 0, p.roll);
    head.rotation.set(0.15 * Math.sin(p.hop * 0.5 + 1) * (1 - p.move), 0.2 * Math.sin(p.hop * 0.3), 0);
    feet.forEach((f, i) => { const ph = p.hop + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI / 2 : 0);
      f.position.z = (i < 2 ? 0.07 : -0.07) + 0.04 * p.move * Math.cos(ph); f.position.y = 0.012 + 0.025 * p.move * Math.max(0, Math.sin(ph)); f.visible = p.roll === 0; });
  };
  return {group: g, pose};
};
