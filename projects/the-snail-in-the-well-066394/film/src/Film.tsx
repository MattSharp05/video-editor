// The snail in the well: one dark stage, a well in cross-section, a glossy amber snail, a height chart.
// Every time comes from src/beats.json (VO words), so a new VO re-times the film.
// Colour language: amber-gold = the snail and every climb (day); violet = every slide (night);
// grey = the wrong answer (10). Nothing else is saturated.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import B from './beats.json';
import words from './words.json';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {clamp, ease, easeInOut, lerp, pop} from './lib';

export const FPS = 30;
export const TOTAL = Math.round(B.total * FPS);

// ---- world layout (px at zoom 1) ----
const GROUND = 730, M = 72, BOTTOM = GROUND + 10 * M; // 10 m well: 730 → 1450
const SX0 = 440, SX1 = 640;                          // shaft walls
const CX0 = 92, CDAY = 29;                           // chart: x of day 0, px per day
const yOf = (h: number) => BOTTOM - h * M;
const xOfDay = (d: number) => CX0 + d * CDAY;

const AMBER = '#ffb534', GOLD = '#ffd27a', VIOLET = '#8f7bff', GREY = '#8b8a94', INK = '#0b0a10';

const s = (t: number, a: number, b: number, e = easeInOut) => interpolate(t, [a, b], [0, 1], {...clamp, easing: e});

// ---- the snail's story: height (m) and "day clock" (day units; day k climbs in [k-1, k-0.5], slides in [k-0.5, k]) ----
type Key = {t: number; d: number};
const COUNT_A = B.count + 0.35, COUNT_B = B.seven_m - 0.15;
const KEYS: Key[] = (() => {
  const k: Key[] = [{t: 0, d: 0}, {t: B.climb1 - 0.1, d: 0}, {t: B.night1 - 0.15, d: 0.5}, {t: B.slide1 + 0.2, d: 0.5},
    {t: B.slide1 + 1.3, d: 1}, {t: COUNT_A, d: 1}];
  for (let i = 1; i <= 6; i++) k.push({t: lerp(COUNT_A, COUNT_B, i / 6), d: 1 + i});
  k.push({t: B.day8 + 0.35, d: 7}, {t: B.to10_end + 0.1, d: 7.5});
  return k;
})();
const dayClock = (t: number) => {
  for (let i = 1; i < KEYS.length; i++) {
    const a = KEYS[i - 1], b = KEYS[i];
    if (t < b.t) {
      if (t <= a.t) return a.d;
      const u = (t - a.t) / (b.t - a.t);
      // in the fast count, spend 55 % of each cycle climbing
      if (b.d - a.d === 1) { const v = u < 0.55 ? (u / 0.55) * 0.5 : 0.5 + ((u - 0.55) / 0.45) * 0.5; return a.d + v; }
      return a.d + easeInOut(u) * (b.d - a.d);
    }
  }
  return KEYS[KEYS.length - 1].d;
};
// height at a day-clock value: climb 3 in the first half of each day, slide 2 in the second; day 8 never slides
const heightAt = (d: number) => {
  const k = Math.floor(d), f = d - k;
  const base = k; // after k full days
  if (k >= 7 && d >= 7.5) return 10;
  if (f <= 0.5) return Math.min(10, base + 3 * easeInOut(f / 0.5));
  return base + 3 - 2 * easeInOut((f - 0.5) / 0.5);
};
const isNight = (d: number) => d - Math.floor(d) > 0.5 && d < 7.5;

