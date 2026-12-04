import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile, delayRender, continueRender} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene, RECORD_POS} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, BLUE, ramp} from './timeline';
import {rigAt, project, headAt, sunDist, JUP, SAT, EARTH0, HELIOPAUSE, uAtDist} from './rig';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const LINES = [
  'It left Earth in [1977.]', 'We can still [hear] it.',
  'This is [Voyager] [1.]',
  'It flew past [Jupiter,|#E6C9A0]', 'then [Saturn,|#E6D3A8]', 'and it never [stopped.]',
  "Today it's almost 26 [billion]", 'kilometers away.',
  'Its radio is about as strong', 'as a [fridge] [light] [bulb.]',
  'Its signal moves', 'at the speed of [light,]',
  'and it takes a [whole] [day]', 'to reach us.',
  'It carries a [golden] [record]', 'with the sounds of [Earth.|#7FA8FF]',
  'Rain. A heartbeat.', 'Hello in [55] languages.',
  'In case anyone out there', 'ever [finds] it.',
];

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';

// a label tied to a world point by a short leader
const Tag: React.FC<{at: {x: number; y: number}; o: number; text: string; sub?: string; color: string; dx: number; dy: number}> = ({at, o, text, sub, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: at.x, top: at.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: at.x + dx, top: at.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o, textAlign: dx < 0 ? 'right' : 'left',
        font: `800 56px ${SANS}`, color: '#fff', textShadow: shadow, whiteSpace: 'nowrap', lineHeight: 1.05}}>
        {text}{sub && <div style={{font: `700 34px ${SANS}`, color, letterSpacing: 2}}>{sub}</div>}
      </div>
    </>
  );
};

const Card: React.FC<{o: number; y: number; children: React.ReactNode; color: string; size?: number}> = ({o, y, children, color, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: 'rgba(10,8,6,0.62)', border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color, letterSpacing: 3, textShadow: `0 0 20px ${color}66`, whiteSpace: 'nowrap', textAlign: 'center'}}>{children}</div>
);

const useTextures = () => {
  const [tex, setTex] = useState<{day: THREE.Texture} | null>(null);
  const [h] = useState(() => delayRender('textures'));
  useEffect(() => {
    new THREE.TextureLoader().loadAsync(staticFile('earth_day.jpg')).then((day) => {
      day.colorSpace = THREE.SRGBColorSpace; setTex({day}); continueRender(h);
    });
  }, [h]);
  return tex;
};

