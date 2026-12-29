// "Get off book first": one continuous 2D scene. Every change starts on a beat of the chosen track (props.bpm).
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, Easing, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {Cta} from './Cta';

export type Props = {bpm: number};
const INK = '#10204F', BLUE = '#1F45C4', YEL = '#FFE14A', PALE = '#FFF6C2', PAPER = '#FFFFFF';

/** Shortest hold each part needs (s), rounded up to whole beats. */
export const plan = (bpm: number) => {
  const b = 60 / bpm, up = (s: number) => Math.ceil(s / b - 0.15) * b;
  const line = up(2.8), letters = line + up(4.6), say = letters + up(4), got = say + up(5.2),
    grid = got + up(1.8), logo = grid + up(3.1), cta = logo + up(3.6), end = cta + up(4.4);
  return {b, line, letters, say, got, grid, logo, cta, end};
};

if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all(([['A', '600', 'archivo-latin-600-normal'], ['A', '800', 'archivo-latin-800-normal'], ['C', '400', 'courier-prime-latin-400-normal'],
    ['C', '700', 'courier-prime-latin-700-normal']] as const).map(([f, weight, n]) =>
    new FontFace(f, `url(${staticFile(`fonts/${n}.woff2`)})`, {weight}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));
}

const io = Easing.bezier(0.65, 0, 0.2, 1), out = Easing.bezier(0.16, 1, 0.3, 1);
const p = (t: number, a: number, d: number, e = io) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const mix = (a: number, b: number, k: number) => a + (b - a) * k;

/** The world behind: lamp light crossing the desk, loose pages drifting, dust in the light. */
const World: React.FC<{t: number; logo: number}> = ({t, logo}) => (
  <AbsoluteFill style={{background: `radial-gradient(1300px 1200px at ${24 + 14 * Math.sin(t * 0.35)}% ${16 + 5 * Math.cos(t * 0.3)}%, #2d4aa8, #172a6b 48%, #0e1c47)`}}>
    {Array.from({length: 22}, (_, i) => {
      // far pages are soft and slow, near ones sharper and quicker; all sink like dropped paper
      const near = i >= 9, r = (k: string) => random(`pg${i}${k}`), sp = near ? 125 : 26 + r('s') * 30, H = near ? 190 : 320;
      const y = (((near ? (i - 9) / 13 : i / 9 + r('y') * 0.1) * 2600 + t * sp) % 2600 + 2600) % 2600 - 400, sway = Math.sin(t * (0.9 + r('q')) + i * 2);
      // sharp pages fade out before they reach words: the card band always, the logo and name at the end
      const mid = y + H / 2, low = mix(500, 1540, p(t, logo - 0.3, 0.8)), clear = Math.min(1, Math.max(0, Math.max(mid < 150 ? (150 - mid) / 80 : 0, (mid - low) / 110)));
      return <div key={i} style={{position: 'absolute', left: ((i * 0.382 + r('x') * 0.1) % 1) * 1230 - 120 + sway * (near ? 58 : 20), top: y, width: H * 0.74, height: H, opacity: near ? 0.5 * clear : 0.22,
        background: `repeating-linear-gradient(#8fabff 0 6px, transparent 6px ${near ? 22 : 34}px) 50% 50%/70% 76% no-repeat, #3654ad`, filter: near ? 'none' : 'blur(5px)',
        transform: `rotate(${r('r') * 60 - 30 + sway * (near ? 20 : 8)}deg)`}} />;
    })}
    {Array.from({length: 26}, (_, i) => {
      const r = (k: string) => random(`d${i}${k}`);
      return <div key={i} style={{position: 'absolute', left: r('x') * 1080 + 30 * Math.sin(t * 0.6 + i), top: ((r('y') * 1980 - t * (14 + r('s') * 34)) % 1980 + 1980) % 1980,
        width: 4 + r('w') * 5, height: 4 + r('w') * 5, borderRadius: 9, background: '#cfdcff', opacity: 0.15 + 0.35 * r('o')}} />;
    })}
  </AbsoluteFill>
);