// ---- the glossy snail (drawn facing right, foot on y = 18) ----
const Snail: React.FC<{fr: number; gleam?: number}> = ({fr, gleam = 1}) => {
  const wob = Math.sin(fr / 7) * 2.5;
  return (
    <g>
      <defs>
        <radialGradient id="shell" cx="38%" cy="32%" r="75%">
          <stop offset="0" stopColor="#ffe3a0" /><stop offset="0.28" stopColor={AMBER} />
          <stop offset="0.7" stopColor="#b8620e" /><stop offset="1" stopColor="#3e1d04" />
        </radialGradient>
        <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#e2d3b4" /><stop offset="1" stopColor="#7d6a4f" />
        </linearGradient>
      </defs>
      <ellipse cx="2" cy="22" rx="52" ry="5" fill="rgba(0,0,0,0.45)" />
      <path d="M-46 18 Q-50 4 -30 4 L28 2 Q44 -2 50 8 Q54 18 40 19 Z" fill="url(#body)" />
      <path d="M-30 8 L34 6" stroke="rgba(255,255,255,0.35)" strokeWidth="2.5" strokeLinecap="round" fill="none" />
      {[[44, -34 + wob], [36, -30 - wob * 0.6]].map(([x, y], i) => (
        <g key={i}>
          <path d={`M${40 - i * 6} 4 Q${x - 4} ${(y as number) + 18} ${x} ${y}`} stroke="#b9a684" strokeWidth="4.5" fill="none" strokeLinecap="round" />
          <circle cx={x} cy={y as number} r="5" fill="#2a2018" /><circle cx={(x as number) - 1.5} cy={(y as number) - 1.5} r="1.6" fill="#fff" />
        </g>
      ))}
      <circle cx="-6" cy="-14" r="30" fill="url(#shell)" />
      <path d="M-6 -14 m0 0 a6 6 0 1 1 6 6 a12 12 0 1 1 -14 -12 a19 19 0 1 1 22 20" stroke="rgba(70,30,2,0.75)" strokeWidth="3.2" fill="none" strokeLinecap="round" />
      <ellipse cx="-17" cy="-29" rx="10" ry="5.5" fill={`rgba(255,250,235,${0.75 * gleam})`} transform="rotate(-28 -17 -29)" />
      <circle cx="10" cy="-4" r="2.5" fill={`rgba(255,240,200,${0.6 * gleam})`} />
    </g>
  );
};

// sun and moon icons
const Sun: React.FC<{o: number}> = ({o}) => (
  <g opacity={o}>
    <circle r="54" fill="rgba(255,190,80,0.18)" /><circle r="30" fill={GOLD} />
    {Array.from({length: 10}, (_, i) => <line key={i} x1="0" y1="-40" x2="0" y2="-50" stroke={GOLD} strokeWidth="5" strokeLinecap="round" transform={`rotate(${i * 36})`} />)}
  </g>
);
const Moon: React.FC<{o: number}> = ({o}) => (
  <g opacity={o}>
    <circle r="52" fill="rgba(143,123,255,0.16)" />
    <path d="M10 -30 A30 30 0 1 0 22 22 A24 24 0 1 1 10 -30 Z" fill="#d8d2ff" />
  </g>
);

const Arrow: React.FC<{up: boolean; n: string; col: string; len?: number; o?: number}> = ({up, n, col, len = 120, o = 1}) => (
  <g opacity={o}>
    <line x1="0" y1={up ? len / 2 : -len / 2} x2="0" y2={up ? -len / 2 + 14 : len / 2 - 14} stroke={col} strokeWidth="9" strokeLinecap="round" />
    <path d={up ? `M-20 ${-len / 2 + 22} L0 ${-len / 2} L20 ${-len / 2 + 22}` : `M-20 ${len / 2 - 22} L0 ${len / 2} L20 ${len / 2 - 22}`} stroke={col} strokeWidth="9" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <text x="0" y={-len / 2 - 18} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize="52" fill={col}>{n}</text>
  </g>
);

