import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile, delayRender, continueRender} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, GREY, CORAL, ramp} from './timeline';
import {planAt, project, heightOf, TOWER, TOWER_X, MUG_X, MUG_Z, MOON, R_M, R_E} from './plan';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const LINES = [
  'If you could fold paper [42] times,', 'it would reach the [Moon.]',
  'A sheet is only a [tenth] of a millimeter thick.',
  'But every fold [doubles] it.',
  'Ten folds? About as tall as a [mug.]',
  'Now pause and guess.', 'How many folds to pass', 'the [tallest] [building?]',
  'Just [23.]',
  'At 30 folds, it reaches [space.]',
  "At 42, it's over [400,000] kilometers tall.", 'Past the [Moon.]',
  'In real life, the record', 'is just [12|#FF6A4A] folds.',
  "That's how fast [doubling] grows.",
];

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const fmtH = (h: number) => {
  if (h < 0.01) return `${(h * 1000).toFixed(1)} mm`;
  if (h < 1) return `${Math.round(h * 100)} cm`;
  if (h < 1000) return `${Math.round(h)} m`;
  return `${Math.round(h / 1000).toLocaleString('en-US')} km`;
};

const Counter: React.FC<{t: number; o: number}> = ({t, o}) => {
  if (o <= 0.01) return null;
  const p = planAt(t); const n = Math.round(p.n); const h = heightOf(n);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1490, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 26, opacity: o,
      font: `800 64px ${SANS}`, color: '#EDE6DC', textShadow: shadow}}>
      <span style={{font: `800 132px ${SANS}`, color: AMBER, textShadow: `${shadow}, 0 0 40px ${AMBER}88`, minWidth: 150, textAlign: 'right', letterSpacing: -3}}>{n}</span>
      <span style={{font: `700 40px ${SANS}`, letterSpacing: 3, color: '#cfc6ba'}}>{n === 1 ? 'FOLD' : 'FOLDS'}</span>
      <span style={{minWidth: 300}}>{fmtH(h)}</span>
    </div>
  );
};

// a label tied to a world point by a short leader
const Tag: React.FC<{at: {x: number; y: number}; o: number; text: string; sub?: string; color: string; dx: number; dy: number}> = ({at, o, text, sub, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: at.x, top: at.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: at.x - 7, top: at.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: at.x + dx, top: at.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o, textAlign: dx < 0 ? 'right' : 'left',
        font: `800 58px ${SANS}`, color: '#fff', textShadow: shadow, whiteSpace: 'nowrap', lineHeight: 1.05}}>
        {text}{sub && <div style={{font: `700 34px ${SANS}`, color, letterSpacing: 2}}>{sub}</div>}
      </div>
    </>
  );
};

const Card: React.FC<{o: number; y: number; children: React.ReactNode; color: string; size?: number}> = ({o, y, children, color, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: 'rgba(12,9,7,0.62)', border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color, letterSpacing: 3, textShadow: `0 0 20px ${color}66`, whiteSpace: 'nowrap', textAlign: 'center'}}>{children}</div>
);