/** A card in the caption band. It leaves before the next arrives. */
const Card: React.FC<{t: number; from: number; to: number; children: React.ReactNode; size?: number}> = ({t, from, to, children, size = 88}) => {
  const a = from <= 0 ? 1 : p(t, from, 0.3, out), z = p(t, to - 0.22, 0.2);
  if (t < from || t >= to) return null;
  return <div style={{position: 'absolute', left: 70, right: 70, top: 262, height: 208, display: 'grid', placeItems: 'center', textAlign: 'center', font: `800 ${size}px/1.02 A`, letterSpacing: '-0.02em', whiteSpace: 'nowrap',
    color: '#fff', opacity: a * (1 - z), transform: `translateY(${mix(34, 0, a) - 26 * z}px)`}}><div>{children}</div></div>;
};

const shadow = '10px 16px 22px #07164088, 40px 56px 90px #07164077';
const sheet: React.CSSProperties = {position: 'absolute', background: `linear-gradient(135deg,${PAPER} 45%,#e6ecfb)`, color: INK, fontFamily: 'C'};
const Who: React.FC<{children: string}> = ({children}) => <div style={{textAlign: 'center', fontWeight: 700, marginTop: 34}}>{children}</div>;

const ROWS = ['I kept your key.', 'I never used it.'];
const FS = 88, CW = FS * 0.6, RH = 150; // Courier Prime is 0.6 em wide

/** The line, letter by letter, on its highlighter. (x, y) is the strip's own space. */
const Line: React.FC<{t: number; T: ReturnType<typeof plan>}> = ({t, T}) => {
  const words = ROWS.flatMap((r, ri) => { let c = 0; return r.split(' ').map((w) => { const s = c; c += w.length + 1; return {w, ri, s}; }); });
  const step = (T.letters - T.line - 1.7) / 8;
  const empty = p(t, T.say + 0.1, 0.5), fill = p(t, T.say + 0.9, T.got - T.say - 1.1, Easing.linear);
  return <>
    {ROWS.map((r, ri) => {
      const w = r.length * CW + 36, k = Math.min(1, Math.max(0, fill * 2 - ri));
      return <div key={ri} style={{position: 'absolute', left: -18, top: ri * RH - 8, width: w, height: 112, background: YEL}}>
        <div style={{position: 'absolute', inset: 0, background: PALE, opacity: empty * (t < T.got ? 1 : 0), clipPath: `inset(0 0 0 ${k * 100}%)`}} />
      </div>;
    })}
    {words.map(({w, ri, s}, wi) => {
      const at = T.line + 0.75 + wi * step, said = p(t, at, 0.16, out), hop = Math.sin(Math.PI * p(t, at, 0.42, Easing.linear));
      return [...w].map((ch, i) => {
        const id = ri * 40 + s + i, keep = i === 0 || ch === '.';
        const fall = p(t, T.letters + 0.05 + random(`f${id}`) * 0.75, 1.15, Easing.in(Easing.quad)), lift = p(t, T.say + 0.05 + wi * 0.05, 0.6, Easing.in(Easing.cubic));
        const back = p(t, T.got + (s + i + ri * 8) * 0.012, 0.22, out), gone = keep ? lift : fall;
        const on = t >= T.got ? back : 1 - (gone > 0.96 ? 1 : 0);
        const dy = t >= T.got ? mix(-46, 0, back) : keep ? -900 * lift : 1250 * fall, rot = t >= T.got || keep ? 0 : fall * (random(`r${id}`) * 260 - 130);
        const strong = t < T.letters ? mix(0.42, 1, said) : 1;
        return <span key={`${wi}-${i}`} style={{position: 'absolute', left: (s + i) * CW, top: ri * RH, width: CW, textAlign: 'center', font: `700 ${FS}px/100px C`, color: dy > 330 - ri * RH && !keep && t < T.got ? '#dbe4ff' : INK, opacity: on * strong * (keep && t < T.got ? 1 - Math.min(1, lift * 900 / (110 + ri * RH)) : 1),
          transform: `translate(${t < T.got && !keep ? fall * (random(`x${id}`) * 260 - 130) : 0}px, ${dy - 14 * hop}px) rotate(${rot}deg) scale(${1 + 0.07 * hop + (keep && t > T.letters && t < T.say ? 0.1 * Math.sin(Math.PI * p(t, T.letters + 1.1 + wi * 0.07, 0.5, Easing.linear)) : 0)})`}}>{ch}</span>;
      });
    })}
  </>;
};

