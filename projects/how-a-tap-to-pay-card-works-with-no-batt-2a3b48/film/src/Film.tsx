import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {
  L, DUR_S, AMBER, GOLD, CORAL, ICE, ramp, shotAt, project, P0, RANGE, cardPos, cardH, chipPos, chipOn, current, gate,
  CODE1, CODE2, codeGo, copyGo, code2Go, rejectAt, lineEnd, FOV,
} from './timeline';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const LINES = [
  'Your bank card has [no] [battery.]', "So where's the [power?]",
  'It comes from the [card] [reader.]',
  'The reader makes an invisible [magnetic] [field]', 'that flips back and forth', '[13] [million] times a second.',
  'Hidden inside your card,', 'a [loop] [of] [wire] runs around the edge.',
  'When that field passes through the loop,', 'it pushes [electricity] into the wire.',
  'And that wakes up a [tiny] [chip.]',
  'But the field fades [fast.]', 'Past about [four] [centimeters,|#FF6A4A]', 'the chip goes [dark.|#FF6A4A]',
  "That's why you have to tap [so] [close.]",
  "Once it's awake, the chip makes a", '[secret|#9FD4FF] [code,|#9FD4FF] just for this one payment.',
  'Copy that code, and it\'s [useless.|#FF6A4A]', 'The next payment needs a [brand|#9FD4FF] [new|#9FD4FF] one.',
  'No battery. Just a loop of wire,', 'a [chip,] and a [field.]',
];

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const MONO = `'DejaVu Sans Mono', monospace`;

// a label tied to a screen point by a short leader
const Tag: React.FC<{at: {x: number; y: number}; o: number; text: string; sub?: string; color: string; dx: number; dy: number; size?: number}> = ({at, o, text, sub, color, dx, dy, size = 54}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: at.x - 9, top: at.y - 9, width: 18, height: 18, borderRadius: 9, border: `3px solid ${color}`, opacity: o, boxShadow: `0 0 10px ${color}`}} />
      <div style={{position: 'absolute', left: at.x, top: at.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: at.x + dx, top: at.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o, textAlign: dx < 0 ? 'right' : 'left',
        font: `800 ${size}px ${SANS}`, color: '#fff', textShadow: shadow, whiteSpace: 'nowrap', lineHeight: 1.05}}>
        {text}{sub && <div style={{font: `700 ${Math.round(size * 0.6)}px ${SANS}`, color, letterSpacing: 2, marginTop: 4}}>{sub}</div>}
      </div>
    </>
  );
};

// a glass card (dark tint, bright edge) for readouts
const Card: React.FC<{o: number; x?: number; y: number; children: React.ReactNode; color: string; w?: number}> = ({o, x = 540, y, children, color, w}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, width: w, transform: `translate(-50%,-50%) translateY(${(1 - o) * 16}px)`, opacity: o,
    padding: '20px 36px', borderRadius: 28, background: 'linear-gradient(rgba(22,18,14,0.72), rgba(10,9,8,0.72))', border: `2px solid ${color}77`,
    boxShadow: `inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 40px rgba(0,0,0,0.5), 0 0 30px ${color}22`, color: '#fff', textAlign: 'center', whiteSpace: 'nowrap'}}>{children}</div>
);
const Small: React.FC<{c?: string; children: React.ReactNode}> = ({c = '#cfc6ba', children}) => <div style={{font: `700 34px ${SANS}`, letterSpacing: 4, color: c}}>{children}</div>;
const Big: React.FC<{c?: string; size?: number; mono?: boolean; children: React.ReactNode}> = ({c = '#fff', size = 66, mono, children}) =>
  <div style={{font: `800 ${size}px ${mono ? MONO : SANS}`, color: c, textShadow: c === '#fff' ? undefined : `0 0 24px ${c}66`, letterSpacing: mono ? 2 : -1, lineHeight: 1.12}}>{children}</div>;

