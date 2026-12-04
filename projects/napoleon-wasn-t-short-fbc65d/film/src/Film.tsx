import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, RED, ICE, GREY, ramp, win, flip} from './timeline';
import {project, shotOf} from './cam';
import {NAP_H, AVG_H, STICK, STICK_H, MEN, R, C, CARD_W, CARD_H, PIED, FOOT} from './world';
import {RULER_0} from './props';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label pill at a screen point
const Pill: React.FC<{x: number; y: number; o: number; color: string; text: string; sub?: string; size?: number; solid?: boolean}> = ({x, y, o, color, text, sub, size = 46, solid}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * o})`, opacity: o, padding: '8px 24px', borderRadius: 28,
    background: solid ? `${color}e8` : 'rgba(12,8,6,0.82)', border: `2px solid ${color}aa`, textAlign: 'center', whiteSpace: 'nowrap'}}>
    <div style={{font: `800 ${size}px ${SANS}`, color: solid ? '#160c06' : color, lineHeight: 1.1}}>{text}</div>
    {sub && <div style={{font: `700 ${Math.round(size * 0.62)}px ${SANS}`, color: solid ? '#160c06' : '#f3e6d2', letterSpacing: 2}}>{sub}</div>}
  </div>
);
const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; dim?: boolean; size?: number}> = ({o, children, color, y = 1500, dim, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 36px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.8)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap', textAlign: 'center'}}>{children}</div>
);
const Line: React.FC<{a: {x: number; y: number}; b: {x: number; y: number}; o: number; color: string; w?: number; dash?: string; draw?: number}> = ({a, b, o, color, w = 6, dash, draw = 1}) => o <= 0.01 ? null : (
  <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
    <line x1={a.x} y1={a.y} x2={a.x + (b.x - a.x) * draw} y2={a.y + (b.y - a.y) * draw} stroke={color} strokeWidth={w} strokeDasharray={dash} strokeLinecap="round" />
  </svg>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const shot = shotOf(t);
  const stage = shot === 'A' || shot === 'A2' || shot === 'E';

  // the slider's reading, right of the stick at head height
  const tagP = project(t, V(STICK.x + 0.07, NAP_H, STICK.z));
  const fl = flip(t);
  // rulers: the two 12 marks (French higher) and the 1-inch marks
  const fr12 = project(t, V(R.x - 0.02, RULER_0 + PIED, 0.03)), en12 = project(t, V(R.x + 0.02, RULER_0 + FOOT, 0.03));
  // lineup lines
  const avgA = project(t, V(MEN[0].x - 0.22, AVG_H, -0.25)), avgB = project(t, V(MEN[3].x + 0.22, AVG_H, -0.25));
  const napA = project(t, V(-0.2, NAP_H, 0)), napB = project(t, V(0.2, NAP_H, 0));
  // the tiny figure on the cartoon card (canvas 1500x1100, figure near (1028, 470))
  const tiny = project(t, V(C.x + (1028 / 1500 - 0.5) * CARD_W, 1.0 + (0.5 - 470 / 1100) * CARD_H, 0.01));
  const stamp = ramp(t, T.myth - 0.05, T.myth + 0.18);

  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.5}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.02, far: 300}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>

      {/* l01 hook: the myth in red */}
      <Card o={win(t, 0, T.after, 0.01, 0.25)} color={RED} dim size={60}>SHORT? ✗</Card>
      {/* l02 */}
      <Card o={win(t, T.after + 0.1, T.fiveTwo, 0.25, 0.2)} color={GOLD} dim size={44}>HIS DOCTOR MEASURED HIM, 1821</Card>
      {stage && <>
        <Pill x={Math.min(tagP.x + 150, 925)} y={tagP.y} o={win(t, T.fiveTwo - 0.05, T.inEng + 0.1, 0.2, 0.15)} color={AMBER} text="5 FT 2 IN" sub="FRENCH FEET" size={50} />
        <Pill x={Math.min(tagP.x + 150, 925)} y={tagP.y} o={win(t, T.seven - 0.05, T.tall + 0.2, 0.2, 0.2)} color={ICE} text="5 FT 7 IN" sub="ENGLISH FEET" size={50} />
        <Card o={win(t, T.metre, T.tall + 0.2, 0.2, 0.2)} color={GOLD} size={60}>SAME MAN = 1.69 m</Card>
        {/* the lineup: the average men's dashed line, his gold one just above */}
        <Line a={avgA} b={avgB} o={ramp(t, T.most - 0.1, T.most + 0.3) * (1 - ramp(t, T.so - 0.3, T.so))} color={GREY} w={5} dash="16 12" />
        <Line a={napA} b={napB} o={ramp(t, T.bit - 0.2, T.bit + 0.2) * (1 - ramp(t, T.so - 0.3, T.so))} color={GOLD} w={7} />
        <Pill x={540} y={1410} o={win(t, T.most, T.so, 0.25, 0.25)} color={GREY} text="AVERAGE MAN ~1.65 m" size={46} />
        <Pill x={540} y={1560} o={win(t, T.bit - 0.1, T.so, 0.25, 0.25)} color={GOLD} text="NAPOLEON 1.69 m" size={44} solid />
      </>}

      {shot === 'R' && <>
        <Line a={{x: fr12.x - 230, y: fr12.y}} b={{x: fr12.x + 10, y: fr12.y}} o={ramp(t, T.longer - 0.1, T.longer + 0.3)} color={AMBER} w={6} />
        <Line a={{x: en12.x - 10, y: en12.y}} b={{x: en12.x + 230, y: en12.y}} o={ramp(t, T.longer - 0.1, T.longer + 0.3)} color={ICE} w={6} />
        <Pill x={540} y={1450} o={win(t, T.but + 0.15, T.inEng, 0.25, 0.15)} color={AMBER} text="1 FRENCH INCH = 2.71 cm" size={42} />
        <Pill x={540} y={1560} o={win(t, T.inch, T.inEng, 0.25, 0.15)} color={ICE} text="1 ENGLISH INCH = 2.54 cm" size={42} />
        <Pill x={540} y={1330} o={win(t, T.longer + 0.2, T.inEng, 0.25, 0.15)} color={AMBER} text="+2 cm EVERY FOOT" size={40} solid />
      </>}

      {shot === 'K' && <>
        <Card o={win(t, T.british - 0.05, T.myth, 0.2, 0.2)} color={GOLD} dim y={1500} size={50}>BRITISH CARTOONS</Card>
        {(() => { const o = ramp(t, T.tiny - 0.1, T.tiny + 0.25); return o > 0.01 && <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
          <circle cx={tiny.x} cy={tiny.y} r={(70 + 16 * (1 - o)) * (2.6 / Math.max(2.4, 2.6))} fill="none" stroke={RED} strokeWidth={7} /></svg>; })()}
      </>}

      {shot === 'E' && <>
        <Pill x={Math.min(tagP.x + 150, 925)} y={tagP.y} o={ramp(t, T.myth + 0.2, T.myth + 0.5)} color={GOLD} text="1.69 m" size={54} solid />
        <div style={{position: 'absolute', left: 540, top: 1470, transform: `translate(-50%,-50%) rotate(-6deg) scale(${1 + 0.8 * (1 - stamp)})`, opacity: stamp,
          padding: '14px 40px', border: `8px solid ${RED}`, borderRadius: 18, font: `900 96px ${SANS}`, color: RED, letterSpacing: 6, whiteSpace: 'nowrap', background: 'rgba(12,8,6,0.55)'}}>MYTH BUSTED</div>
        <Pill x={540} y={1690} o={win(t, T.ruler2 + 0.1, DUR_S + 1, 0.25)} color={fl > 0.5 ? ICE : AMBER} text="SAME 1.69 m" sub={fl > 0.5 ? 'ON ENGLISH FEET' : 'ON FRENCH FEET'} size={54} />
      </>}

      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" boxed />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
