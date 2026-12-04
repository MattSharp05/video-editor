import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {
  L, DUR_S, AMBER, GOLD, CORAL, WHITE, RED, GREEN, BLUE, ramp, shotAt, project, FOV, cellPos, PI_, PJ, HI, LO,
  T_HOWMUCH, T_FILTER, T_HALF, T_EYES, T_MISSING, T_PEEK, T_THIRTY6, pFull,
} from './timeline';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';

// a label tied to a screen point by a short leader
const Tag: React.FC<{at: {x: number; y: number}; o: number; text: string; sub?: string; color: string; dx: number; dy: number; size?: number}> = ({at, o, text, sub, color, dx, dy, size = 54}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: at.x - 11, top: at.y - 11, width: 22, height: 22, borderRadius: 11, border: `3px solid ${color}`, opacity: o, boxShadow: `0 0 10px ${color}`}} />
      <div style={{position: 'absolute', left: at.x, top: at.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: at.x + dx, top: at.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o, textAlign: dx < 0 ? 'right' : 'left',
        font: `800 ${size}px ${SANS}`, color: '#fff', textShadow: shadow, whiteSpace: 'nowrap', lineHeight: 1.05}}>
        {text}{sub && <div style={{font: `700 ${Math.round(size * 0.66)}px ${SANS}`, color, letterSpacing: 2, marginTop: 4}}>{sub}</div>}
      </div>
    </>
  );
};

// a glass card (dark tint, bright edge) for readouts
const Card: React.FC<{o: number; x?: number; y: number; children: React.ReactNode; color: string; w?: number}> = ({o, x = 540, y, children, color, w}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, width: w, transform: `translate(-50%,-50%) translateY(${(1 - o) * 16}px)`, opacity: o,
    padding: '22px 36px', borderRadius: 28, background: 'linear-gradient(rgba(22,18,14,0.78), rgba(10,9,8,0.78))', border: `2px solid ${color}77`,
    boxShadow: `inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 40px rgba(0,0,0,0.5), 0 0 30px ${color}22`, color: '#fff', textAlign: 'center', whiteSpace: 'nowrap'}}>{children}</div>
);
const Small: React.FC<{c?: string; size?: number; children: React.ReactNode}> = ({c = '#cfc6ba', size = 36, children}) => <div style={{font: `700 ${size}px ${SANS}`, letterSpacing: 3, color: c}}>{children}</div>;
const Big: React.FC<{c?: string; size?: number; children: React.ReactNode}> = ({c = '#fff', size = 66, children}) =>
  <div style={{font: `800 ${size}px ${SANS}`, color: c, textShadow: c === '#fff' ? undefined : `0 0 24px ${c}66`, letterSpacing: -1, lineHeight: 1.12}}>{children}</div>;

