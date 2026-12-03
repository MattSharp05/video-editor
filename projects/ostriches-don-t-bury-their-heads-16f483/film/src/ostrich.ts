// A procedural glossy ostrich figurine (1 unit = 1 m, about 2.3 m tall standing). Built once; update() poses it per frame.
// Local frame: feet on y=0 under the hips, facing +z. The visible "backward knee" is the ankle: it points backward.
import * as THREE from 'three';

export type OPose = {
  pos: THREE.Vector3; rot: number;
  down: number;               // 0 head up .. 1 head down at headAt
  headAt: THREE.Vector3;      // world point the head goes to when down
  run: number; ph: number;    // run amount 0..1, gait phase (radians)
  dig: number;                // right foot scraping 0..1
  look: number;               // head yaw wiggle (radians)
  pitch: number;              // body tips forward (radians)
};

const HIP_H = 1.08, UP = 0.56, LO = 0.6;
const phys = (env: THREE.Texture, c: string, r: number, extra: Partial<THREE.MeshPhysicalMaterialParameters> = {}) =>
  new THREE.MeshPhysicalMaterial({color: c, roughness: r, clearcoat: 1, clearcoatRoughness: 0.12, envMap: env, envMapIntensity: 1.1, ...extra});
const Y = new THREE.Vector3(0, 1, 0);
// orient a unit-height capsule/cylinder between two points
const seg = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, r: number, len0 = 1) => {
  const d = b.clone().sub(a), L = d.length();
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(Y, d.normalize());
  m.scale.set(r, L / len0, r);
};

