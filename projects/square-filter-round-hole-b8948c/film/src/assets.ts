// Load the two sourced models and the Earth texture once, outside the canvas; the canvas mounts only when all are ready.
// Models (CC BY 4.0, credit in the caption): Apollo 11 Lunar Module by CMFDesign (sketchfab.com/3d-models/
// apollo-11-lunar-module-d5eea68f5d464515a6fb2d2aee7ac979); Lunar Command Module by rhcreations (sketchfab.com/3d-models/
// lunar-command-module-99718b8b6d3e420a98e9e2a85d8c4baf). Earth: NASA Blue Marble (public domain).
// Git-ignored (public/models/): re-fetch with templates/sourcing/find_asset.py "apollo lunar module" --get 3,13.
import {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';

export type Assets = {lm: THREE.Group; csm: THREE.Group; earth: THREE.Texture; csmLen: number; csmR: number; lmH: number};
const load = (url: string) => new Promise<THREE.Group>((res, rej) => new GLTFLoader().load(url, (g) => res(g.scene), undefined, rej));

// bake node transforms, return a group centred on the origin
const bake = (src: THREE.Object3D, skip: (m: THREE.Mesh) => boolean) => {
  src.updateMatrixWorld(true);
  const out = new THREE.Group();
  src.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh || skip(m)) return;
    const g = m.geometry.clone().applyMatrix4(m.matrixWorld);
    const mesh = new THREE.Mesh(g, m.material); mesh.castShadow = mesh.receiveShadow = true; out.add(mesh);
  });
  return out;
};
const recentre = (g: THREE.Group, rot: THREE.Matrix4 | null, size: number, axis: 'x' | 'y') => {
  if (rot) g.children.forEach((c) => (c as THREE.Mesh).geometry.applyMatrix4(rot));
  const b = new THREE.Box3().setFromObject(g), c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3());
  const k = size / s[axis];
  g.children.forEach((ch) => { const geo = (ch as THREE.Mesh).geometry; geo.translate(-c.x, -c.y, -c.z); geo.scale(k, k, k); geo.computeBoundingSphere(); geo.computeBoundingBox(); });
  return new THREE.Box3().setFromObject(g).getSize(new THREE.Vector3());
};

export const useAssets = () => {
  const [a, setA] = useState<Assets | null>(null);
  const [h] = useState(() => delayRender('assets'));
  useEffect(() => {
    (async () => {
      const [lmS, csmS, earth] = await Promise.all([
        load(staticFile('models/lm.glb')), load(staticFile('models/csm.glb')),
        new THREE.TextureLoader().loadAsync(staticFile('earth_day.jpg')),
      ]);
      earth.colorSpace = THREE.SRGBColorSpace; earth.anisotropy = 4;
      // CSM: drop the star sphere, lay the long axis along x with the CM apex at +x
      const csm = bake(csmS, (m) => m.name.startsWith('Sphere'));
      let s = new THREE.Box3().setFromObject(csm).getSize(new THREE.Vector3());
      const long = s.x >= s.y && s.x >= s.z ? 'x' : s.y >= s.z ? 'y' : 'z';
      const rot = long === 'x' ? null : long === 'y' ? new THREE.Matrix4().makeRotationZ(-Math.PI / 2) : new THREE.Matrix4().makeRotationY(Math.PI / 2);
      s = recentre(csm, rot, 11, 'x');
      // which end is the apex: the end whose vertices hug the axis
      let rp = 0, rn = 0, np = 0, nn = 0;
      csm.children.forEach((ch) => { const p = (ch as THREE.Mesh).geometry.attributes.position; for (let i = 0; i < p.count; i += 3) { const x = p.getX(i), r = Math.hypot(p.getY(i), p.getZ(i)); if (x > 4.6) { rp += r; np++; } if (x < -4.6) { rn += r; nn++; } } });
      if (np && nn && rp / np > rn / nn) csm.children.forEach((ch) => (ch as THREE.Mesh).geometry.applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI)));
      // LM: upright (y up) -> top toward -x
      const lm = bake(lmS, () => false);
      const ls = recentre(lm, null, 7, 'y');
      lm.children.forEach((ch) => (ch as THREE.Mesh).geometry.applyMatrix4(new THREE.Matrix4().makeRotationZ(Math.PI / 2)));
      setA({lm, csm, earth, csmLen: 11, csmR: Math.max(s.y, s.z) / 2, lmH: ls.y});
      continueRender(h);
    })().catch((e) => { console.error(e); throw e; });
  }, [h]);
  return a;
};
