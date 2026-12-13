// Objects for 3D families: procedural shapes (gear, sphere, box, torus, capsule, cylinder, cone) and fitted .glb
// models (public/models/, loaded once outside the canvas: three.md), in the pack's material for a colour role.
import React, {useEffect, useMemo, useState} from 'react';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {continueRender, delayRender, staticFile} from 'remotion';
import type {ObjSpec} from '../spec/schema';
import {useMat, ground} from './stage3d';

const gearShape = (teeth = 12, r = 0.9, depth = 0.16) => {
  const s = new THREE.Shape();
  for (let i = 0; i < teeth * 4; i++) {
    const a = (i / (teeth * 4)) * Math.PI * 2, rr = i % 4 < 2 ? r : r - depth;
    if (i === 0) s.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); else s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
  }
  const hole = new THREE.Path(); hole.absarc(0, 0, r * 0.28, 0, Math.PI * 2, true); s.holes.push(hole);
  return s;
};
export const shapeGeometry = (shape: string): THREE.BufferGeometry => {
  switch (shape) {
    case 'gear': { const g = new THREE.ExtrudeGeometry(gearShape(), {depth: 0.32, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3}); g.center(); return g; }
    case 'sphere': return new THREE.SphereGeometry(0.9, 64, 48);
    case 'box': return new RoundedBoxGeometry(1.4, 1.4, 1.4, 4, 0.12);
    case 'torus': return new THREE.TorusGeometry(0.7, 0.26, 32, 96);
    case 'capsule': return new THREE.CapsuleGeometry(0.45, 0.9, 12, 32);
    case 'cylinder': return new THREE.CylinderGeometry(0.7, 0.7, 1.4, 64);
    default: return new THREE.ConeGeometry(0.8, 1.5, 64);
  }
};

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

export const Object3D: React.FC<{spec: ObjSpec; glb: THREE.Object3D | null; rotY: number; y?: number; scale?: number}> = ({spec, glb, rotY, y = 1.2, scale = 1}) => {
  const mat = useMat(spec.role ?? 'paper');
  const geo = useMemo(() => (spec.kind === 'shape' ? shapeGeometry(spec.shape) : null), [spec]);
  const outline = useMemo(() => new THREE.MeshBasicMaterial({color: 0x000000, side: THREE.BackSide, transparent: true, opacity: 0.55}), []);
  const s = scale * (spec.kind === 'glb' ? spec.scale ?? 1 : 1);
  return (
    <group position={[0, y, 0]} rotation={[0.25, rotY, 0]} scale={s}>
      {geo && <mesh geometry={geo} material={mat} castShadow />}
      {geo && ground === 'toon' && <mesh geometry={geo} material={outline} scale={1.04} />}
      {glb && <primitive object={glb} />}
    </group>
  );
};