export const makeOstrich = (env: THREE.Texture) => {
  const black = phys(env, '#1a1411', 0.32, {sheen: 1, sheenColor: new THREE.Color('#7a5530'), sheenRoughness: 0.4});
  const white = phys(env, '#f1e7d6', 0.3);
  const skin = phys(env, '#c9967c', 0.38);
  const beakM = phys(env, '#e0b47a', 0.28);
  const eyeM = phys(env, '#060403', 0.05, {envMapIntensity: 2});
  const g = new THREE.Group();
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, parent: THREE.Object3D = g) => { const x = new THREE.Mesh(geo, m); parent.add(x); return x; };

  const torso = new THREE.Group(); g.add(torso);
  const body = add(new THREE.SphereGeometry(1, 48, 32), black, torso); body.scale.set(0.42, 0.37, 0.66); body.position.set(0, HIP_H + 0.2, -0.05);
  // wings folded on the sides, white plumes at the tips and the tail
  [-1, 1].forEach((s) => {
    const w = add(new THREE.SphereGeometry(1, 32, 20), black, torso); w.scale.set(0.09, 0.27, 0.5); w.position.set(0.36 * s, HIP_H + 0.24, -0.1); w.rotation.set(0.25, 0, 0.1 * s);
    for (let k = 0; k < 4; k++) { const p = add(new THREE.SphereGeometry(1, 20, 14), white, torso); const r = 0.1 - k * 0.012; p.scale.set(r * 0.8, r, r * 1.3); p.position.set(0.37 * s, HIP_H + 0.12 + k * 0.05, -0.52 - k * 0.06); }
  });
  for (let k = 0; k < 7; k++) { const p = add(new THREE.SphereGeometry(1, 20, 14), white, torso); const r = 0.1 + (k % 3) * 0.025;
    p.scale.set(r, r, r * 1.2); p.position.set((k - 3) * 0.075, HIP_H + 0.34 + Math.sin(k * 1.7) * 0.05, -0.68 - Math.abs(k - 3) * -0.02); }
  // neck: a tube along a curve, rebuilt per frame; collar where it leaves the body
  const neck = new THREE.Mesh(new THREE.BufferGeometry(), skin); g.add(neck);
  const collar = add(new THREE.SphereGeometry(1, 24, 18), black, torso); collar.scale.set(0.15, 0.17, 0.15); collar.position.set(0, HIP_H + 0.42, 0.42);
  // head: beak along +z
  const head = new THREE.Group(); g.add(head);
  const skull = add(new THREE.SphereGeometry(1, 28, 20), skin, head); skull.scale.set(0.07, 0.064, 0.085);
  const beak = add(new THREE.SphereGeometry(1, 24, 14), beakM, head); beak.scale.set(0.04, 0.022, 0.1); beak.position.set(0, -0.012, 0.09);
  [-1, 1].forEach((s) => { const e = add(new THREE.SphereGeometry(0.024, 16, 12), eyeM, head); e.position.set(0.055 * s, 0.015, 0.02); });
  const tuft = add(new THREE.SphereGeometry(1, 16, 12), white, head); tuft.scale.set(0.05, 0.03, 0.05); tuft.position.set(0, 0.055, -0.02);
  // legs
  const capsule = new THREE.CapsuleGeometry(1, 1, 6, 14);
  const legs = [-1, 1].map((s) => ({s,
    thigh: add(new THREE.SphereGeometry(1, 24, 16), skin), up: add(capsule, skin), lo: add(capsule, skin), joint: add(new THREE.SphereGeometry(1, 16, 12), skin),
    toe: add(capsule, skin), toe2: add(capsule, skin)}));

  const local = (p: THREE.Vector3) => g.worldToLocal(p.clone());
  const update = (p: OPose, t: number) => {
    g.position.copy(p.pos); g.rotation.set(0, p.rot, 0); g.updateMatrixWorld(true);
    const bob = p.run * Math.abs(Math.sin(p.ph)) * 0.08;
    torso.position.set(0, bob, 0); torso.rotation.set(p.pitch + 0.12 * p.run, 0, 0);
    // legs: feet from the gait, ankle joint bent backward (2-bone IK)
    legs.forEach((L) => {
      const hip = new THREE.Vector3(0.17 * L.s, HIP_H + bob, 0.02);
      const ph = p.ph + (L.s > 0 ? 0 : Math.PI), stride = 0.95 * p.run;
      let foot = new THREE.Vector3(0.17 * L.s, 0, 0.05 + stride * Math.cos(ph));
      foot.y = Math.max(0, Math.sin(ph)) * 0.45 * p.run;
      if (L.s > 0 && p.dig > 0) { const k = (t * 3.2) % 1; foot.z = 0.25 - 0.75 * k; foot.y = (k > 0.7 ? Math.sin((k - 0.7) / 0.3 * Math.PI) * 0.22 : 0.0) * p.dig; foot.z = 0.05 + (foot.z - 0.05) * p.dig; }
      const d = Math.min(foot.distanceTo(hip), UP + LO - 0.02), dir = foot.clone().sub(hip).normalize();
      foot = hip.clone().addScaledVector(dir, d);
      const a = (UP * UP - LO * LO + d * d) / (2 * d), h = Math.sqrt(Math.max(0, UP * UP - a * a));
      const back = new THREE.Vector3(0, 0, -1); back.addScaledVector(dir, -back.dot(dir)).normalize();
      const knee = hip.clone().addScaledVector(dir, a).addScaledVector(back, h);
      L.thigh.position.copy(hip).add(new THREE.Vector3(0, 0.08, 0)); L.thigh.scale.set(0.11, 0.17, 0.13);
      seg(L.up, hip, knee, 0.05); seg(L.lo, knee, foot.clone().add(new THREE.Vector3(0, 0.04, 0)), 0.04);
      L.joint.position.copy(knee); L.joint.scale.setScalar(0.06);
      seg(L.toe, foot.clone().add(new THREE.Vector3(0, 0.03, 0)), foot.clone().add(new THREE.Vector3(0.01 * L.s, 0.02, 0.2)), 0.035);
      seg(L.toe2, foot.clone().add(new THREE.Vector3(0, 0.03, 0)), foot.clone().add(new THREE.Vector3(0.07 * L.s, 0.02, 0.13)), 0.025);
    });
    // neck: from the collar to the head, S-curve up, arch over when down
    const n0 = new THREE.Vector3(0, HIP_H + 0.42 + bob, 0.42).applyAxisAngle(new THREE.Vector3(1, 0, 0), 0).applyEuler(torso.rotation);
    n0.y += 0; const k = p.down;
    const upH = new THREE.Vector3(Math.sin(p.look) * 0.05, 2.22 + bob - 0.25 * p.run, 0.62 + 0.35 * p.run);
    const dnH = local(p.headAt);
    const H = upH.clone().lerp(dnH, k);
    const p1 = n0.clone().add(new THREE.Vector3(0, 0.3 * (1 - k) + 0.18 * k, 0.04 + 0.22 * k));
    const p2 = n0.clone().lerp(H, 0.62).add(new THREE.Vector3(0, -0.06 * (1 - k) + 0.32 * k * (1 - 0.3 * k), -0.04 * (1 - k) + 0.05 * k));
    const curve = new THREE.CatmullRomCurve3([n0, p1, p2, H]);
    neck.geometry.dispose(); neck.geometry = new THREE.TubeGeometry(curve, 40, 0.048, 12, false);
    // head looks along the neck's end when down, level and forward when up
    const tan = curve.getTangent(1);
    const fwd = new THREE.Vector3(Math.sin(p.look), -0.1, Math.cos(p.look)).normalize();
    const dirH = fwd.lerp(tan, Math.min(1, k * 1.2)).normalize();
    head.position.copy(H).addScaledVector(dirH, 0.03);
    head.lookAt(g.localToWorld(H.clone().addScaledVector(dirH, 1)));
    const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(head.matrixWorld));
    void q;
  };
  return {group: g, update, HIP_H};
};
