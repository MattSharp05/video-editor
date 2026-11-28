import React, {useEffect, useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {RectAreaLightUniformsLib} from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {SANS} from './kit/fonts';
import {brilliant} from './gem';

RectAreaLightUniformsLib.init();

// The lighting lab: one set (a Cornell-box style room with a diamond and a glass twin), every
// lighting technique on its own switch, so frames can be compared like the museum exhibit's buttons.
export type Fx = {
  palette: 'dull' | 'bright'; // dull = our films so far (dark ground, one warm hue); bright = the new palette
  key: 'old' | 'soft';        // old = one warm spot; soft = a big overhead soft box (film "key")
  shadows: boolean;           // soft shadows from the key (contact + cast)
  bounce: boolean;            // coloured light bounced off the walls (colour bleeding) + sky fill
  reflection: boolean;        // reflections of the room in gems and a glossy floor
  refraction: boolean;        // real transmission with diamond's index (2.42) and dispersion
  caustics: boolean;          // light focused by the gems onto walls and floor ("fire")
  rim: boolean;               // back light that outlines the subject against the background
  tone: 'aces' | 'neutral';   // tone curve: ACES (dulls saturated colour) or Khronos PBR Neutral
};

export const OLD: Fx = {palette: 'dull', key: 'old', shadows: true, bounce: false, reflection: false, refraction: false, caustics: false, rim: false, tone: 'aces'};
export const SIMPLE: Fx = {palette: 'bright', key: 'soft', shadows: false, bounce: false, reflection: false, refraction: false, caustics: false, rim: false, tone: 'neutral'};
export const FULL: Fx = {palette: 'bright', key: 'soft', shadows: true, bounce: true, reflection: true, refraction: true, caustics: true, rim: true, tone: 'neutral'};

const PAL = {
  dull:   {left: '#5a3a2c', right: '#2f3b36', back: '#2a2521', floor: '#1d1a17', ped: '#3a3430', bg: '#100f0e'},
  bright: {left: '#ff5a1f', right: '#14c47a', back: '#f4efe8', floor: '#efe9e1', ped: '#1f2c5c', bg: '#f4efe8'},
};

// Room: x -1.3..1.3, y 0..4.2, z -1.6..1.6, open toward the camera.
const W = 0.8, H = 2.9, B = -2.6, F = 0.6; // tall and deep, so a 9:16 frame sees both coloured walls
const DIA = new THREE.Vector3(-0.17, 0.95, -1.0);  // diamond centre (on its stand)
const GLS = new THREE.Vector3(0.33, 0.72, -1.6);  // glass twin
const KEY = new THREE.Vector3(-0.55, 2.3, 0.45); // key: front-left, ~45° up, the classic film key // soft box position, front-left of the ceiling

const Cam: React.FC<{pos: number[]; look: number[]; fov: number}> = ({pos, look, fov}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(pos[0], pos[1], pos[2]);
  camera.fov = fov; camera.near = 0.05; camera.far = 50;
  camera.lookAt(look[0], look[1], look[2]); camera.updateProjectionMatrix();
  return null;
};

// A canvas texture drawn once.
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

// Seeded random so every frame and every render agree.
const rng = (s: number) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

const caustic = {
  // glass: one focused bright core with a soft ring (a lens)
  glass: () => canvasTex(256, 256, (g) => {
    const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    r.addColorStop(0, 'rgba(255,255,250,1)'); r.addColorStop(0.12, 'rgba(255,250,235,0.85)');
    r.addColorStop(0.35, 'rgba(255,240,220,0.18)'); r.addColorStop(0.62, 'rgba(255,245,230,0.32)');
    r.addColorStop(0.7, 'rgba(255,245,230,0.0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256);
  }),
  // diamond: dispersion splits light into many small rainbow spots ("fire")
  fire: () => canvasTex(512, 512, (g) => {
    const R = rng(7);
    g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 26; i++) {
      const a = R() * Math.PI * 2, d = Math.pow(R(), 0.7) * 230;
      const x = 256 + Math.cos(a) * d, y = 256 + Math.sin(a) * d * 0.8;
      const hue = Math.floor(R() * 360), s = 7 + R() * 14;
      const r = g.createRadialGradient(x, y, 0, x, y, s);
      r.addColorStop(0, `hsla(${hue},100%,75%,0.95)`); r.addColorStop(1, `hsla(${hue},100%,60%,0)`);
      g.fillStyle = r; g.beginPath(); g.ellipse(x, y, s, s * (0.5 + R()), a, 0, Math.PI * 2); g.fill();
    }
  }),
  // contact shadow blob (ambient occlusion where an object meets a surface)
  contact: () => canvasTex(128, 128, (g) => {
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(0,0,0,0.55)'); r.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  }),
};

// Room environment for reflections and bounce: the same walls, lit, captured into a PMREM.
// `studio` (for the gems): the same room much darker, plus a few bright strips, as jewellers light a stone:
// a diamond looks brilliant when its facets alternate dark and bright, not when everything around it is white.
const useRoomEnv = (pal: typeof PAL.bright, on: boolean, studio: boolean) => {
  const gl = useThree((s) => s.gl);
  return useMemo(() => {
    if (!on) return null;
    const s = new THREE.Scene();
    const wall = (c: string, k: number, w: number, h: number, p: number[], r: number[]) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide}));
      // captured from the diamond's position
      m.position.set(p[0] - DIA.x, p[1] - DIA.y, p[2] - DIA.z); m.rotation.set(r[0], r[1], r[2]); s.add(m);
    };
    const zc = (F + B) / 2;
    if (!studio) {
      wall(pal.left, 0.9, F - B, H, [-W, H / 2, zc], [0, Math.PI / 2, 0]);
      wall(pal.right, 0.9, F - B, H, [W, H / 2, zc], [0, -Math.PI / 2, 0]);
      wall(pal.back, 0.85, 2 * W, H, [0, H / 2, B], [0, 0, 0]);
      wall(pal.floor, 0.8, 2 * W, F - B, [0, 0, zc], [-Math.PI / 2, 0, 0]);
      wall('#d9d6d0', 0.6, 2 * W, F - B, [0, H, zc], [Math.PI / 2, 0, 0]);
    } else {
      // the room only as a dim hint of its colours; the stone mostly sees dark with many small lights
      s.background = new THREE.Color('#07080b');
      wall(pal.left, 0.3, 1.2, 1.2, [DIA.x - 2.5, DIA.y, DIA.z], [0, Math.PI / 2, 0]);
      wall(pal.right, 0.3, 1.2, 1.2, [DIA.x + 2.5, DIA.y, DIA.z], [0, -Math.PI / 2, 0]);
      wall(pal.floor, 0.25, 3, 3, [DIA.x, DIA.y - 2.5, DIA.z], [-Math.PI / 2, 0, 0]);
    }
    wall('#0d0f14', 1, 12, 12, [0, H / 2, F + 2.5], [0, Math.PI, 0]); // the open side: a dark studio
    wall('#ffffff', 14, 0.7, 0.5, [KEY.x, KEY.y, KEY.z], [-0.8, -0.35, 0]);  // the soft box
    wall('#ffffff', 6, 0.3, 1.0, [0.55, 1.9, B + 0.05], [0, 0, 0]);                // the rim light's panel
    if (studio) {
      // light strips at the open side, between black flags: the facets pick them up as bright slivers
      [-1.2, -0.4, 0.5, 1.3].forEach((x, i) => wall('#ffffff', 5 + i, 0.12, 1.6, [x, 1.2 + (i % 2) * 0.5, F + 1.2], [0, Math.PI, 0]));
      // many small lights all round the stone: each facet catches a different one, so the cut breaks into a mosaic
      const R = rng(11);
      for (let i = 0; i < 90; i++) {
        const u = R() * 2 - 1, a = R() * Math.PI * 2, r = 2 + R() * 1.5, sq = Math.sqrt(1 - u * u);
        const x = DIA.x + Math.cos(a) * sq * r, y = DIA.y + Math.abs(u) * r * (R() < 0.8 ? 1 : -1), z = DIA.z + Math.sin(a) * sq * r;
        const m = new THREE.Mesh(new THREE.PlaneGeometry(0.15 + R() * 0.25, 0.15 + R() * 0.6), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffffff').multiplyScalar(3 + R() * 10), side: THREE.DoubleSide}));
        m.position.set(x - DIA.x, y - DIA.y, z - DIA.z); m.lookAt(0, 0, 0); s.add(m);
      }
      // spectrum slivers: what a diamond's dispersion shows the eye as coloured flashes ("fire"), as thin bright strips
      Array.from({length: 24}, (_, i) => ['#ff3b30', '#ff9f0a', '#ffd60a', '#34c759', '#0a84ff', '#bf5af2'][i % 6]).forEach((c, i) => {
        const a = (i / 24) * Math.PI * 2 * 3.1 + 0.3;
        wall(c, 7, 0.12, 0.5, [DIA.x + Math.cos(a) * 1.8, DIA.y + 0.2 + (i % 5) * 0.4, DIA.z + Math.sin(a) * 1.8], [0, -a + Math.PI / 2, 0]);
      });
    }
    const pm = new THREE.PMREMGenerator(gl);
    const tex = pm.fromScene(s, 0.01).texture;
    pm.dispose();
    return tex;
  }, [gl, pal, on, studio]);
};