const KM_PER_AU = 1.496e8;
const fmtKm = (km: number) => Math.round(km).toLocaleString('en-US');

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const tex = useTextures();
  const r = rigAt(t);
  const between = (a: number, b: number, fi = 0.25, fo = 0.25) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
  const P = (v: THREE.Vector3) => project(r, v);

  // hook: Voyager and the year it left
  const probeAt = P(new THREE.Vector3(-0.2, 0.9, 0.4));
  // journey
  const sys = r.shot === 'system' && t < T.radio;
  const jupO = sys ? between(T.jupiter - 0.1, T.saturn + 0.2, 0.25, 0.25) : 0;
  const satO = sys ? between(T.saturn - 0.1, T.never + 0.6, 0.25, 0.25) : 0;
  const counterO = sys ? between(T.never + 0.1, T.radio, 0.3, 0.1) : 0;
  const km = sunDist(t) * KM_PER_AU;
  const bubbleO = sys && sunDist(t) > HELIOPAUSE ? between(T.billion - 0.6, T.radio, 0.3, 0.1) : 0;
  // signal
  const sigO = r.shot === 'system' && t >= T.cut3 ? 1 - ramp(t, T.cut4 - 0.1, T.cut4) : 0;
  const sig = ramp(t, T.light - 0.2, T.reach + 0.15);
  const hours = 24 * sig;
  const earthAt = P(EARTH0.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.9));
  const farAt = P(headAt(1));
  // record
  const recAt = P(RECORD_POS.clone().applyEuler(new THREE.Euler(0.08, -0.25, 0.12)));
  const recO = t >= T.cut4 ? between(T.golden, T.incase, 0.3, 0.3) : 0;
  const chip = (a: number) => (t >= T.cut4 ? between(a - 0.05, T.incase + 0.2, 0.3, 0.3) : 0);
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  return (
    <AbsoluteFill style={{background: '#020205'}}>
      <Finish fr={fr} bloom={0.9}>
        <AbsoluteFill>
          {tex && (
            <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.05, far: 4000}} gl={{antialias: true}} dpr={1}>
              <Scene t={t} tex={tex} />
            </ThreeCanvas>
          )}
        </AbsoluteFill>
      </Finish>
      {/* hook */}
      <Card o={t < T.cut1 ? between(T.y1977 - 0.1, T.cut1 + 0.05, 0.3, 0.12) : 0} y={1480} color={AMBER} size={58}>LAUNCHED 1977</Card>
      <Tag at={probeAt} o={t < T.cut1 ? between(T.voyager - 0.1, T.cut1 + 0.05, 0.3, 0.12) : 0} text="VOYAGER 1" sub="NASA · 49 YEARS IN SPACE" color={AMBER} dx={-60} dy={420} />
      {/* journey */}
      <Tag at={P(EARTH0)} o={sys ? between(T.cut1, T.jupiter + 0.1, 0.15, 0.25) : 0} text="EARTH" sub="START, 1977" color={BLUE} dx={80} dy={160} />
      <Tag at={P(JUP)} o={jupO} text="JUPITER" sub="1979" color="#E6C9A0" dx={90} dy={170} />
      <Tag at={P(SAT)} o={satO} text="SATURN" sub="1980" color="#E6D3A8" dx={90} dy={170} />
      <Card o={bubbleO} y={1290} color={BLUE} size={44}>PAST THE SUN'S BUBBLE · 2012</Card>
      {counterO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1450, textAlign: 'center', opacity: counterO}}>
          <div style={{font: `800 104px ${SANS}`, color: AMBER, textShadow: `${shadow}, 0 0 40px ${AMBER}88`, letterSpacing: -2, fontVariantNumeric: 'tabular-nums'}}>{fmtKm(km)}</div>
          <div style={{font: `700 40px ${SANS}`, color: '#e8e1d6', letterSpacing: 4, textShadow: shadow}}>KM FROM THE SUN</div>
        </div>
      )}
      {/* radio */}
      <Card o={t >= T.radio && t < T.cut3 ? between(T.fridge - 0.3, T.cut3 + 0.05, 0.3, 0.12) : 0} y={1480} color={AMBER} size={54}>ITS RADIO: 22 WATTS</Card>
      {/* signal */}
      <Tag at={farAt} o={sigO * ramp(t, T.cut3, T.cut3 + 0.3)} text="VOYAGER 1" color={AMBER} dx={60} dy={-150} />
      <Tag at={earthAt} o={sigO * ramp(t, T.cut3, T.cut3 + 0.3)} text="EARTH" sub="AND THE SUN" color={BLUE} dx={-70} dy={170} />
      {sigO > 0.01 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1450, textAlign: 'center', opacity: sigO * ramp(t, T.light - 0.4, T.light)}}>
          <div style={{font: `800 120px ${SANS}`, color: sig >= 1 ? BLUE : AMBER, textShadow: `${shadow}, 0 0 40px ${sig >= 1 ? BLUE : AMBER}88`, fontVariantNumeric: 'tabular-nums'}}>
            {String(Math.floor(hours)).padStart(2, '0')}<span style={{fontSize: 70}}> h </span>{String(Math.floor((hours % 1) * 60)).padStart(2, '0')}<span style={{fontSize: 70}}> min</span>
          </div>
          <div style={{font: `700 40px ${SANS}`, color: '#e8e1d6', letterSpacing: 4, textShadow: shadow}}>{sig >= 1 ? 'ONE WHOLE DAY' : 'SIGNAL ON ITS WAY, AT LIGHT SPEED'}</div>
        </div>
      )}
      {/* the golden record and the sounds on it */}
      <Tag at={recAt} o={recO * (recAt.front ? 1 : 0)} text="THE GOLDEN RECORD" sub="SOUNDS OF EARTH" color={GOLD} dx={60} dy={-190} />
      {t >= T.cut4 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 1380, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
          {[['RAIN', T.rain], ['HEARTBEAT', T.heart], ['HELLO × 55 LANGUAGES', T.hello]].map(([s, a]) => {
            const o = chip(a as number);
            return o > 0.01 && <div key={s as string} style={{opacity: o, transform: `translateY(${(1 - o) * 20}px)`, padding: '10px 30px', borderRadius: 36, background: 'rgba(14,10,4,0.6)', border: `2px solid ${GOLD}88`,
              font: `800 46px ${SANS}`, color: GOLD, letterSpacing: 3, textShadow: `0 0 18px ${GOLD}66`}}>{s as string}</div>;
          })}
        </div>
      )}
      <Card o={between(T.finds - 0.2, DUR_S, 0.4, 0.5)} y={1500} color={AMBER} size={50}>STILL GOING · 61,000 KM/H</Card>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="4,4,8" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