const useTextures = () => {
  const [tex, setTex] = useState<{day: THREE.Texture; night: THREE.Texture} | null>(null);
  const [h] = useState(() => delayRender('textures'));
  useEffect(() => {
    const L = new THREE.TextureLoader();
    Promise.all(['earth_day.jpg', 'earth_night.jpg'].map((f) => L.loadAsync(staticFile(f)))).then(([day, night]) => {
      day.colorSpace = THREE.SRGBColorSpace; night.colorSpace = THREE.SRGBColorSpace; day.anisotropy = night.anisotropy = 8;
      setTex({day, night}); continueRender(h);
    });
  }, [h]);
  return tex;
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const tex = useTextures();
  const p = planAt(t);
  const between = (a: number, b: number, fi = 0.25, fo = 0.25) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
  // hook: the big number, the thread at the Moon
  const moonAt = project(p, MOON.x - R_M * 0.7, MOON.y + R_M * 0.7, MOON.z);
  const moonTag = p.world === 'space' && p.S < 8e7 ? (t < T.sheet ? between(0.5, T.sheet, 0.4, 0.15) : between(T.past + 0.6, T.record, 0.3, 0.15)) : 0;
  // desk: the sheet's thickness, then the mug
  const edge = project(p, 0.0, 0.0001, 0.148);
  const mugTop = project(p, MUG_X, 0.1, MUG_Z);
  const towerTop = project(p, TOWER_X, TOWER, -150);
  const tipAt = project(p, 0, heightOf(p.n), 0);
  const earthAt = project(p, 0, -R_E * 0.3, 0);
  const moonFar = project(p, MOON.x, MOON.y, MOON.z);
  const farO = p.world === 'space' && p.S > 1.5e8 && t < T.record ? ramp(p.S, 1.5e8, 4e8) : 0;
  const spaceLine = project(p, 0, 1.0e5, 0);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const guessO = between(T.tallest + 0.2, T.just + 0.05, 0.3, 0.12);
  const dots = [0, 1, 2].map((i) => ramp(t, T.guessEnd + 0.15 + i * 0.4, T.guessEnd + 0.3 + i * 0.4));
  const counterO = t < T.sheet ? 1 - ramp(t, T.sheet - 0.1, T.sheet) : between(T.fold - 0.1, T.voEnd + 1.2, 0.3, 0.4);
  return (
    <AbsoluteFill style={{background: '#050403'}}>
      <Finish fr={fr} bloom={0.9}>
        <AbsoluteFill>
          {tex && (
            <ThreeCanvas width={1080} height={1920} camera={{fov: 35, near: 0.002, far: 2e4}} gl={{antialias: true}} dpr={1}>
              <Scene t={t} tex={tex} />
            </ThreeCanvas>
          )}
        </AbsoluteFill>
      </Finish>
      <Tag at={moonAt} o={moonTag} text="THE MOON" sub="384,400 km away" color="#D9DEE8" dx={-120} dy={moonAt.y < 700 ? 260 : -150} />
      <Tag at={earthAt} o={farO} text="EARTH" color="#8FB0FF" dx={170} dy={-250} />
      <Tag at={moonFar} o={farO} text="MOON" color="#D9DEE8" dx={-170} dy={moonFar.y < 720 ? 230 : 40} />
      <Card o={between(T.thin - 0.1, T.fold, 0.3, 0.2)} y={1500} color={GOLD} size={60}>ONE SHEET: 0.1 mm</Card>
      <Tag at={mugTop} o={between(T.mug - 0.15, T.pause, 0.3, 0.12)} text="10 cm" sub="A MUG" color="#D9D2CA" dx={-40} dy={-200} />
      <Tag at={towerTop} o={p.world === 'city' && p.S < 5000 ? between(T.how, T.space + 0.6, 0.3, 0.3) : 0} text="828 m" sub="TALLEST BUILDING" color="#C9D4F0" dx={-90} dy={110} />
      <Tag at={spaceLine} o={p.world !== 'desk' && t > T.space ? between(T.reaches - 0.1, T.at42 + 0.9, 0.3, 0.3) * ramp(spaceLine.y, 620, 760) : 0} text="SPACE" sub="100 km up" color="#8FB0FF" dx={130} dy={-60} />
      {p.world === 'city' && t < T.just + 0.3 && (() => { const b = project(p, 0, 0, 0); const o = between(T.pause + 0.2, T.just + 0.3, 0.3, 0.3);
        return o > 0.01 && <div style={{position: 'absolute', left: b.x - 34, top: b.y - 34, width: 68, height: 68, borderRadius: 34, border: `4px solid ${AMBER}`, opacity: o * (0.6 + 0.4 * Math.sin(t * 6)), boxShadow: `0 0 18px ${AMBER}`}} />; })()}
      {/* the guess */}
      {guessO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1060, textAlign: 'center', opacity: guessO}}>
          <div style={{font: `800 200px ${SANS}`, color: AMBER, textShadow: `${shadow}, 0 0 50px ${AMBER}88`, lineHeight: 1}}>?</div>
          <div style={{display: 'flex', justifyContent: 'center', gap: 26, marginTop: 10}}>
            {dots.map((d, i) => <div key={i} style={{width: 26, height: 26, borderRadius: 13, background: d > 0.5 ? AMBER : 'rgba(255,255,255,0.18)', boxShadow: d > 0.5 ? `0 0 16px ${AMBER}` : 'none', transform: `scale(${1 + 0.3 * d * (1 - d) * 4})`}} />)}
          </div>
          <div style={{font: `700 40px ${SANS}`, color: '#EDE6DC', letterSpacing: 3, marginTop: 18, textShadow: shadow, lineHeight: 1.25}}>HOW MANY FOLDS<br />TO PASS IT?</div>
        </div>
      )}
      <Counter t={t} o={counterO * (1 - guessO)} />
      {/* the record, and the ghost of the 42 folds it never reaches */}
      {t > T.record && (
        <>
          <div style={{position: 'absolute', left: tipAt.x - 2, top: 0, height: Math.max(0, tipAt.y), width: 4, opacity: between(T.record + 0.5, DUR_S, 0.5, 0.4) * 0.8,
            backgroundImage: `repeating-linear-gradient(to top, ${GREY} 0 18px, transparent 18px 34px)`}} />
          <Card o={between(T.record + 0.3, T.doubling + 0.08, 0.35, 0.12)} y={720} color={CORAL}>WORLD RECORD: 12 FOLDS</Card>
          <Card o={between(T.doubling - 0.02, DUR_S, 0.12, 0.4)} y={720} color={GOLD} size={64}>×2 ×2 ×2 … = THE MOON</Card>
        </>
      )}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="8,6,4" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