// A four-point star: the glint a camera sees when a facet mirrors the light straight into the lens.
const starTex = () => canvasTex(256, 256, (g) => {
  g.globalCompositeOperation = 'lighter';
  const core = g.createRadialGradient(128, 128, 0, 128, 128, 40);
  core.addColorStop(0, 'rgba(255,255,255,1)'); core.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = core; g.fillRect(0, 0, 256, 256);
  for (const [w, h] of [[256, 6], [6, 256]]) {
    const lin = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    lin.addColorStop(0, 'rgba(255,255,255,0.9)'); lin.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = lin; g.fillRect(128 - w / 2, 128 - h / 2, w, h);
  }
});

const Set: React.FC<{fx: Fx; fr: number; beat: string}> = ({fx, fr, beat}) => {
  const pal = PAL[fx.palette];
  const scene = useThree((s) => s.scene);
  const env = useRoomEnv(pal, fx.bounce || fx.reflection, false);
  const gemEnv = useRoomEnv(pal, fx.reflection || fx.refraction, true);
  const geo = useMemo(() => brilliant(), []);
  const geoD = useMemo(() => brilliant(0.35), []);
  const tex = useMemo(() => ({glass: caustic.glass(), fire: caustic.fire(), contact: caustic.contact(), star: starTex()}), []);

  useEffect(() => {
    scene.environment = fx.bounce ? env : null;
    scene.environmentIntensity = 0.3;
    scene.background = new THREE.Color(pal.bg);
  }, [scene, env, fx.bounce, pal]);

  const gemMat = (ior: number, dispersion: number, tint: string) => {
    if (fx.refraction && ior > 2) {
      // Diamond: most light that enters bounces off the inside facets (total internal reflection) and comes back out
      // the top. Screen-space transmission can't bounce, so the cut mirrors a jeweller's studio instead.
      // A mirror that ignores area lights: their big rectangles (the coloured bounce walls) showed as flat coloured facets.
      return <meshStandardMaterial color={'#ffffff'} metalness={1} roughness={0} envMap={gemEnv} envMapIntensity={fx.reflection ? 1.6 : 0.8} flatShading
        onBeforeCompile={(sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_begin>',
          THREE.ShaderChunk.lights_fragment_begin.replace('#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )', '#if 0')); }}
        customProgramCacheKey={() => 'gem-no-rect'} />;
    }
    if (fx.refraction) {
      return <meshPhysicalMaterial color={tint} transmission={1} ior={ior} dispersion={dispersion} thickness={0.25}
        iridescence={ior > 2 ? 0.5 : 0} iridescenceIOR={1.8} iridescenceThicknessRange={[200, 600]}
        roughness={0} metalness={0} specularIntensity={1} envMap={gemEnv} envMapIntensity={fx.reflection ? 3.2 : 0.5}
        attenuationColor={tint} attenuationDistance={4} flatShading />;
    }
    return <meshStandardMaterial color={fx.palette === 'dull' ? '#b8b0a6' : '#e9eef3'} roughness={0.12} metalness={0.35}
      envMap={fx.reflection ? gemEnv : null} envMapIntensity={1.6} flatShading />;
  };

  const spin = fr * 0.006;
  // where a gem's light lands on the back wall, as seen from the key (for its caustic)
  const onBack = (p: THREE.Vector3) => {
    const d = p.clone().sub(KEY); const t = (B + 0.002 - KEY.z) / d.z;
    return KEY.clone().add(d.multiplyScalar(t));
  };
  const onFloorBehind = (p: THREE.Vector3, top: number) => {
    const d = p.clone().sub(KEY); const t = (top + 0.003 - KEY.y) / d.y;
    return KEY.clone().add(d.multiplyScalar(t));
  };
  const dBack = onBack(DIA), gBack = onBack(GLS);
  const flick = 0.85 + 0.15 * Math.sin(fr * 0.7);

  return (
    <>
      {/* room */}
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[2 * W, F - B + 2]} />
        <meshPhysicalMaterial color={pal.floor} roughness={fx.reflection ? 0.22 : 0.85} clearcoat={fx.reflection ? 0.6 : 0}
          clearcoatRoughness={0.15} envMap={fx.reflection ? env : null} envMapIntensity={0.6} />
      </mesh>
      <mesh position={[0, H / 2, B]} receiveShadow><planeGeometry args={[2 * W, H]} /><meshStandardMaterial color={pal.back} roughness={0.9} /></mesh>
      <mesh position={[-W, H / 2, 0]} rotation={[0, Math.PI / 2, 0]} receiveShadow><planeGeometry args={[F - B + 2, H]} /><meshStandardMaterial color={pal.left} roughness={0.9} /></mesh>
      <mesh position={[W, H / 2, 0]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><planeGeometry args={[F - B + 2, H]} /><meshStandardMaterial color={pal.right} roughness={0.9} /></mesh>
      <mesh position={[0, H, 0]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[2 * W, F - B + 2]} /><meshStandardMaterial color={'#e8e4de'} roughness={0.9} /></mesh>

      {/* stands */}
      {[[DIA, 0.17, DIA.y - 0.24], [GLS, 0.12, GLS.y - 0.16]].map(([p, r, h], i) => (
        <mesh key={i} position={[(p as THREE.Vector3).x, (h as number) / 2, (p as THREE.Vector3).z]} castShadow={fx.shadows} receiveShadow>
          <cylinderGeometry args={[r as number, (r as number) * 1.08, h as number, 64]} />
          <meshPhysicalMaterial color={pal.ped} roughness={0.35} clearcoat={fx.reflection ? 0.5 : 0} envMap={fx.reflection ? env : null} envMapIntensity={0.5} />
        </mesh>
      ))}

      {/* gems: diamond (lead) and its glass twin */}
      <mesh geometry={fx.refraction ? geoD : geo} position={DIA} scale={0.28} rotation={[0.18, spin, 0.0]} castShadow={fx.shadows}>{gemMat(2.42, 6, '#ffffff')}</mesh>
      <mesh geometry={geo} position={GLS} scale={0.19} rotation={[0.18, -spin + 0.4, 0.0]} castShadow={fx.shadows}>{gemMat(1.5, 0.2, '#f2fbff')}</mesh>

      {fx.reflection && [[-0.5, 0.17, 0.3, 0], [0.35, 0.16, -0.4, 2.1], [0.75, 0.03, 0.55, 4.0], [-0.2, 0.17, -0.2, 5.3]].map(([x, y, z, ph], i) => {
        if (beat === 'close' && i > 1) return null;
        const a = Math.max(0, Math.sin(spin * 9 + ph)); const k = Math.pow(a, 6);
        const p = new THREE.Vector3(x, y, z).applyEuler(new THREE.Euler(0.18, spin, 0)).multiplyScalar(0.3).add(DIA);
        return k > 0.02 ? (
          <sprite key={i} position={[p.x, p.y, p.z + 0.02]} scale={[(0.22 * k + 0.04) * (beat === 'close' ? 0.5 : 1), (0.22 * k + 0.04) * (beat === 'close' ? 0.5 : 1), 1]}>
            <spriteMaterial map={tex.star} transparent opacity={k} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
          </sprite>) : null;
      })}

      {/* contact shadows where stands meet the floor */}
      {fx.shadows && [DIA, GLS].map((p, i) => (
        <mesh key={i} position={[p.x, 0.004, p.z]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.5, 0.5]} /><meshBasicMaterial map={tex.contact} transparent depthWrite={false} /></mesh>
      ))}

      {/* caustics: focused light the gems throw onto the back wall and stand tops */}
      {fx.caustics && fx.refraction && (
        <>
          <mesh position={[0.05, 0.55, B + 0.004]}><planeGeometry args={[0.9, 0.9]} />
            <meshBasicMaterial map={tex.fire} transparent opacity={0.65 * flick} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>
          <mesh position={[gBack.x, gBack.y, B + 0.004]} visible={false}><planeGeometry args={[0.22, 0.22]} />
            <meshBasicMaterial map={tex.glass} transparent opacity={0.55} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
          {(() => { const p = onFloorBehind(DIA, 0); return (
            <mesh position={[p.x, p.y, p.z]} rotation={[-Math.PI / 2, 0, 0.4]}><planeGeometry args={[0.3, 0.3]} />
              <meshBasicMaterial map={tex.fire} transparent opacity={0.8} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>); })()}
          {(() => { const p = onFloorBehind(GLS, 0); return (
            <mesh position={[p.x, p.y, p.z]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.1, 0.1]} />
              <meshBasicMaterial map={tex.glass} transparent opacity={0.6} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>); })()}
        </>
      )}

      {/* lights */}
      {fx.key === 'old' ? (
        <>
          <hemisphereLight args={['#ffd9a8', '#1a1612', 0.35]} />
          <spotLight position={[-1.1, 3.4, 2.2]} target-position={[-0.1, 1.0, 0]} angle={0.42} penumbra={0.35} intensity={60} decay={2}
            color={'#ffb066'} castShadow={fx.shadows} shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} />
        </>
      ) : (
        <>
          {!fx.bounce && <hemisphereLight args={['#ffffff', '#8a8580', 0.25]} />}
          {/* the soft box: an area light for the look, a soft spot from the same place for the shadows */}
          <rectAreaLight ref={(l) => l?.lookAt(DIA)} position={[KEY.x, KEY.y, KEY.z]} width={0.9} height={0.9} intensity={10} color={'#fff6ea'} />
          <spotLight position={[KEY.x, KEY.y, KEY.z]} target-position={[0.05, 0.7, -1.3]} angle={0.8} penumbra={1} intensity={fx.shadows ? 10 : 0.0001} decay={1.2}
            color={'#fff6ea'} castShadow={fx.shadows} shadow-mapSize={[2048, 2048]} shadow-radius={14} shadow-blurSamples={20} shadow-bias={-0.0006} />
          {fx.bounce && (
            <>
              {/* walls bounce their own colour into the room (colour bleeding) */}
              <rectAreaLight position={[-W + 0.02, H / 2, (F + B) / 2]} rotation={[0, -Math.PI / 2, 0]} width={F - B} height={H} intensity={0.4} color={pal.left} />
              <rectAreaLight position={[W - 0.02, H / 2, (F + B) / 2]} rotation={[0, Math.PI / 2, 0]} width={F - B} height={H} intensity={0.4} color={pal.right} />
              <rectAreaLight position={[0, 0.02, (F + B) / 2]} rotation={[Math.PI / 2, 0, 0]} width={2 * W} height={F - B} intensity={0.35} color={pal.floor} />
            </>
          )}
          {fx.rim && (
            <>
              {/* back light: from behind and above, toward the camera, to outline the gems and stands */}
              <spotLight position={[0.55, 1.9, B + 0.1]} target-position={[-0.2, 0.75, -0.6]} angle={0.5} penumbra={0.8} intensity={8} decay={1.5} color={'#eaf2ff'} />
              {/* background light: a soft pool on the back wall behind the subject, so it never sits on a flat wall */}
              <spotLight position={[0.0, 0.25, -1.9]} target-position={[0.0, 1.1, B]} angle={0.9} penumbra={1} intensity={3.5} decay={1.4} color={'#fff4e6'} />
              <spotLight position={[-0.6, 1.5, B + 0.1]} target-position={[0.27, 0.6, -1.0]} angle={0.5} penumbra={0.8} intensity={4} decay={1.5} color={'#ffe9d6'} />
            </>
          )}
        </>
      )}
    </>
  );
};