// screen-space card under the captions
const Card: React.FC<{t: number; a: number; b: number; children: React.ReactNode; y?: number; size?: number}> = ({t, a, b, children, y = 498, size = 58}) => {
  const fr = Math.round(t * FPS);
  const pIn = pop(fr, Math.round(a * FPS), 16), o = Math.min(s(t, a - 0.05, a + 0.15), 1 - s(t, b - 0.2, b));
  if (o <= 0) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: o,
      transform: `translateY(${(1 - pIn) * 24}px) scale(${0.92 + 0.08 * pIn})`}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: size, letterSpacing: 1, color: '#fff', padding: '10px 28px', borderRadius: 18,
        background: 'rgba(20,16,26,0.72)', border: '2px solid rgba(255,210,122,0.28)', boxShadow: '0 10px 40px rgba(0,0,0,0.5)', whiteSpace: 'nowrap'}}>{children}</div>
    </div>
  );
};
const A: React.FC<{c?: string; children: React.ReactNode}> = ({c = AMBER, children}) => <span style={{color: c}}>{children}</span>;

const CAPTIONS = [
  'A [snail] climbs [three,] slips [two.|#8f7bff]', 'When does it [escape?]',
  'It sits at the bottom', 'of a [ten] meter well.',
  'Each [day] it climbs [three] meters.', 'Each [night|#8f7bff] it slides back [two.|#8f7bff]',
  'How many [days] until it gets out?', 'Pause and [guess.]',
  'Most people say [ten,|#b9b8c2]', 'because three up and two down', 'is [one] meter a day.',
  "Let's count.", 'After [seven] days and seven nights,', "it's at [seven] meters.",
  'On day [eight,] it climbs three meters,', 'from seven to [ten.]',
  "It's [out] before night comes,", 'so it never slips back.',
  '[Eight] days, not ten.', 'What was your [guess?]',
];

