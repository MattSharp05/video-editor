// A jointed mannequin athlete (no face, no likeness): one rig for every runner in the film.
// Conventions: 1 unit = 1 m, the runner is 1.78 m tall and faces -z (down the track). Inside the rig
// "forward" is local +z and the root is turned by PI. Joint angles in radians:
//   flex > 0 swings a thigh or an upper arm forward; knee > 0 folds the shin back; elbow > 0 folds the
//   forearm forward; lean > 0 tips the torso forward; ankle > 0 points the toe down.
// The rig is grounded every frame: after posing, its lowest point is put on y = 0 (+ `air` in flight),
// so feet and hands never float or sink.
// Joint list (assembly): hip↔pelvis, knee, ankle, shoulder↔chest, elbow, wrist (sphere), neck↔chest.
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';

export type Pose = {
  lean: number; hipY: number; air: number;
  l: {flex: number; knee: number; ankle: number}; r: {flex: number; knee: number; ankle: number};
  la: {flex: number; elbow: number}; ra: {flex: number; elbow: number};
};

const TAU = Math.PI * 2;
// Running cycle at phase p (cycles). `drive` 0..1: 0 = marathon stride, 1 = sprint (higher knees,
// bigger arm swing, more lean).
export const run = (p: number, drive = 0): Pose => {
  const leg = (w: number) => ({
    flex: 0.22 + (0.55 + 0.35 * drive) * Math.sin(w),
    knee: 0.2 + (1.45 + 0.4 * drive) * Math.pow(Math.max(0, Math.cos(w + 0.25)), 1.6),
    ankle: 0.15 + 0.35 * Math.max(0, -Math.sin(w)),
  });
  const w = p * TAU;
  const arm = (v: number) => ({flex: (0.55 + 0.35 * drive) * Math.sin(v), elbow: 1.45 - 0.2 * Math.sin(v)});
  return {
    lean: 0.1 + 0.14 * drive, hipY: 0.94, air: 0.05 * Math.max(0, Math.sin(2 * w)),
    l: leg(w), r: leg(w + Math.PI), la: arm(w + Math.PI), ra: arm(w),
  };
};
// Standing, hands on hips feel: arms slightly out, weight on both feet.
export const stand = (): Pose => ({
  lean: 0.02, hipY: 0.94, air: 0,
  l: {flex: 0.04, knee: 0.08, ankle: 0.04}, r: {flex: -0.04, knee: 0.04, ankle: 0},
  la: {flex: -0.1, elbow: 0.35}, ra: {flex: 0.05, elbow: 0.3},
});
// "Set" in the blocks: hips up, shoulders over the hands, front knee about 90 degrees.
export const blocks = (): Pose => ({
  lean: 1.32, hipY: 0.78, air: 0,
  l: {flex: 1.45, knee: 1.75, ankle: -0.25}, r: {flex: 0.55, knee: 1.15, ankle: -0.35},
  la: {flex: 1.2, elbow: 0}, ra: {flex: 1.2, elbow: 0},
});

const SKIN = '#c9c2b6';
type Look = {kit: string; ghost?: boolean; glow?: number};

const useMats = ({kit, ghost, glow = 0.35}: Look) =>
  useMemo(() => {
    if (ghost) {
      const g = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffffff').multiplyScalar(0.9), transparent: true, opacity: 0.32, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false});
      return {skin: g, joint: g, kit: g, shoe: g};
    }
    const skin = new THREE.MeshPhysicalMaterial({color: SKIN, roughness: 0.42, clearcoat: 0.3, clearcoatRoughness: 0.5});
    const joint = new THREE.MeshPhysicalMaterial({color: '#8d877e', roughness: 0.5});
    const k = new THREE.MeshPhysicalMaterial({color: kit, roughness: 0.55, sheen: 0.4, sheenColor: new THREE.Color(kit), emissive: new THREE.Color(kit), emissiveIntensity: glow});
    const shoe = new THREE.MeshPhysicalMaterial({color: kit, roughness: 0.4, emissive: new THREE.Color(kit), emissiveIntensity: glow * 1.4});
    return {skin, joint, kit: k, shoe};
  }, [kit, ghost, glow]);