const BEATS: Record<string, {pos: number[]; look: number[]; fov: number; caption?: string}> = {
  hook: {pos: [0.0, 1.3, 1.05], look: [0.04, 0.88, -1.35], fov: 52, caption: 'Most people think diamonds sparkle because they’re shiny.'},
  close: {pos: [-0.04, 1.25, 0.15], look: [-0.14, 0.92, -1.0], fov: 34, caption: 'But a diamond bends light so hard, it splits into colours.'},
};

const PRESETS: Record<string, Fx> = {old: OLD, simple: SIMPLE, full: FULL};

export const Lab: React.FC<{preset: string; set?: Partial<Fx>; beat: string; label?: string}> = ({preset, set, beat, label}) => {
  const fr = useCurrentFrame();
  const fx: Fx = {...PRESETS[preset], ...(set ?? {})};
  const b = BEATS[beat];
  const dull = fx.palette === 'dull';
  return (
    <AbsoluteFill style={{background: PAL[fx.palette].bg}}>
      <Finish fr={fr} bloom={dull ? 0.45 : 0.3} vignette={dull ? 0.45 : 0.22}>
        <ThreeCanvas width={1080} height={1920} dpr={1.5} shadows
          onCreated={({gl}) => {
            gl.toneMapping = fx.tone === 'aces' ? THREE.ACESFilmicToneMapping : THREE.NeutralToneMapping;
            gl.toneMappingExposure = fx.tone === 'aces' ? 1.0 : 1.05;
            gl.shadowMap.type = fx.key === 'soft' ? THREE.VSMShadowMap : THREE.PCFSoftShadowMap;
          }}>
          <Cam pos={b.pos} look={b.look} fov={b.fov} />
          <Set fx={fx} fr={fr} beat={beat} />
        </ThreeCanvas>
      </Finish>
      {b.caption && (
        <div style={{position: 'absolute', top: 300, left: 90, right: 90, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 76, lineHeight: 1.08, letterSpacing: -1.2,
          color: '#ffffff', textShadow: '0 2px 4px rgba(0,0,0,0.35), 0 4px 28px rgba(0,0,0,0.45)'}}>{b.caption}</div>
      )}
      {label && (
        <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 44, color: '#fff',
          textShadow: '0 2px 10px rgba(0,0,0,0.7)'}}>{label}</div>
      )}
    </AbsoluteFill>
  );
};
