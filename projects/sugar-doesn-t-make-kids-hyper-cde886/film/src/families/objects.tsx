// Objects for 3D families: procedural shapes (gear, sphere, box, torus, capsule, cylinder, cone) and fitted .glb
// models (public/models/, loaded once outside the canvas: three.md), in the pack's material for a colour role.
import React, {useEffect, useMemo, useState} from 'react';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {continueRender, delayRender, staticFile} from 'remotion';
import type {ObjSpec} from '../spec/schema';
import {useMat, ground} from './stage3d';
import {OBJECT_PLACE} from '../spec/layout';
import {shapeGeometry} from './shapes';
export {shapeGeometry};

/** Load a .glb before the canvas mounts; returns a centred copy scaled to ~2 units, or null until loaded. */
export const useGlb = (src?: string) => {
  const [obj, setObj] = useState<THREE.Object3D | null>(null);
  const [h] = useState(() => (src ? delayRender(`model ${src}`) : null));
  useEffect(() => {
    if (!src || h === null) return;
    new GLTFLoader().loadAsync(staticFile(src)).then((g) => {
      const o = g.scene; const box = new THREE.Box3().setFromObject(o); const size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
      const k = 2 / Math.max(size.x, size.y, size.z); o.position.sub(c.multiplyScalar(1)); const wrap = new THREE.Group(); wrap.add(o); wrap.scale.setScalar(k);
      setObj(wrap); continueRender(h);
    }, (e) => { console.error(e); continueRender(h); });
  }, [src, h]);
  return obj;
};

/** `place` (height, scale, tilt) comes from src/spec/layout.ts OBJECT_PLACE, so labels and the validator use the same numbers. */
export const Object3D: React.FC<{spec: ObjSpec; glb: THREE.Object3D | null; rotY: number; place?: {y: number; scale: number; tilt: number}}> = ({spec, glb, rotY, place = OBJECT_PLACE.hook}) => {
  const mat = useMat(spec.role ?? 'paper');
  const geo = useMemo(() => (spec.kind === 'shape' ? shapeGeometry(spec.shape) : null), [spec]);
  const outline = useMemo(() => new THREE.MeshBasicMaterial({color: 0x000000, side: THREE.BackSide, transparent: true, opacity: 0.55}), []);
  const s = place.scale * (spec.kind === 'glb' ? spec.scale ?? 1 : 1);
  return (
    <group position={[0, place.y, 0]} rotation={[place.tilt, rotY, 0]} scale={s}>
      {geo && <mesh geometry={geo} material={mat} castShadow />}
      {geo && ground === 'toon' && <mesh geometry={geo} material={outline} scale={1.04} />}
      {glb && <primitive object={glb} />}
    </group>
  );
};
