// The sourced brain (Sketchfab "Human Brain" by Versal, CC BY 4.0), merged into one geometry, centred and scaled so
// its longest side is 2 units, with object-space anatomical axes. Loaded once outside the canvas.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {mergeGeometries, mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

export const useBrain = () => {
  const [g, setG] = useState<THREE.BufferGeometry | null>(null);
  const [h] = useState(() => delayRender('brain glb'));
  useEffect(() => {
    new GLTFLoader().loadAsync(staticFile('brain.glb')).then((gl) => {
      gl.scene.updateMatrixWorld(true);
      const parts: THREE.BufferGeometry[] = [];
      gl.scene.traverse((o) => {
        const m = o as THREE.Mesh;
        if (!m.isMesh) return;
        const geo = m.geometry.clone().applyMatrix4(m.matrixWorld);
        const keep = new THREE.BufferGeometry();
        keep.setAttribute('position', geo.getAttribute('position'));
        keep.setAttribute('normal', geo.getAttribute('normal'));
        if (geo.index) keep.setIndex(geo.index);
        parts.push(keep.index ? keep.toNonIndexed() : keep);
      });
      const geo = mergeVertices(mergeGeometries(parts)!.deleteAttribute('normal'), 1e-4);
      geo.computeVertexNormals();
      geo.computeBoundingBox();
      const b = geo.boundingBox!, c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3());
      const k = 2 / Math.max(s.x, s.y, s.z);
      geo.translate(-c.x, -c.y, -c.z); geo.scale(k, k, k);
      geo.computeBoundingBox(); geo.computeBoundingSphere();
      setG(geo); continueRender(h);
    });
  }, [h]);
  return g;
};
