// The procedural shapes of the 3D families. Plain .ts (no JSX) so scripts/test-3d.mts can measure them in node:
// their bounding radius and triangles must match src/spec/layout.ts SHAPE_RADIUS / SHAPE_TRIANGLES, which the
// validator uses for the camera clearance, the lead band and the triangle budget.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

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

