// One world for the whole film: the Weddell Sea above (sailing, trapped, crushed, the floe, the boat) and the seabed
// 3,008 m below (the wreck). Everything is a pure function of t; built once in useMemo.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {T, shipPose, ramp, shipX} from './timeline';
import {camAt, setCam, shotOf, WRECK, FLOE, BOATP, SUB_PATH} from './cam';
import {buildShip, buildBoat} from './ship';
import {makeSky, makeSea, makeIce, makeRidges, makeSeabed, makeUnderside, makeSnow, makeBeam, waveH, SUN_DIR, HORIZON} from './world';
import {rng} from './kit/realism/noise';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
// where the light points
const aimAt = (t: number) => {
  const W = WRECK;
  if (t < T.sail) { const k = ramp(t, -0.6, T.y2022 + 0.2); return V(W.x - 22, W.y + 0.4 + 1.0 * k, W.z + 3.5 - 3.5 * k); }
  if (t < T.down) return V(W.x + 14, W.y, W.z + 2);
  if (t < T.shape + 0.9) return V(W.x + 14 - 16 * ramp(t, T.down, T.shape + 0.9), W.y + 1.5, W.z);
  return V(W.x - 2 - 20 * ramp(t, T.shape + 0.9, T.name + 0.3), W.y + 1.6, W.z);
};