// a code flying from a to b: each character leaves a little after the one before it
const Stream: React.FC<{t: number; a: THREE.Vector3; b: THREE.Vector3; go: number; code: string; color: string; o: number}> = ({t, a, b, go, code, color, o}) => {
  if (o <= 0.01 || go <= 0 || go >= 1) return null;
  const chars = code.replace(' ', '').split('');
  return (
    <>
      {chars.map((ch, i) => {
        const k = Math.min(1, Math.max(0, go * 1.6 - (chars.length - 1 - i) * 0.075));
        if (k <= 0 || k >= 1) return null;
        const p = project(t, a.clone().lerp(b, k).add(new THREE.Vector3(0, Math.sin(k * Math.PI) * 1.2, 0)));
        return <div key={i} style={{position: 'absolute', left: p.x, top: p.y, transform: 'translate(-50%,-50%)', font: `800 84px ${MONO}`, color, opacity: o,
          textShadow: `0 0 18px ${color}, 0 0 4px #fff`}}>{ch}</div>;
      })}
    </>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = shotAt(t);
  const between = (a: number, b: number, fi = 0.25, fo = 0.25) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const card = project(t, cardPos(t));
  const chip = project(t, chipPos(t));
  const tap = project(t, P0);
  const h = cardH(t);
  const flip = Math.sin(t * Math.PI * 2 * 0.9);
  const code = chipPos(t), glass = P0.clone().add(new THREE.Vector3(0.3, 0.1, 0));
  return (
    <AbsoluteFill style={{background: '#050407'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: FOV, near: 0.1, far: 2000}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} fr={fr} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>

      {s.name === 'hook' && <Tag at={card} o={between(0.5, s.b, 0.3, 0.1)} text="NO BATTERY" sub="0 VOLTS INSIDE" color={CORAL} dx={-90} dy={330} size={62} />}
      {s.name === 'reader' && <Tag at={tap} o={between(L[1] + 0.5, s.b, 0.3, 0.1)} text="THE READER" sub="THE POWER SOURCE" color={AMBER} dx={80} dy={330} size={56} />}
      {s.name === 'field' && (
        <Card o={between(L[2] + 1.2, s.b, 0.3, 0.1)} y={1560} color={AMBER} w={860}>
          <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 26}}>
            <div style={{font: `900 84px ${SANS}`, color: GOLD, transform: `rotate(${flip > 0 ? 0 : 180}deg)`, textShadow: `0 0 24px ${AMBER}`}}>↑</div>
            <div><Big c={GOLD} size={62}>13.56 MILLION</Big><Small>FLIPS PER SECOND · SHOWN SLOWED</Small></div>
          </div>
        </Card>
      )}
      {s.name === 'coil' && (
        <>
          <Tag at={project(t, cardPos(t).add(new THREE.Vector3(0.6, 0, 2.37)))} o={between(L[3] + 1.0, L[4] + 0.9, 0.3, 0.2)} text="LOOP OF WIRE" sub="THE ANTENNA" color={AMBER} dx={-60} dy={560} size={54} />
          <Card o={between(L[4] + 1.0, s.b, 0.3, 0.1)} y={1750} color={AMBER}><Big c={GOLD} size={58}>FIELD → CURRENT</Big></Card>
        </>
      )}
      {s.name === 'chip' && <Tag at={chip} o={between(L[5] + 0.5, s.b, 0.3, 0.1)} text="CHIP: AWAKE" sub="NO BATTERY NEEDED" color={GOLD} dx={60} dy={330} size={58} />}
      {s.name === 'range' && (() => {
        const tick = project(t, new THREE.Vector3(-6.2 + 0.6, P0.y + RANGE, 3.0));
        const on = gate(t) > 0.5;
        return (
          <>
            <Tag at={tick} o={between(L[6] + 0.4, s.b, 0.3, 0.1)} text="4 cm" sub="RELIABLE RANGE" color={GOLD} dx={-90} dy={150} size={60} />
            <Tag at={chip} o={between(L[6] + 0.5, s.b, 0.3, 0.1)} text={`${(h - 0.04).toFixed(1)} cm`} sub={on ? 'CHIP ON' : 'CHIP OFF'} color={on ? GOLD : CORAL} dx={170} dy={40} size={56} />
            <Card o={between(L[7] + 0.4, s.b, 0.3, 0.1)} y={1640} color={AMBER}><Big c={GOLD} size={64}>TAP CLOSE</Big></Card>
          </>
        );
      })()}
      {s.name === 'code' && (
        <>
          <Stream t={t} a={code} b={glass} go={codeGo(t)} code={CODE1} color={ICE} o={1} />
          <Card o={between(L[8] + 1.2, L[9] + 0.2, 0.3, 0.2)} y={1560} color={ICE} w={760}>
            <Small c={ICE}>ONE-TIME CODE</Small><Big mono c="#e8f4ff" size={76}>{CODE1}</Big><Small>THIS PAYMENT ONLY</Small>
          </Card>
          {/* the copy: a coral duplicate replayed to the reader */}
          <Card o={between(L[9] + 0.15, L[9] + 0.9, 0.25, 0.15)} y={1560} color={CORAL} w={760}>
            <Small c={CORAL}>COPIED CODE</Small><Big mono c={CORAL} size={76}>{CODE1}</Big>
          </Card>
          <Stream t={t} a={glass.clone().add(new THREE.Vector3(-4.5, 5, 3))} b={glass} go={copyGo(t)} code={CODE1} color={CORAL} o={1} />
          <Card o={between(rejectAt(), L[9] + 2.7, 0.15, 0.2)} y={1560} color={CORAL}><Big c={CORAL} size={80}>REJECTED</Big><Small>ALREADY USED</Small></Card>
          <Stream t={t} a={code} b={glass} go={code2Go(t)} code={CODE2} color={ICE} o={1} />
          <Card o={between(L[9] + 2.7, lineEnd(9) + 0.1, 0.3, 0.15)} y={1560} color={ICE} w={760}>
            <Small c={ICE}>NEXT PAYMENT · NEW CODE</Small><Big mono c="#e8f4ff" size={76}>{CODE2}</Big>
          </Card>
        </>
      )}
      {s.name === 'end' && (
        <Card o={between(L[10] + 0.3, DUR_S + 1, 0.3, 0.3)} y={1560} color={AMBER} w={820}>
          <Big c={GOLD} size={78}>NO BATTERY</Big><Small>A FIELD · A LOOP OF WIRE · A CHIP</Small>
        </Card>
      )}

      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="6,5,8" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
// unused helpers kept typed
void chipOn; void current;