export const Film: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = false}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const d = dayClock(t), h = heightAt(d);
  // smooth night amount for the sky
  const nightAmt = (() => {
    const f = d - Math.floor(d);
    if (d >= 7.5) return s(t, B.night8 - 0.2, B.night8 + 0.6);
    if (d === 0) return 0.35;
    return f > 0.5 ? Math.min(1, (f - 0.5) * 6) : Math.max(0, 1 - f * 6) * (d >= 1 ? 1 : 0);
  })();

  // camera: close on the snail for the hook, pull back for the well, push toward the rim at the end
  const pull = s(t, B.well - 0.1, B.ten + 0.9);
  const rimPush = s(t, B.to10 - 0.6, B.out + 0.3) * (1 - s(t, B.eight - 0.4, B.eight + 0.3));
  const payCam = s(t, B.eight - 0.4, B.eight + 0.3);
  const guessPush = s(t, B.ask - 0.2, B.most) * (1 - s(t, B.most, B.most + 0.8));
  const hookPush = 0.25 * s(t, 0, B.well, (x) => x) * (1 - pull);
  const z = hookPush + lerp(2.3, 1.12, pull) + 0.18 * rimPush + 0.07 * guessPush + 0.012 * Math.sin(t / 2.3);
  const fx = lerp(SX1 - 60, 375, pull) + rimPush * 95, fy = lerp(BOTTOM - 60, 1095, pull) - rimPush * 115 - payCam * 85;
  const ax = 540, ay = lerp(1120, 1095, pull);
  const cam = `translate(${ax} ${ay}) scale(${z}) translate(${-fx} ${-fy})`;

  // the snail's place: up the right wall, then over the rim onto the grass
  const overRim = s(t, B.to10_end - 0.35, B.to10_end + 0.75);
  const snx = SX1 - 26 + overRim * 70, sny = yOf(h) - 40 * (1 - overRim) - 22 * overRim + Math.sin(overRim * Math.PI) * -26;
  const rot = -90 * (1 - overRim);

  // sun / moon in the sky (right), day counter (left)
  const sunO = d >= 1 || (t > B.day1 - 0.3) ? (1 - nightAmt) : 0;
  const moonO = d > 0.5 ? nightAmt : 0;
  const dayNum = Math.min(8, Math.max(1, Math.ceil(d - 1e-6)));
  const counterO = s(t, B.day1 - 0.2, B.day1 + 0.3) * (1 - s(t, B.eight - 0.4, B.eight));

  // chart history polyline (day-clock → height)
  const chartO = s(t, B.day1 - 0.3, B.day1 + 0.4);
  const pts: {x: number; y: number; up: boolean}[] = [];
  for (let u = 0; u <= d + 1e-6; u += 0.02) pts.push({x: xOfDay(u), y: yOf(heightAt(u)), up: u - Math.floor(u) <= 0.5 || u >= 7});
  const segs: React.ReactNode[] = [];
  for (let i = 1; i < pts.length; i++) segs.push(<line key={i} x1={pts[i - 1].x} y1={pts[i - 1].y} x2={pts[i].x} y2={pts[i].y} stroke={pts[i].up ? AMBER : VIOLET} strokeWidth="6" strokeLinecap="round" />);
  const naive = s(t, B.most + 0.25, B.oneday_end + 0.9, (x) => x);
  const naiveO = 1 - 0.5 * s(t, B.count, B.count + 0.6);

  // tick highlights 8, 9, 10 as the last climb passes them
  const tickLit = (m: number) => (t > B.day8 && m >= 8 ? s(t, lerp(B.day8 + 0.35, B.to10_end, (m - 7) / 3) - 0.2, lerp(B.day8 + 0.35, B.to10_end, (m - 7) / 3) + 0.1) : 0);

  // hook arrows by the snail
  const hookArrows = 1 - s(t, B.well + 0.3, B.ten);
  // night-8 "−2" arrow that finds nothing
  const n8 = s(t, B.night8 - 0.1, B.night8 + 0.4), n8x = s(t, B.never + 0.1, B.never + 0.6);

  const motes = React.useMemo(() => Array.from({length: 26}, (_, i) => ({x: SX0 + 15 + random(`mx${i}`) * (SX1 - SX0 - 30), y: random(`my${i}`), v: 0.01 + random(`mv${i}`) * 0.02, w: 0.5 + random(`mw${i}`), r: 1.5 + random(`mr${i}`) * 2.5})), []);
  const flies = React.useMemo(() => Array.from({length: 9}, (_, i) => ({x: random(`fx${i}`) * 1000 + 40, y: GROUND - 30 - random(`fy${i}`) * 140, w: 0.6 + random(`fw${i}`) * 0.8})), []);
  const ghostH = 10 * s(t, B.most + 0.25, B.oneday_end + 0.9, (x) => x);
  const ghostO = s(t, B.most + 0.05, B.most + 0.35) * (1 - s(t, B.count - 0.1, B.count + 0.4));
  const stars = React.useMemo(() => Array.from({length: 70}, (_, i) => ({x: random(`sx${i}`) * 1080, y: 40 + random(`sy${i}`) * 680, r: 0.8 + random(`sr${i}`) * 1.8, p: random(`sp${i}`) * 6})), []);
  const pebbles = React.useMemo(() => Array.from({length: 90}, (_, i) => ({x: random(`px${i}`) * 1080, y: GROUND + 30 + random(`py${i}`) * 900, r: 2 + random(`pr${i}`) * 7})).filter((p) => p.x < SX0 - 20 || p.x > SX1 + 20), []);

  const skyDay = ['#2a1a10', '#4a2c14'], skyNight = ['#07081a', '#141433'];
  const mix = (a: string, b: string, u: number) => {
    const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
    return `rgb(${pa.map((v, i) => Math.round(lerp(v, pb[i], u))).join(',')})`;
  };
  const skyTop = mix(skyDay[0], skyNight[0], nightAmt), skyBot = mix(skyDay[1], skyNight[1], nightAmt);

  // payoff
  const payO = s(t, B.eight - 0.1, B.eight + 0.25);
  const strike = s(t, B.notten + 0.05, B.notten + 0.4);

  return (
    <AbsoluteFill style={{background: INK}}>
      {audio && <Audio src={staticFile('mix.wav')} />}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute'}}>
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={skyTop} /><stop offset="1" stopColor={skyBot} /></linearGradient>
          <linearGradient id="earth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#24180f" /><stop offset="1" stopColor="#0f0a07" /></linearGradient>
          <linearGradient id="shaft" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#050406" /><stop offset="0.5" stopColor="#0c0a0e" /><stop offset="1" stopColor="#050406" /></linearGradient>
          <radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor="rgba(255,181,52,0.42)" /><stop offset="1" stopColor="rgba(255,181,52,0)" /></radialGradient>
          <radialGradient id="vig" cx="50%" cy="48%" r="70%"><stop offset="0.6" stopColor="rgba(0,0,0,0)" /><stop offset="1" stopColor="rgba(0,0,0,0.6)" /></radialGradient>
        </defs>
        <g transform={cam}>
          {/* sky */}
          <rect x={-600} y={-400} width={2300} height={GROUND + 400} fill="url(#sky)" />
          {stars.map((st, i) => <circle key={i} cx={st.x} cy={st.y} r={st.r} fill="#fff" opacity={(0.15 + 0.6 * nightAmt) * (0.6 + 0.4 * Math.sin(t * 1.3 + st.p))} />)}
          {/* earth */}
          <rect x={-600} y={GROUND} width={2300} height={1400} fill="url(#earth)" />
          {[0.18, 0.42, 0.7].map((u, i) => <path key={i} d={`M-600 ${GROUND + u * 900} Q 200 ${GROUND + u * 900 + 30} 540 ${GROUND + u * 900 - 10} T 1700 ${GROUND + u * 900 + 20}`} stroke="rgba(120,80,40,0.16)" strokeWidth="26" fill="none" />)}
          {pebbles.map((p, i) => <ellipse key={i} cx={p.x} cy={p.y} rx={p.r * 1.3} ry={p.r} fill="rgba(140,100,60,0.18)" />)}
          {/* grass line */}
          <rect x={-600} y={GROUND - 6} width={SX0 + 600} height={12} fill="#2f3a1a" />
          <rect x={SX1} y={GROUND - 6} width={1700} height={12} fill="#2f3a1a" />
          {Array.from({length: 60}, (_, i) => { const x = -100 + i * 22 + random(`g${i}`) * 10; if (x > SX0 - 6 && x < SX1 + 6) return null;
            return <path key={i} d={`M${x} ${GROUND} q 3 -16 ${6 + random(`gq${i}`) * 6} -${14 + random(`gh${i}`) * 14}`} stroke="#4c5d22" strokeWidth="3" fill="none" />; })}
          {/* shaft with stone walls */}
          <rect x={SX0} y={GROUND} width={SX1 - SX0} height={BOTTOM - GROUND + 20} fill="url(#shaft)" />
          {Array.from({length: 22}, (_, r) => [0, 1].map((side) => <rect key={`${r}-${side}`} x={side ? SX1 : SX0 - 18} y={GROUND + r * 34 + (side ? 17 : 0) - 4} width={18} height={30} rx={4} fill="#2b2522" stroke="#3a322c" strokeWidth="1.5" />))}
          <rect x={SX0 - 18} y={BOTTOM} width={SX1 - SX0 + 36} height={30} fill="#1d1612" />
          {/* ruler: ticks across the shaft + numbers on the left */}
          {Array.from({length: 11}, (_, m) => {
            const o = s(t, B.ten - 0.35 + m * 0.07, B.ten - 0.15 + m * 0.07);
            const lit = m === 0 ? 0 : Math.max(tickLit(m), m <= Math.floor(h + 1e-6) && t > B.day1 ? 0.0 : 0);
            return (
              <g key={m} opacity={Math.max(o, t < B.ten - 0.35 ? (m <= 1 ? 1 : 0) : o)}>
                <line x1={SX0} x2={SX1} y1={yOf(m)} y2={yOf(m)} stroke={lit > 0 ? GOLD : 'rgba(255,255,255,0.16)'} strokeWidth={lit > 0 ? 3 : 2} strokeDasharray="6 8" />
                <line x1={SX0 - 30} x2={SX0 - 18} y1={yOf(m)} y2={yOf(m)} stroke="rgba(255,255,255,0.6)" strokeWidth="3" />
                <text x={SX0 - 40} y={yOf(m) + 11} textAnchor="end" fontFamily={SANS} fontWeight={800} fontSize={m === 10 ? 34 : 30}
                  fill={lit > 0 ? GOLD : m === 10 ? '#fff' : 'rgba(255,255,255,0.72)'}>{m === 10 ? '10 m' : m}</text>
              </g>
            );
          })}
          {/* chart: days across, metres up (shares the ruler's height) */}
          <g opacity={chartO}>
            <rect x={CX0 - 22} y={GROUND + 12} width={10 * CDAY + 44} height={BOTTOM - GROUND + 26} rx={16} fill="rgba(255,255,255,0.035)" stroke="rgba(255,255,255,0.08)" strokeWidth="2" />
            <line x1={CX0} x2={xOfDay(10)} y1={BOTTOM} y2={BOTTOM} stroke="rgba(255,255,255,0.35)" strokeWidth="2" />
            {Array.from({length: 10}, (_, k) => {
              const lit8 = k === 7 ? s(t, B.eight - 0.1, B.eight + 0.3) : 0;
              return <text key={k} x={xOfDay(k + 0.5)} y={BOTTOM + 30} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={lit8 ? 26 + 12 * lit8 : 26}
                fill={lit8 ? GOLD : k + 1 <= dayNum && d > 0 && t > B.day1 ? 'rgba(255,255,255,0.8)' : 'rgba(255,255,255,0.3)'}>{k + 1}</text>;
            })}
            <text x={CX0 - 8} y={BOTTOM + 62} fontFamily={SANS} fontWeight={700} fontSize={20} fill="rgba(255,255,255,0.45)" letterSpacing={3}>DAYS →</text>
            {/* naive 1 m a day line */}
            {naive > 0 && (
              <g opacity={naiveO}>
                <line x1={xOfDay(0)} y1={yOf(0)} x2={lerp(xOfDay(0), xOfDay(10), naive)} y2={lerp(yOf(0), yOf(10), naive)} stroke={GREY} strokeWidth="4" strokeDasharray="10 10" />
                <circle cx={xOfDay(10)} cy={yOf(10)} r={10 * naive} fill={GREY} />
              </g>
            )}
            {segs}
            {d > 0 && <circle cx={xOfDay(d)} cy={yOf(h)} r="9" fill={isNight(d) ? VIOLET : AMBER} />}
            {d >= 7.5 && <g opacity={s(t, B.to10_end, B.to10_end + 0.3)}>
              <circle cx={xOfDay(7.5)} cy={yOf(10)} r={16} fill="none" stroke={GOLD} strokeWidth="4" />
              <text x={xOfDay(7.5) - 22} y={yOf(10) + 10} textAnchor="end" fontFamily={SANS} fontWeight={800} fontSize={30} fill={GOLD}>OUT</text>
            </g>}
          </g>
          {/* "1 m" tag after night 1 */}
          {(() => { const o = s(t, B.slide1 + 1.2, B.slide1 + 1.5) * (1 - s(t, B.most, B.most + 0.3)); return o > 0 ? (
            <g opacity={o} transform={`translate(${SX0 + 70} ${yOf(1)})`}>
              <rect x={-52} y={-26} width={104} height={50} rx={12} fill={AMBER} /><text x={0} y={13} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={34} fill={INK}>1 m</text>
            </g>) : null; })()}
          {/* hook arrows */}
          {hookArrows > 0 && <g transform={`translate(${SX1 - 88} ${BOTTOM - 70})`} opacity={hookArrows}>
            <g transform={`translate(0 ${-8 * Math.sin(t * 5)})`}><Arrow up n="3" col={AMBER} len={110} /></g>
            <g transform="translate(-10 0)" />
          </g>}
          {hookArrows > 0 && <g transform={`translate(${SX0 + 45} ${BOTTOM - 80})`} opacity={hookArrows * 0.95}>
            <g transform={`translate(0 ${6 * Math.sin(t * 5 + 2)})`}><Arrow up={false} n="2" col={VIOLET} len={90} /></g>
          </g>}
          {/* live arrows during day 1 / night 1 */}
          {(() => { const o = s(t, B.climb1 - 0.1, B.climb1 + 0.2) * (1 - s(t, B.night1 - 0.2, B.night1)); return o > 0 ? <g transform={`translate(${SX0 + 55} ${yOf(1.5)})`}><Arrow up n="+3" col={AMBER} len={3 * M - 20} o={o} /></g> : null; })()}
          {(() => { const o = s(t, B.slide1 - 0.2, B.slide1 + 0.1) * (1 - s(t, B.slide1 + 1.4, B.slide1 + 1.8)); return o > 0 ? <g transform={`translate(${SX0 + 55} ${yOf(2)})`}><Arrow up={false} n="−2" col={VIOLET} len={2 * M - 10} o={o} /></g> : null; })()}
          {/* motes drifting in the shaft and fireflies over the grass: the place's own life */}
          {motes.map((m, i) => { const y = GROUND + 20 + ((m.y + t * m.v) % 1) * (BOTTOM - GROUND - 30); const x = m.x + 10 * Math.sin(t * m.w + i);
            return <circle key={i} cx={x} cy={y} r={m.r} fill={GOLD} opacity={0.12 + 0.18 * (0.5 + 0.5 * Math.sin(t * 2 + i))} />; })}
          {flies.map((m, i) => <circle key={`f${i}`} cx={m.x + 40 * Math.sin(t * m.w + i)} cy={m.y + 18 * Math.cos(t * m.w * 1.3 + i)} r={3} fill="#ffe7a8" opacity={0.25 + 0.5 * nightAmt * (0.5 + 0.5 * Math.sin(t * 3 + i * 2))} />)}
          {/* the wrong idea: a grey ghost snail walks up 1 m a day to 10 */}
          {ghostO > 0 && <g opacity={ghostO * 0.55} transform={`translate(${SX0 + 40} ${yOf(ghostH) - 30}) rotate(-90) scale(1.05)`} style={{filter: 'grayscale(1)'}}><Snail fr={fr} gleam={0.3} /></g>}
          {ghostO > 0 && <text x={SX0 + 82} y={yOf(ghostH) + 8} fontFamily={SANS} fontWeight={800} fontSize={40} fill="#b9b8c2" opacity={ghostO * s(ghostH, 1.6, 2.2)}>DAY {Math.max(1, Math.ceil(ghostH - 1e-6))}?</text>}
          {/* snail glow + snail */}
          <ellipse cx={snx} cy={sny} rx={90} ry={90} fill="url(#glow)" />
          <g transform={`translate(${snx} ${sny}) rotate(${rot}) scale(${1.15})`}><Snail fr={fr} /></g>
          {/* night 8: the slide that finds nothing */}
          {n8 > 0 && (
            <g transform={`translate(${SX1 - 80} ${yOf(9)})`} opacity={n8 * (1 - 0.65 * n8x)}>
              <Arrow up={false} n="−2" col={VIOLET} len={2 * M - 10} />
              <line x1={-60} y1={-60} x2={lerp(-60, 50, n8x)} y2={lerp(-60, 60, n8x)} stroke="#ff6b6b" strokeWidth="9" strokeLinecap="round" opacity={n8x} />
            </g>
          )}
          {/* sky icons */}
          <g opacity={(1 - payCam) * (1 - s(t, B.oneday_end - 0.3, B.oneday_end) * (1 - s(t, B.count, B.count + 0.3)))}><g transform={`translate(${lerp(770, 790, (d % 1))} ${600 - 30 * Math.sin(Math.PI * Math.min(1, (d % 1) * 2))})`}><Sun o={sunO * (d >= 7.5 ? 1 - nightAmt : 1)} /></g>
          <g transform={`translate(790 ${lerp(660, 590, nightAmt)})`}><Moon o={moonO} /></g></g>
        </g>
        <rect width={1080} height={1920} fill="url(#vig)" />
        <rect y={760} width={1080} height={1160} fill="#000" opacity={0.45 * s(t, B.ask2 - 0.1, B.ask2 + 0.4)} />
        {/* ring timer for the guess */}
        {(() => { const o = s(t, B.guess - 0.15, B.guess + 0.1) * (1 - s(t, B.most - 0.25, B.most)); if (o <= 0) return null;
          const u = s(t, B.guess_end, B.most - 0.2, (x) => x);
          return <g opacity={o} transform="translate(540 1010)">
            <circle r="120" fill="rgba(11,10,16,0.82)" /><circle r="104" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="14" />
            <circle r="104" fill="none" stroke={AMBER} strokeWidth="14" strokeLinecap="round" strokeDasharray={`${2 * Math.PI * 104 * (1 - u)} 999`} transform="rotate(-90)" />
            <text y="44" textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={130} fill="#fff">?</text>
          </g>; })()}
        {/* day counter */}
        <g opacity={counterO} transform="translate(70 612)">
          <rect width={250} height={92} rx={20} fill="rgba(11,10,16,0.7)" stroke={nightAmt > 0.5 ? 'rgba(143,123,255,0.5)' : 'rgba(255,181,52,0.5)'} strokeWidth="3" />
          <text x={26} y={63} fontFamily={SANS} fontWeight={800} fontSize={48} fill="#fff">DAY <tspan fill={dayNum === 8 ? GOLD : '#fff'}>{dayNum}</tspan></text>
          <g transform="translate(205 46) scale(0.42)">{nightAmt > 0.5 ? <Moon o={1} /> : <Sun o={1} />}</g>
        </g>
      </svg>

      {/* on-screen cards */}
      <Card t={t} a={0} b={B.well}><A>3 UP.</A> <A c={VIOLET}>2 DOWN.</A> HOW LONG?</Card>
      <Card t={t} a={B.ten} b={B.day1 - 0.1}>A <A>10 M</A> WELL</Card>
      <Card t={t} a={B.climb1} b={B.ask - 0.1}><A>+3 DAY</A> · <A c={VIOLET}>−2 NIGHT</A></Card>
      <Card t={t} a={B.guess} b={B.most - 0.15} size={66}>PAUSE. <A>GUESS.</A></Card>
      <Card t={t} a={B.three_up} b={B.count}><A>3</A> − <A c={VIOLET}>2</A> = 1 A DAY{t > B.oneday_end - 0.1 ? <span style={{color: GREY}}> → 10 DAYS?</span> : null}</Card>
      <Card t={t} a={B.seven_m} b={B.day8 - 0.1}>DAY 7: <A>7 M</A></Card>
      <Card t={t} a={B.from7} b={B.out - 0.1}>7 + <A>3</A> = <A>10</A></Card>
      <Card t={t} a={B.out} b={B.eight - 0.1}>OUT <A>BEFORE</A> NIGHT</Card>
      {payO > 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 500, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 36, opacity: payO,
          transform: `scale(${0.85 + 0.15 * pop(fr, Math.round(B.eight * FPS), 12)})`}}>
          <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 190, color: GOLD, textShadow: '0 0 40px rgba(255,181,52,0.55), 0 6px 0 #8a4a08', lineHeight: 1}}>8 DAYS</div>
          <div style={{position: 'relative', fontFamily: SANS, fontWeight: 800, fontSize: 110, color: GREY, opacity: 0.4 + 0.6 * s(t, B.notten - 0.1, B.notten + 0.1), lineHeight: 1}}>
            10<div style={{position: 'absolute', left: -6, top: 52, height: 12, width: `${112 * strike}%`, background: '#ff6b6b', borderRadius: 6, transform: 'rotate(-12deg)'}} />
          </div>
        </div>
      )}
      <Card t={t} a={B.ask2} b={B.total + 1} y={1150} size={64}>YOUR <A>GUESS?</A></Card>

      {captions && <Captions boxed t={t} words={words as any} lines={CAPTIONS} accent={AMBER} font={SANS} top={240} size={64} scrim="10,8,14" />}
    </AbsoluteFill>
  );
};