const Cap: React.FC<{r: number; len: number; y: number; mat: THREE.Material; sx?: number; sz?: number}> = ({r, len, y, mat, sx = 1, sz = 1}) => (
  <mesh position={[0, y, 0]} scale={[sx, 1, sz]} material={mat} castShadow>
    <capsuleGeometry args={[r, len, 6, 14]} />
  </mesh>
);
const Ball: React.FC<{r: number; mat: THREE.Material; p?: [number, number, number]}> = ({r, mat, p = [0, 0, 0]}) => (
  <mesh position={p} material={mat} castShadow><sphereGeometry args={[r, 14, 10]} /></mesh>
);

const Leg: React.FC<{side: 1 | -1; j: Pose['l']; m: ReturnType<typeof useMats>}> = ({side, j, m}) => (
  <group position={[side * 0.095, 0, 0]} rotation={[-j.flex, 0, 0]}>
    <Ball r={0.085} mat={m.joint} />
    <Cap r={0.075} len={0.3} y={-0.22} mat={m.skin} />
    <Cap r={0.083} len={0.08} y={-0.08} mat={m.kit} />{/* shorts leg */}
    <group position={[0, -0.44, 0]} rotation={[j.knee, 0, 0]}>
      <Ball r={0.058} mat={m.joint} />
      <Cap r={0.055} len={0.32} y={-0.21} mat={m.skin} />
      <group position={[0, -0.43, 0]} rotation={[j.ankle, 0, 0]}>
        <Ball r={0.042} mat={m.joint} />
        <mesh position={[0, -0.045, 0.07]} material={m.shoe} castShadow><boxGeometry args={[0.095, 0.07, 0.27]} /></mesh>
      </group>
    </group>
  </group>
);

const Arm: React.FC<{side: 1 | -1; j: Pose['la']; m: ReturnType<typeof useMats>}> = ({side, j, m}) => (
  <group position={[side * 0.2, 0.47, 0]} rotation={[-j.flex, 0, side * 0.1]}>
    <Ball r={0.058} mat={m.joint} />
    <Cap r={0.045} len={0.2} y={-0.15} mat={m.skin} />
    <group position={[0, -0.3, 0]} rotation={[-j.elbow, 0, 0]}>
      <Ball r={0.04} mat={m.joint} />
      <Cap r={0.038} len={0.18} y={-0.13} mat={m.skin} />
      <Ball r={0.048} mat={m.skin} p={[0, -0.29, 0]} />
    </group>
  </group>
);

export const Runner: React.FC<{x: number; z: number; pose: Pose; kit: string; ghost?: boolean; glow?: number; heading?: number}> = ({x, z, pose, kit, ghost, glow, heading = 0}) => {
  const m = useMats({kit, ghost, glow});
  const root = useRef<THREE.Group>(null);
  const body = useRef<THREE.Group>(null);
  useLayoutEffect(() => {
    const g = root.current!, b = body.current!;
    b.position.y = pose.hipY;
    g.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(b);
    b.position.y += pose.air - box.min.y;
  });
  return (
    <group ref={root} position={[x, 0, z]} rotation={[0, Math.PI + heading, 0]}>
      <group ref={body}>
        {/* pelvis and shorts */}
        <mesh material={m.kit} castShadow scale={[1.25, 0.7, 0.85]}><sphereGeometry args={[0.13, 16, 12]} /></mesh>
        <Leg side={1} j={pose.l} m={m} />
        <Leg side={-1} j={pose.r} m={m} />
        <group rotation={[pose.lean, 0, 0]}>
          {/* abdomen and chest in the singlet, shoulders, neck, head */}
          <Cap r={0.11} len={0.14} y={0.17} mat={m.kit} sx={1.1} sz={0.8} />
          <Cap r={0.13} len={0.12} y={0.37} mat={m.kit} sx={1.25} sz={0.78} />
          <Cap r={0.045} len={0.06} y={0.56} mat={m.skin} />
          <mesh position={[0, 0.7, 0.01]} material={m.skin} castShadow scale={[0.86, 1.08, 0.95]}><sphereGeometry args={[0.105, 18, 14]} /></mesh>
          <Arm side={1} j={pose.la} m={m} />
          <Arm side={-1} j={pose.ra} m={m} />
        </group>
      </group>
    </group>
  );
};
