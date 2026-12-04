import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile, delayRender} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas, settle} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene, PODIUM_DX} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, RED, ICE, ramp, win} from './timeline';
import {project, shotOf, rightAt} from './cam';
import {G, X2, EV_H, MK_ABOVE, FLOOR, onGlobe, EVEREST, CHIMBORAZO, SPIKE_EV, SPIKE_CH} from './world';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const useEarth = () => {
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  const [handle] = useState(() => delayRender('earth texture'));
  useEffect(() => {
    new THREE.TextureLoader().loadAsync(staticFile('earth_day.jpg')).then((d) => {
      d.colorSpace = THREE.SRGBColorSpace; d.anisotropy = 8; setTex(d); settle(handle);
    });
  }, [handle]);
  return tex;
};
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label pill at a screen point
const Pill: React.FC<{x: number; y: number; o: number; color: string; text: string; sub?: string; size?: number; solid?: boolean}> = ({x, y, o, color, text, sub, size = 46, solid}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * o})`, opacity: o, padding: '8px 24px', borderRadius: 28,
    background: solid ? `${color}e8` : 'rgba(12,8,6,0.82)', border: `2px solid ${color}aa`, textAlign: 'center', whiteSpace: 'nowrap'}}>
    <div style={{font: `800 ${size}px ${SANS}`, color: solid ? '#160c06' : color, lineHeight: 1.1}}>{text}</div>
    {sub && <div style={{font: `700 ${Math.round(size * 0.7)}px ${SANS}`, color: solid ? '#160c06' : '#f3e6d2', letterSpacing: 2}}>{sub}</div>}
  </div>
);
const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; dim?: boolean; size?: number}> = ({o, children, color, y = 1560, dim, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 36px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.78)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap', textAlign: 'center'}}>{children}</div>
);
// a measuring bar between two screen points, drawn from a to b by `draw`, with end ticks
const Bar: React.FC<{a: {x: number; y: number}; b: {x: number; y: number}; draw: number; o: number; color: string; w?: number}> = ({a, b, draw, o, color, w = 12}) => {
  if (o <= 0.01 || draw <= 0.001) return null;
  const e = {x: a.x + (b.x - a.x) * draw, y: a.y + (b.y - a.y) * draw};
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
      <defs><filter id="bg"><feGaussianBlur stdDeviation="6" /></filter></defs>
      <line x1={a.x} y1={a.y} x2={e.x} y2={e.y} stroke={color} strokeWidth={w * 2} opacity={0.35} filter="url(#bg)" />
      <line x1={a.x} y1={a.y} x2={e.x} y2={e.y} stroke={color} strokeWidth={w} strokeLinecap="butt" />
      <line x1={a.x - 26} y1={a.y} x2={a.x + 26} y2={a.y} stroke={color} strokeWidth={6} />
      <line x1={e.x - 26} y1={e.y} x2={e.x + 26} y2={e.y} stroke={color} strokeWidth={6} />
    </svg>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const earth = useEarth();
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const shot = shotOf(t);
  const cut = shot === 'A' || shot === 'B';

  // Everest bar: drawn up from the waterline on "Its peak"; on "Taller than" it slides over to stand beside Mauna Kea's, bottoms aligned
  // across at sea level first, then down into the tank beside Mauna Kea's bar (never underwater next to Everest)
  const slide = ramp(t, T.taller - 0.1, T.taller + 0.4), drop = ramp(t, T.taller + 0.35, T.taller + 0.75);
  const evX = -1.52 + (1.62 - -1.52) * slide, evY0 = FLOOR * drop, evZ = 0.8;
  const evA = project(t, V(evX, evY0, evZ)), evB = project(t, V(evX, evY0 + EV_H, evZ));
  const evDraw = ramp(t, T.its - 0.05, T.sea + 0.1);
  // Mauna Kea bar: blue under water on "deep under", then gold above it on "From bottom"
  const mkA = project(t, V(1.98, FLOOR, 0.95)), mkW = project(t, V(1.98, 0, 0.95)), mkB = project(t, V(1.98, MK_ABOVE, 0.95));
  const wDraw = ramp(t, T.deep - 0.05, T.deep + 0.7), gDraw = ramp(t, T.bottom, T.ten + 0.2);
  const sea0 = project(t, V(-1.75, 0, 0.95)), sea1 = project(t, V(2.05, 0, 0.95));

  // globe: centre, the two summits, and the ring at Everest's reach
  const gc = project(t, G);
  const evTip = onGlobe(t, EVEREST.lat, EVEREST.lon, SPIKE_EV), chTip = onGlobe(t, CHIMBORAZO.lat, CHIMBORAZO.lon, SPIKE_CH);
  const pE = project(t, evTip), pC = project(t, chTip);
  const rp = project(t, G.clone().add(rightAt(t).multiplyScalar(evTip.distanceTo(G)))), ringR = Math.hypot(rp.x - gc.x, rp.y - gc.y);  // Everest's true reach, not its foreshortened screen distance
  const evPin = ramp(t, T.far + 0.2, T.far + 0.8), ring = ramp(t, T.notEv, T.notEv + 0.6), chPin = ramp(t, T.chimbo, T.chimbo + 0.6);

  const pod = (i: number) => project(t, V(X2.x + (i - 1) * PODIUM_DX, -0.02, 0.45));
  const podTop = (i: number) => project(t, V(X2.x + (i - 1) * PODIUM_DX, 0.36, 0.3));
  const podK = [T.highest, T.tallest2, T.farthest2].map((a) => ramp(t, a - 0.1, a + 0.25));

  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.55}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.02, far: 300}} gl={{antialias: true}} dpr={1}>
            {earth && <Scene t={t} earth={earth} />}
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>

      {cut && <>
        {/* sea level: a dashed ice line across the tank front */}
        {(() => { const o = ramp(t, T.sea - 0.1, T.sea + 0.3); return o > 0.01 && <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
          <line x1={sea0.x} y1={sea0.y} x2={sea1.x} y2={sea1.y} stroke={ICE} strokeWidth={4} strokeDasharray="18 12" /></svg>; })()}
        <Pill x={Math.max(150, sea0.x + 120)} y={sea0.y + 44} o={win(t, T.but + 0.3, T.deep + 0.2, 0.25, 0.3)} color={ICE} text="SEA LEVEL" size={34} />
        <Bar a={evA} b={evB} draw={evDraw} o={1} color={GOLD} />
        <Pill x={evB.x + (slide > 0.5 ? -150 : 140)} y={evB.y + (slide > 0.5 ? 40 : -10)} o={evDraw > 0.95 ? 1 : 0} color={GOLD} text="8,849 m" sub="EVEREST" size={44} />
        <Bar a={mkA} b={mkW} draw={wDraw} o={1} color={ICE} />
        <Pill x={Math.min(900, mkA.x - 170)} y={(mkA.y + mkW.y) / 2} o={win(t, T.deep + 0.3, T.taller, 0.3, 0.3)} color={ICE} text="~6,000 m" sub="UNDER WATER" size={40} />
        <Bar a={mkW} b={mkB} draw={gDraw} o={1} color={AMBER} />
        <Pill x={Math.min(930, mkB.x - 40)} y={mkB.y - 70} o={ramp(t, T.ten, T.ten + 0.3)} color={AMBER} text="10,200 m" sub="MAUNA KEA" size={44} solid />
      </>}
      {/* l01 hook */}
      <Card o={win(t, 0.35, T.its - 0.05, 0.25, 0.25)} color={GOLD} y={1560} size={54}>HIGHEST ✓</Card>
      <Card o={win(t, T.notT - 0.05, T.its - 0.05, 0.2, 0.25)} color={RED} dim y={1690} size={54}>TALLEST? ✗</Card>
      {/* l02 */}
      <Card o={win(t, T.sea, T.but - 0.05, 0.2, 0.2)} color={GOLD} dim y={1640} size={46}>ABOVE SEA LEVEL</Card>
      {/* l03-l04 */}
      <Card o={win(t, T.but + 0.2, T.deep - 0.05, 0.2, 0.2)} color={AMBER} dim y={1640} size={46}>MAUNA KEA, HAWAII</Card>
      <Card o={win(t, T.bottom, T.taller - 0.05, 0.2, 0.2)} color={AMBER} dim y={1640} size={46}>BASE TO PEAK</Card>
      <Card o={win(t, T.taller + 0.1, T.far - 0.05, 0.2, 0.2)} color={AMBER} y={1640} size={50}>TALLER THAN EVEREST</Card>

      {shot === 'C' && <>
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
          <defs><filter id="gg"><feGaussianBlur stdDeviation="5" /></filter></defs>
          <circle cx={gc.x} cy={gc.y} r={ringR} fill="none" stroke={GOLD} strokeWidth={3} strokeDasharray="14 10" opacity={0.85 * ring} />
          <line x1={gc.x} y1={gc.y} x2={gc.x + (pE.x - gc.x) * evPin} y2={gc.y + (pE.y - gc.y) * evPin} stroke={GOLD} strokeWidth={6} opacity={evPin} />
          <circle cx={gc.x} cy={gc.y} r={9} fill={GOLD} opacity={evPin} />
          <line x1={gc.x} y1={gc.y} x2={gc.x + (pC.x - gc.x) * chPin} y2={gc.y + (pC.y - gc.y) * chPin} stroke={AMBER} strokeWidth={8} opacity={chPin} />
          <line x1={gc.x} y1={gc.y} x2={gc.x + (pC.x - gc.x) * chPin} y2={gc.y + (pC.y - gc.y) * chPin} stroke={AMBER} strokeWidth={18} opacity={0.4 * chPin} filter="url(#gg)" />
          {/* the part of Chimborazo's pin past Everest's reach ring: the "+2 km" */}
          {(() => { const L = Math.hypot(pC.x - gc.x, pC.y - gc.y), k = Math.min(1, ringR / L), o = ramp(t, T.pokes - 0.1, T.pokes + 0.3);
            return o > 0.01 && <line x1={gc.x + (pC.x - gc.x) * k} y1={gc.y + (pC.y - gc.y) * k} x2={pC.x} y2={pC.y} stroke="#fff3d6" strokeWidth={14} strokeLinecap="round" opacity={o} />; })()}
          {chPin > 0.95 && <circle cx={pC.x} cy={pC.y} r={12 + 4 * Math.sin(t * 6)} fill={AMBER} opacity={0.9} filter="url(#gg)" />}
        </svg>
        <Pill x={pE.x - 120} y={pE.y - 120} o={win(t, T.far + 0.5, T.chimbo + 0.4, 0.3, 0.3)} color={GOLD} text="EVEREST" size={40} />
        <Pill x={pC.x + 150} y={pC.y + 130} o={win(t, T.chimbo + 0.3, T.highest, 0.3, 0.2)} color={AMBER} text="CHIMBORAZO" sub="ECUADOR" size={40} solid />
        <Card o={win(t, T.far + 0.1, T.bulges - 0.05, 0.2, 0.2)} color={GOLD} dim y={1560} size={44}>FARTHEST FROM THE CENTRE?</Card>
        <Card o={win(t, T.bulges, T.pokes - 0.05, 0.2, 0.2)} color={GOLD} dim y={1560} size={44}>EARTH BULGES AT THE EQUATOR</Card>
        <Card o={win(t, T.pokes, T.highest, 0.2, 0.2)} color={AMBER} y={1560} size={50}>+2 KM FARTHER OUT</Card>
        <div style={{position: 'absolute', left: 540, top: 1680, transform: 'translateX(-50%)', opacity: 0.75 * ramp(t, T.bulges + 0.3, T.bulges + 0.7),
          font: `700 30px ${SANS}`, color: '#d9c8b0', letterSpacing: 3, whiteSpace: 'nowrap'}}>BULGE EXAGGERATED</div>
      </>}

      {shot === 'D' && <>
        {['EVEREST', 'MAUNA KEA', 'CHIMBORAZO'].map((n, i) => <div key={n} style={{position: 'absolute', left: pod(i).x, top: pod(i).y + 40, transform: 'translateX(-50%)', textAlign: 'center',
          font: `700 30px ${SANS}`, color: '#f3e6d2', letterSpacing: 2, whiteSpace: 'nowrap', opacity: 0.85}}>{n}</div>)}
        {[['HIGHEST', '8,849 m'], ['TALLEST', '10,200 m'], ['FARTHEST', 'FROM CENTRE']].map(([a, b], i) =>
          <Pill key={a} x={pod(i).x} y={pod(i).y + 140} o={podK[i]} color={i === 1 ? AMBER : GOLD} text={a} sub={b} size={44} solid />)}
        <Card o={win(t, T.three + 0.1, DUR_S + 1, 0.25)} color={GOLD} y={1720} size={56}>MYTH BUSTED</Card>
      </>}

      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" boxed />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