// one pixel's three numbers: a bar per colour; seen = white fill, missing = coral "?", guessed = gold fill
const Bar: React.FC<{label: string; c: string; v: number; state: 'seen' | 'missing' | 'guessed'; k: number}> = ({label, c, v, state, k}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 22, margin: '10px 0'}}>
    <div style={{width: 150, textAlign: 'left', font: `800 40px ${SANS}`, color: c}}>{label}</div>
    <div style={{position: 'relative', width: 360, height: 40, borderRadius: 12, background: '#ffffff14', border: `2px ${state === 'missing' ? 'dashed' : 'solid'} ${state === 'missing' ? CORAL : state === 'guessed' ? GOLD : '#ffffff55'}`, overflow: 'hidden'}}>
      {state !== 'missing' && <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${v * k * 100}%`, background: state === 'guessed' ? GOLD : WHITE, boxShadow: state === 'guessed' ? `0 0 18px ${AMBER}` : undefined}} />}
      {state === 'missing' && <div style={{position: 'absolute', inset: 0, textAlign: 'center', font: `900 34px ${SANS}`, color: CORAL, lineHeight: '38px'}}>?</div>}
    </div>
    <div style={{width: 190, textAlign: 'left', font: `800 30px ${SANS}`, letterSpacing: 2, color: state === 'missing' ? CORAL : state === 'guessed' ? GOLD : WHITE}}>
      {state === 'missing' ? 'MISSING' : state === 'guessed' ? 'GUESSED' : 'SEEN'}
    </div>
  </div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = shotAt(t);
  const between = (a: number, b: number, fi = 0.25, fo = 0.25) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const px = project(t, cellPos(PI_, PJ, 0.15));
  const pf = pFull(t);
  return (
    <AbsoluteFill style={{background: '#060508'}}>
      <Finish fr={fr} bloom={0.55}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: FOV, near: 0.1, far: 3000}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} fr={fr} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>

      {s.name === 'hook' && <Card o={between(L[0] + 0.9, s.b, 0.3, 0.1)} y={1690} color={AMBER} w={760}><Small>THE CHIP BEHIND YOUR LENS</Small><Big size={64}>CAMERA SENSOR</Big></Card>}
      {s.name === 'wells' && (
        <>
          <Tag at={project(t, cellPos(20, 41, -0.3))} o={between(L[1] + 1.0, s.b, 0.3, 0.1)} text="LIGHT WELL" sub="ONE PER PIXEL" color={WHITE} dx={-60} dy={380} size={58} />
          <Card o={between(L[1] + 1.8, s.b, 0.3, 0.1)} y={1690} color={AMBER} w={760}><Small>A PHONE SENSOR HAS</Small><Big size={70}>12+ MILLION</Big></Card>
        </>
      )}
      {s.name === 'count' && (
        <>
          <Tag at={project(t, cellPos(HI.i, HI.j, -0.3))} o={between(T_HOWMUCH - 0.1, s.b, 0.25, 0.1)} text="LOTS OF LIGHT" color={WHITE} dx={60} dy={330} size={52} />
          <Tag at={project(t, cellPos(LO.i, LO.j, -0.3))} o={between(T_HOWMUCH + 0.4, s.b, 0.25, 0.1)} text="A LITTLE" color={WHITE} dx={-60} dy={200} size={52} />
          <Card o={between(T_HOWMUCH + 0.55, s.b, 0.25, 0.1)} y={1760} color={CORAL} w={640}><Big c={CORAL} size={70}>NO COLOR</Big></Card>
        </>
      )}
      {s.name === 'filters' && <Tag at={project(t, cellPos(PI_ + 1, PJ - 2, 0.15))} o={between(T_FILTER + 0.1, s.b, 0.3, 0.1)} text="COLOR FILTER" sub="ONE PER WELL" color={GOLD} dx={-60} dy={-360} size={58} />}
      {s.name === 'pass' && (
        <Card o={between(L[4] + 0.2, s.b, 0.3, 0.1)} y={1690} color={AMBER} w={860}>
          <Small>EACH WELL SEES ONE COLOR</Small>
          <div style={{display: 'flex', justifyContent: 'center', gap: 40, marginTop: 6}}>
            {[['RED', RED, 0], ['GREEN', GREEN, 0.35], ['BLUE', BLUE, 0.7]].map(([n, c, d]) => (
              <span key={n as string} style={{font: `900 60px ${SANS}`, color: c as string, opacity: ramp(t, L[4] + (d as number), L[4] + 0.3 + (d as number)), textShadow: `0 0 20px ${c}66`}}>{n}</span>
            ))}
          </div>
        </Card>
      )}
      {s.name === 'green' && (
        <Card o={between(T_HALF, s.b, 0.3, 0.1)} y={1660} color={GREEN} w={880}>
          <div style={{display: 'flex', height: 56, borderRadius: 14, overflow: 'hidden', margin: '6px 0 14px'}}>
            <div style={{flex: 1, background: RED}} /><div style={{flex: 2, background: GREEN, boxShadow: `0 0 20px ${GREEN}`}} /><div style={{flex: 1, background: BLUE}} />
          </div>
          <Big c={GREEN} size={76}>HALF ARE GREEN</Big>
          <Small size={34} c="#d8d0c4">{ramp(t, T_EYES, T_EYES + 0.3) > 0.5 ? 'YOUR EYES ARE MOST SENSITIVE TO GREEN' : '1 RED · 2 GREEN · 1 BLUE'}</Small>
        </Card>
      )}
      {(s.name === 'pixel' || s.name === 'peek') && (
        <>
          <Tag at={px} o={between(L[6] + 0.1, s.name === 'peek' ? T_PEEK + 1.3 : s.b + 9, 0.3, 0.3)} text="ONE PIXEL" color={pf > 0.5 ? GOLD : RED} dx={-60} dy={-330} size={52} />
          <Card o={between(L[6] + 0.4, s.name === 'peek' ? T_PEEK + 2.4 : s.b + 9, 0.3, 0.3)} y={1580} color={pf > 0.5 ? GOLD : CORAL} w={900}>
            <Bar label="RED" c={RED} v={0.82} state="seen" k={ramp(t, L[6] + 0.5, L[6] + 1.0)} />
            <Bar label="GREEN" c={GREEN} v={0.2} state={s.name === 'peek' && pf > 0.01 ? 'guessed' : ramp(t, T_MISSING, T_MISSING + 0.2) > 0.5 || s.name === 'peek' ? 'missing' : 'missing'} k={pf} />
            <Bar label="BLUE" c={BLUE} v={0.1} state={s.name === 'peek' && pf > 0.01 ? 'guessed' : 'missing'} k={pf} />
          </Card>
          {s.name === 'peek' && <Tag at={px} o={between(T_PEEK + 0.1, T_PEEK + 1.4, 0.25, 0.25)} text="NEIGHBORS" sub="GREEN + BLUE NEXT DOOR" color={GOLD} dx={-60} dy={360} size={50} />}
        </>
      )}
      {s.name === 'photo' && (
        <>
          <Card o={between(L[8] + 0.2, L[9] - 0.1, 0.3, 0.15)} y={1660} color={AMBER} w={900}>
            <Small>12 MILLION PIXELS × 3 COLORS</Small>
            <Big size={80}>{ramp(t, T_THIRTY6, T_THIRTY6 + 0.2) > 0.5 ? '36 MILLION' : '12 MILLION'}</Big>
            <Small>{ramp(t, T_THIRTY6, T_THIRTY6 + 0.2) > 0.5 ? 'COLOR NUMBERS' : 'PIXELS'}</Small>
          </Card>
          <Card o={between(L[9] - 0.1, DUR_S + 2, 0.3, 0.3)} y={1640} color={GOLD} w={900}>
            <Big c={GOLD} size={86}>24 MILLION</Big>
            <Small c={GOLD}>GUESSED</Small>
            <div style={{display: 'flex', justifyContent: 'center', gap: 18, marginTop: 16}}>
              {[0, 1, 2].map((k) => {
                const on = ramp(t, L[9] + 1.6 + k * 0.15, L[9] + 1.9 + k * 0.15);
                return <div key={k} style={{width: 150, height: 34, borderRadius: 10, background: k === 0 ? WHITE : GOLD, opacity: 0.25 + 0.75 * on, boxShadow: k > 0 ? `0 0 ${16 * on}px ${AMBER}` : undefined}} />;
              })}
            </div>
            <Small size={34} c="#efe6d8">{ramp(t, L[9] + 1.6, L[9] + 1.9) > 0.5 ? '2 OUT OF EVERY 3' : ' '}</Small>
          </Card>
        </>
      )}

      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="6,5,8" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