/** Everyone else's page: still full of words, still being read (a finger-width of light runs down the lines). */
const Other: React.FC<{i: number; t: number}> = ({i, t}) => {
  const read = (t * (2.2 + random(`v${i}`) * 1.6) + random(`o${i}`) * 9) % 9;
  return <div style={{...sheet, inset: 0, boxShadow: '6px 9px 16px #07164088', padding: '20px 18px', background: '#c3cdea'}}>
    {Array.from({length: 9}, (_, k) => <div key={k} style={{height: 9, marginBottom: 13.5, borderRadius: 3, background: Math.floor(read) === k ? BLUE : '#5c6da3', width: `${55 + random(`w${i}-${k}`) * 45}%`}} />)}
  </div>;
};

export const Film: React.FC<Props> = ({bpm}) => {
  const f = useCurrentFrame(), t = f / 30, T = plan(bpm);
  const grow = p(t, T.line - 0.1, 0.8), sweep = p(t, -0.45, 1.75, Easing.inOut(Easing.quad)), pull = p(t, T.grid - 0.05, 1), leave = p(t, T.logo - 0.05, 0.75), mark = p(t, T.logo + 0.25, 0.75);
  // the strip: rises out of the page, then shrinks to one page in the crowd
  const SW = 960, SH = 500, gx = 1, gy = 1, GW = 212, GH = 264, GX = 80 + 237, GY = 560 + 312;
  const sw = mix(SW, GW, pull), sh = mix(SH, GH, pull), sx = mix(60, GX, pull), sy = mix(740, GY, pull) + 8 * Math.sin(t * 1.1) * (1 - pull);
  const yb = {x: mix(GX + 26, 290, mark), y: mix(GY + 104, 800, mark), w: mix(GW - 52, 500, mark), h: mix(44, 162, mark)};
  return <AbsoluteFill style={{overflow: 'hidden', background: INK}}>
    <World t={t} logo={T.logo} />
    {/* quiet the pages behind the words */}
    <AbsoluteFill style={{background: 'linear-gradient(transparent 170px, #14276099 270px, #142760b0 440px, transparent 560px)'}} />
    <AbsoluteFill style={{opacity: p(t, T.logo + 0.4, 0.6), background: 'radial-gradient(620px 300px at 50% 1290px, #0f1f50e6 45%, transparent)'}} />
    {/* the push: 1.05 to 1.10 over the film */}
    <AbsoluteFill style={{transform: `scale(${interpolate(t, [0, T.end], [1, 1.045])})`, transformOrigin: '50% 48%'}}>
      {/* 1. the page */}
      {t < T.line + 0.9 && <div style={{...sheet, left: 120, top: 560, width: 840, height: 900, padding: '58px 76px', fontSize: 43, lineHeight: 1.32, boxShadow: shadow,
        transform: `translateY(${mix(90 * (1 - p(t, -0.5, 1.3, out)), 1500, grow)}px) rotate(${mix(-3.5 + 0.6 * Math.sin(t * 1.4), 11, grow)}deg)`}}>
        <b>INT. KITCHEN - MORNING</b><Who>SAM</Who>What's that in your hand?<Who>YOU</Who>
        <div style={{position: 'relative', opacity: grow > 0.02 ? 0 : 1}}>{ROWS.map((r, i) => <div key={r} style={{position: 'relative', width: 'fit-content'}}>
          <div style={{position: 'absolute', inset: '0 -10px', background: YEL, clipPath: `inset(0 ${100 - 100 * Math.min(1, Math.max(0, sweep * 2 - i))}% 0 0)`}} /><b style={{position: 'relative'}}>{r}</b></div>)}</div>
        <Who>SAM</Who>That was two years ago.<Who>YOU</Who>I know exactly how long.
      </div>}
      {/* 6. the crowd of pages */}
      {t >= T.grid - 0.1 && leave < 1 && Array.from({length: 12}, (_, i) => {
        const c = i % 4, r = Math.floor(i / 4); if (c === gx && r === gy) return null;
        const d = Math.hypot(c - gx, r - gy), a = p(t, T.grid + 0.1 + d * 0.13, 0.6, out), z = p(t, T.logo - 0.05 + (c === gx ? 0 : 0.05 + random(`z${i}`) * 0.2), 0.45, Easing.in(Easing.cubic));
        return <div key={i} style={{position: 'absolute', left: 80 + c * 237, top: 560 + r * 312 + mix(500, 0, a) + (c === gx && r < gy ? 0 : 1700) * z, width: GW, height: GH, opacity: a > 0 ? 1 : 0,
          transform: `rotate(${(random(`t${i}`) - 0.5) * 9 + 2.2 * Math.sin(t * 1.5 + i) + 40 * z * (random(`u${i}`) - 0.5)}deg) scale(${c === gx && r < gy ? 1 - z : 1})`}}><Other i={i} t={t} /></div>;
      })}
      {/* 2-5. the line on its own strip of paper */}
      {grow > 0.02 && leave < 1 && <div style={{...sheet, left: sx, top: sy, width: sw, height: sh, boxShadow: shadow, overflow: t > T.grid ? 'hidden' : 'visible', opacity: 1 - p(t, T.logo - 0.05, 0.3),
        transform: `scale(${mix(0.62, 1, grow)}) rotate(${mix(mix(-3.5, -1.2, grow), 0, pull) + 0.5 * Math.sin(t * 0.9)}deg)`}}>
        <div style={{position: 'absolute', left: mix(66, 15, pull), top: mix(160, 104, pull), transform: `scale(${mix(1, 0.22, pull)})`, transformOrigin: '0 0', opacity: 1 - p(t, T.grid + 0.7, 0.3)}}><b style={{position: 'absolute', top: -92, font: '800 44px A'}}>YOU</b><Line t={t} T={T} /></div>
      </div>}
      {/* 7. your line, clean on the page, becomes the logo */}
      {t >= T.grid + 0.15 && <>
        {([[mix(GX + 60, 400, mark), 660, 280], [mix(GX + 60, 440, mark), 1012, 200]] as const).map(([x, y, w], i) => {
          const a = p(t, T.logo + 0.45 + i * 0.12, 0.5, out);
          return <div key={i} style={{position: 'absolute', left: 540 - (w * a) / 2, top: y, width: w * a, height: 66, borderRadius: 33, background: '#fff', opacity: a ? 1 : 0}} />;
        })}
        <div style={{position: 'absolute', left: yb.x, top: yb.y, width: yb.w, height: yb.h, borderRadius: mix(4, 28, mark), background: YEL, opacity: p(t, T.grid + 0.65, 0.25)}}>
          <div style={{position: 'absolute', left: '12%', top: '30%', height: '40%', width: `${76 * p(t, T.logo + 0.8, 0.8)}%`, borderRadius: 40, background: INK}} /></div>
      </>}
      {t >= T.logo && <div style={{position: 'absolute', left: 70, right: 70, top: 1160, textAlign: 'center', color: '#fff', opacity: p(t, T.logo + 0.9, 0.4), transform: `translateY(${mix(26, 0, p(t, T.logo + 0.9, 0.5, out))}px)`}}>
        <div style={{font: '800 82px/1.1 A', letterSpacing: '-0.02em'}}>Audition Practice</div>
        <div style={{font: '600 58px/1.22 A', marginTop: 16, opacity: 1 - p(t, T.cta - 0.2, 0.2)}}>We're building an app<br />that helps actors learn lines.</div></div>}
      <Cta t={t} at={T.cta - 0.05} tap={T.cta + 2 * T.b} />
    </AbsoluteFill>
    <Card t={t} from={0} to={T.line}>GET OFF BOOK<br />FIRST. START HERE.</Card>
    <Card t={t} from={T.line} to={T.letters}>SAY IT OUT LOUD</Card>
    <Card t={t} from={T.letters} to={T.say}>FIRST LETTERS ONLY</Card>
    <Card t={t} from={T.say} to={T.got} size={124}>NOW SAY IT.</Card>
    <Card t={t} from={T.got} to={T.grid} size={124}>GOT IT?</Card>
    <Card t={t} from={T.grid} to={T.logo} size={72}>ONE LINE DOWN. OTHERS<br />ARE STILL READING.</Card>
    <Card t={t} from={T.logo} to={T.cta} size={96}>BE READY<br />BEFORE THEY CALL</Card>
    <Card t={t} from={T.cta} to={T.end + 1} size={112}>WANT THIS APP?</Card>
  </AbsoluteFill>;
};