const build = () => {
  const above = new THREE.Group(), deep = new THREE.Group();
  const sky = makeSky(); above.add(sky);
  const sea = makeSea(); above.add(sea.mesh);
  const ice = makeIce(); above.add(ice.mesh);
  const ridges = makeRidges(); above.add(ridges.mesh);
  const ship = buildShip(); above.add(ship.group);
  // the floe: tents, the three lifeboats hauled up, 28 men
  const floe = new THREE.Group(); floe.position.copy(FLOE); above.add(floe);
  const r = rng(77);
  const tentM = new THREE.MeshStandardMaterial({color: '#d8cdb4', roughness: 0.9});
  for (let i = 0; i < 5; i++) {
    const tent = new THREE.Mesh(new THREE.ConeGeometry(2.0, 2.0, 4), tentM); tent.position.set(-6 + i * 3 + r() * 1.2, 1.25, -3 + r() * 2.2); tent.rotation.y = r(); tent.castShadow = true; floe.add(tent);
  }
  for (let i = 0; i < 3; i++) { const b = buildBoat(); b.children.slice(3).forEach((c) => (c.visible = false)); b.children[1].visible = b.children[2].visible = false; b.position.set(-5 + i * 5, 0.75, 5.5); b.rotation.y = 0.2 * i; b.scale.setScalar(0.8); floe.add(b); }
  const men: {body: THREE.Mesh; mat: THREE.MeshStandardMaterial; halo: THREE.Sprite}[] = [];
  const haloTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!; const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,210,122,1)'); gr.addColorStop(1, 'rgba(255,180,71,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  for (let i = 0; i < 28; i++) {
    const row = Math.floor(i / 7), col = i % 7;
    const mat = new THREE.MeshStandardMaterial({color: '#23201c', roughness: 0.85, emissive: new THREE.Color('#ffb347'), emissiveIntensity: 0});
    const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.95, 3, 8), mat);
    body.position.set(-7.5 + col * 2.4 + (r() - 0.5) * 0.9, 0.85, 0.6 + row * 1.25 + (r() - 0.5) * 0.5); body.castShadow = true; floe.add(body);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), mat); head.position.y = 0.72; body.add(head);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({map: haloTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, fog: false}));
    halo.scale.setScalar(1.3); halo.position.y = 0.3; body.add(halo);
    men.push({body, mat, halo});
  }
  const boat = buildBoat(); above.add(boat);
  const spray = makeSnow(350, 18); spray.mat.color.set('#dfe8ee'); spray.mat.size = 0.35; spray.mat.opacity = 0.5; above.add(spray.pts);
  // lights above
  const hemi = new THREE.HemisphereLight('#41567a', '#0b0d12', 0.9); above.add(hemi);
  const sun = new THREE.DirectionalLight('#ffb27a', 3.2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, {left: -60, right: 60, top: 60, bottom: -60, near: 1, far: 600}); sun.shadow.bias = -0.0006; above.add(sun, sun.target);
  // deep
  const wreck = buildShip({wreck: true}); wreck.group.position.copy(WRECK); wreck.group.rotation.set(0.04, 0.0, -0.03); deep.add(wreck.group);
  const seabed = makeSeabed(WRECK.y - 2.3); deep.add(seabed);
  const under = makeUnderside(); deep.add(under.mesh);
  const snow = makeSnow(); deep.add(snow.pts);
  const sub = new THREE.Group();
  const subBody = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 2.8, 6, 16), new THREE.MeshStandardMaterial({color: '#ffc21a', roughness: 0.35, metalness: 0.1, emissive: new THREE.Color('#ffb000'), emissiveIntensity: 0.45}));
  subBody.rotation.z = Math.PI / 2; sub.add(subBody);
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 1.6), new THREE.MeshStandardMaterial({color: '#222'})); fin.position.x = -1.4; sub.add(fin);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), new THREE.MeshBasicMaterial({color: '#fff6e0'})); lamp.position.set(1.75, -0.1, 0); sub.add(lamp);
  deep.add(sub);
  const spot = new THREE.SpotLight('#fff1d6', 900, 70, 0.42, 0.55, 1.6); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); deep.add(spot, spot.target);
  const beam = makeBeam(); deep.add(beam.mesh);
  const fill = new THREE.PointLight('#ffe9c8', 260, 45, 1.4); deep.add(fill);
  const amb = new THREE.HemisphereLight('#2a5060', '#05080a', 0.7); deep.add(amb);
  return {fill, seabed, above, deep, sky, sea, ice, ridges, ship, floe, men, boat, spray, sun, hemi, wreck, under, snow, sub, spot, beam};
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const w = useMemo(build, []);
  const shot = shotOf(t), deepShot = shot === 'wreck' || shot === 'deep';
  // camera (with a short shake when the mast snaps)
  const p = camAt(t);
  const sh = Math.max(0, 1 - (t - T.cracked) / 0.45) * (t > T.cracked ? 1 : 0);
  if (sh > 0) p.pos.add(V(Math.sin(t * 90) * 0.35 * sh, Math.sin(t * 71) * 0.25 * sh, 0));
  setCam(camera as THREE.PerspectiveCamera, p);
  w.above.visible = !deepShot; w.deep.visible = deepShot;
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = deepShot ? 1.25 : 1.0;
  gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  if (!deepShot) {
    const storm = shot === 'boat';
    scene.background = null;
    scene.fog = storm ? new THREE.Fog('#3a4248', 60, 360) : new THREE.Fog(HORIZON, shot === 'floe' ? 160 : 90, shot === 'floe' ? 1400 : 700);
    (w.sky.material as THREE.ShaderMaterial).uniforms.uStorm.value = storm ? 1 : 0;
    w.sky.position.copy(p.pos);
    // sea grid follows the camera in whole cells so the waves don't swim
    w.sea.mesh.position.set(Math.round(p.pos.x / 2.5) * 2.5, 0, Math.round(p.pos.z / 2.5) * 2.5);
    w.sea.u.uT.value = t;
    w.sea.u.uAmp.value = storm ? 2.0 : shot === 'sail' ? 0.9 * (1 - ramp(t, T.thick, T.trapped + 0.5)) + 0.05 : 0.05;
    const crestX = BOATP.x - 34 + 8.5 * (t - T.boat);
    w.sea.u.uCrest.value = storm ? 13 : 0; w.sea.u.uCrestX.value = crestX;
    // ice
    w.ice.mesh.visible = !storm; w.ice.mesh.position.set(Math.round(p.pos.x / 50) * 50, 0.12, Math.round(p.pos.z / 50) * 50);
    const sx = shipX(t);
    if (shot === 'sail') {
      const k = ramp(t, T.thick - 0.2, T.trapped + 0.6), sq = ramp(t, T.squeezed, T.cracked);
      w.ice.u.uCov.value = 0.02 + 0.88 * k;
      w.ice.u.uHole.value.set(sx, 0, 46 - 20 * k - 1.5 * sq, 17 - 11.2 * k - 0.6 * sq); w.ice.u.uHoleOn.value = 1;
    } else { w.ice.u.uCov.value = 0.6; w.ice.u.uHole.value.set(FLOE.x, FLOE.z + 1.5, 16, 12); w.ice.u.uHoleOn.value = -1; }
    // ship
    w.ship.group.visible = shot === 'sail' && t < T.men;
    const sp = shipPose(t);
    w.ship.group.position.set(sp.x, sp.y, 0); w.ship.group.rotation.set(sp.heel, 0, sp.pitch);
    const furl = 1 - 0.9 * ramp(t, T.trapped, T.trapped + 0.9);
    w.ship.sails.forEach((s) => { s.scale.set(1, furl, 1); });
    w.ship.masts[1].rotation.set(sp.mast * 1.35, 0, 0);
    w.ridges.mesh.visible = shot === 'sail';
    w.ridges.update(ramp(t, T.squeezed - 0.2, T.cracked + 0.3), sx);
    // floe men: light up one by one on "every man"
    w.floe.visible = shot === 'floe';
    w.men.forEach((m, i) => {
      const on = shot === 'floe' && t > T.home ? ramp(t, T.home + 0.3 + i * 0.045, T.home + 0.55 + i * 0.045) : 0;
      m.mat.emissiveIntensity = 1.6 * on; (m.halo.material as THREE.SpriteMaterial).opacity = 0.85 * on;
      m.body.position.y = 0.85 + 0.12 * Math.max(0, Math.sin(t * 2.3 + i)) * on;
    });
    // the boat on the storm wave
    w.boat.visible = storm; w.spray.pts.visible = false;
    const st = {amp: 2.0, crest: 13, crestX, t};
    const by = waveH(BOATP.x, BOATP.z, st), slope = (waveH(BOATP.x - 1, BOATP.z, st) - waveH(BOATP.x + 1, BOATP.z, st)) / 2;
    w.boat.position.set(BOATP.x, by + 0.55, BOATP.z); w.boat.rotation.set(0.12 * Math.sin(t * 2.1), Math.PI, Math.max(-0.5, Math.min(0.5, Math.atan(slope) * 0.8)));
    w.spray.update(V(crestX + 2, 11, BOATP.z), -t * 3);
    // sun follows the subject so its shadow box covers it
    const tgt = shot === 'floe' ? FLOE : shot === 'boat' ? BOATP : V(sx, 0, 0);
    w.sun.target.position.copy(tgt); w.sun.position.copy(tgt).addScaledVector(SUN_DIR, 300);
    w.sun.intensity = storm ? 1.6 : 3.2; w.hemi.intensity = storm ? 2.6 : 1.1;
    w.sea.mesh.material instanceof THREE.MeshStandardMaterial && w.sea.mesh.material.color.set(storm ? '#2a3a40' : '#0b1820');
  } else {
    scene.background = new THREE.Color('#010407');
    scene.fog = new THREE.FogExp2('#03090d', t < T.sail ? 0.03 : t < T.three ? 0.032 : 0.07 - 0.046 * ramp(t, T.three, T.down + 0.2));
    w.under.u.uT.value = t; w.under.u.uCov.value = 0.45 + 0.35 * Math.sin((t - T.lost) * 2.6);
    w.under.mesh.visible = t > T.sail && t < T.three;
    w.wreck.group.visible = w.seabed.visible = t < T.sail || t > T.three;
    w.snow.update(p.pos, (t - T.lost) * 2.2 + (t > T.robot ? (t - T.robot) * 5 : 0));
    // sub and its light (opening: the light comes from off screen behind the camera)
    const subP = t < T.sail ? V(WRECK.x - 31, WRECK.y + 6.5, WRECK.z + 8) : SUB_PATH(t);
    w.sub.visible = t > T.robot - 0.4; w.sub.position.copy(subP);
    const aim = aimAt(t);
    const dir = aim.clone().sub(subP).normalize();
    w.sub.quaternion.setFromUnitVectors(V(1, 0, 0), V(dir.x, dir.y * 0.3, dir.z).normalize());
    const nose = t < T.sail ? subP : subP.clone().add(V(1.8, -0.1, 0).applyQuaternion(w.sub.quaternion));
    w.spot.position.copy(nose); w.spot.target.position.copy(aim); w.spot.target.updateMatrixWorld();
    const lightOn = t < T.sail ? 1 : ramp(t, T.robot - 0.2, T.robot + 0.4);
    w.spot.intensity = 900 * lightOn; w.fill.position.copy(nose); w.fill.intensity = (t > T.three ? 260 : 0) * lightOn;
    w.beam.mesh.position.copy(nose); w.beam.mesh.quaternion.setFromUnitVectors(V(0, -1, 0), dir); w.beam.u.uO.value = lightOn * (t < T.sail ? 0.6 : 1);
    w.beam.mesh.visible = lightOn > 0.01;
    // the name glows gold when it is found
    const glow = t < T.sail ? 0.25 + 0.9 * ramp(t, T.y2022, T.y2022 + 0.4) : ramp(t, T.name - 0.2, T.name + 0.5) * 1.1;
    w.wreck.sternMat.emissiveIntensity = glow;
  }
  return (
    <>
      <primitive object={w.above} />
      <primitive object={w.deep} />
    </>
  );
};
