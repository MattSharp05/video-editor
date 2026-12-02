// The birthday paradox: one device for the whole film. People are glossy gold beads, a pair is a line between two.
// slider 1-365 (guess) -> wall of 365 day tiles -> 23 beads land, two on one day -> the ring of 23 -> every pair drawn,
// one bead at a time (counter 253) -> one pair flares: a match -> 70 beads, 2,415 pairs, 99.9% -> 20 rooms of 23, about
// half with a match -> ASK AROUND. Times: vo/line_starts.json (exact assembly) + cue() for words.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {T} from './timeline';
import words from './words.json';

export const FPS = 30;
export const DUR = Math.round(T.total * FPS);
const W = 1080, CX = 540, CY = 1160;
const GOLD = '#FFB547', HOT = '#FFE9B0', DIM = '#7d6a4e', MYTH = '#8C9AB4', INK = '#0C0A08';
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ez = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(1 - t, 3));
const eio = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const span = (t: number, a: number, b: number) => (b <= a ? (t >= b ? 1 : 0) : Math.min(1, Math.max(0, (t - a) / (b - a))));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const P = (n: number) => { let q = 1; for (let i = 0; i < n; i++) q *= (365 - i) / 365; return 1 - q; };

// The 365 wall: 25 x 15 tiles (last 10 unused), centred on the stage.
const COLS = 25, TS = 28, TG = 6, PITCH = TS + TG;
const GX = CX - (COLS * PITCH - TG) / 2, GY = CY - (15 * PITCH - TG) / 2;
const tileXY = (d: number) => [GX + (d % COLS) * PITCH + TS / 2, GY + Math.floor(d / COLS) * PITCH + TS / 2];
// 23 birthdays: distinct days except bead 22, which lands on bead 9's day (the match the wall shows).
const DAYS: number[] = (() => { const s: number[] = []; let k = 0; while (s.length < 22) { const d = Math.floor(random('day' + k++) * 365); if (!s.includes(d)) s.push(d); } s.push(s[9]); return s; })();
const MATCH_A = 9, MATCH_B = 22;
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const ML = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const dateOf = (d: number) => { let m = 0; while (d >= ML[m]) d -= ML[m++]; return `${MONTHS[m]} ${d + 1}`; };

const ringXY = (i: number, n: number, r: number, rot: number) => {
  const a = Math.PI / 2 + (i / n) * Math.PI * 2 + rot; return [CX + r * Math.cos(a), CY + r * Math.sin(a)];
};

const Bead: React.FC<{x: number; y: number; r: number; o?: number; glow?: number}> = ({x, y, r, o = 1, glow = 0}) => (
  <g opacity={o}>
    {glow > 0 && <circle cx={x} cy={y} r={r * 2.6} fill="url(#halo)" opacity={glow} />}
    <circle cx={x} cy={y + r * 0.25} r={r * 1.05} fill="rgba(0,0,0,0.45)" />
    <circle cx={x} cy={y} r={r} fill="url(#bead)" />
    <ellipse cx={x - r * 0.32} cy={y - r * 0.38} rx={r * 0.38} ry={r * 0.24} fill="rgba(255,255,255,0.75)" />
  </g>
);

const Big: React.FC<{y: number; size: number; color: string; o: number; s?: number; children: React.ReactNode; glow?: boolean; weight?: number; ls?: number}> =
  ({y, size, color, o, s = 1, children, glow, weight = 800, ls = -2}) => (
  <div style={{position: 'absolute', left: 0, width: W, top: y - size * 0.6, textAlign: 'center', fontFamily: SANS, fontWeight: weight,
    fontSize: size, lineHeight: 1.2, letterSpacing: ls, color, opacity: o, transform: `scale(${s})`,
    textShadow: glow ? `0 0 40px rgba(255,181,71,0.55), 0 4px 24px rgba(0,0,0,0.6)` : '0 4px 24px rgba(0,0,0,0.6)'}}>{children}</div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const {L, pauseA, wallFull, feels, crush, ring, notAbout, buildA, buildB, sweepA, flare, seventy, nn, coin, ask, total} = T;

  // ---------- slider (l01 + pause) ----------
  const sliderO = 1 - span(t, L[1] - 0.1, L[1] + 0.2);
  const sweep = 0.08 + ez(span(t, 0, 1.6)) * 0.54;
  const wob = t > pauseA ? 0.12 * Math.sin((t - pauseA) * 5.2) * (1 - span(t, L[1] - 0.2, L[1] + 0.3)) : 0;
  const handle = Math.min(0.98, Math.max(0.02, 0.05 + sweep + wob));
  const handleN = Math.round(1 + handle * 364);
  const pause = span(t, pauseA, L[1]);
  const inPause = t > pauseA - 0.1 && t < L[1] + 0.2;

  // ---------- wall (l02-l03) ----------
  const wallIn = (d: number) => ez(span(t, L[1] + 0.05 + (Math.abs(Math.floor(d / COLS) - 7) * 0.07) + (d % COLS) * 0.012, L[1] + 0.45 + (Math.abs(Math.floor(d / COLS) - 7) * 0.07) + (d % COLS) * 0.012));
  const wallBack = ez(span(t, ring - 0.2, ring + 0.9)); // wall recedes into the background
  const nLanded = (tt: number) => (tt < feels ? 0 : tt < L[2] ? Math.min(8, Math.floor((tt - feels) / 0.22) + 1) : Math.min(23, 8 + Math.floor((tt - L[2]) / ((crush - 0.25 - L[2]) / 15)) + 1));
  const landed = nLanded(t);
  const matchLit = landed >= 23 ? ez(span(t, crush - 0.3, crush)) : 0;

  // ---------- ring ----------
  const rot = t * 0.06;
  const toRing = ez(span(t, ring, ring + 0.9));
  // ring size and count: 23 until 'seventy', then 70; back to 23 for the rooms
  const grow = eio(span(t, seventy, seventy + 1.8));
  const back = eio(span(t, coin - 1.0, coin - 0.2));
  const R = lerp(lerp(300, 340, grow), 300, back);
  const nRing = lerp(lerp(23, 70, grow), 23, back); // continuous: beads slide round as others join or leave
  const beadR = lerp(lerp(17, 11, grow), 17, back);

  // spotlight on YOU (l04)
  const youOn = ez(span(t, ring + 0.55, ring + 0.95)) * (1 - span(t, T.youOff, T.youOff + 0.25));
  const spread = ez(span(t, T.youOff, T.youOff + 0.6)) * (1 - span(t, buildA, buildA + 0.4));

  // pair build (l05-l06): person p of 23 joins at time pj(p); its lines draw to everyone before it
  const pj = (p: number) => buildA + (buildB - buildA) * Math.pow(p / 22, 0.85);
  const pairAt = (i: number, j: number) => pj(Math.max(i, j)) + Math.min(i, j) * 0.012;
  let shown = 0; for (let p = 1; p < 23; p++) if (t >= pj(p)) shown += p;
  const ppl = (() => { let p = 1; while (p < 23 && t >= pj(p)) p++; return p; })();
  // 70: new beads 23..69 join between seventy and nn
  const pj70 = (p: number) => seventy + 0.3 + (nn - 0.2 - seventy - 0.3) * ((p - 23) / 46);
  let shown70 = 0; for (let p = 23; p < 70; p++) if (t >= pj70(p)) shown70 += p;
  const ppl70 = (() => { let p = 23; while (p < 70 && t >= pj70(p)) p++; return p; })();
  const pairs = t < seventy ? shown : 253 + shown70;
  const people = t < seventy ? ppl : ppl70;
  const pNow = t < buildA ? 0 : P(people);

  // sweep + flare (l07)
  const swp = span(t, sweepA, flare);
  const flareK = ez(span(t, flare, flare + 0.35)) * (1 - span(t, seventy, seventy + 0.6));

  // rooms (l09)
  const rooms = ez(span(t, coin - 0.9, coin + 0.2));
  const roomsLit = (k: number) => ez(span(t, coin + 0.15 + k * 0.06, coin + 0.4 + k * 0.06));
  const askK = ez(span(t, ask, ask + 0.4));

  // gauge arc around the ring (shows from the build to the rooms)
  const gaugeO = span(t, buildA - 0.2, buildA + 0.3) * (1 - span(t, coin - 1.0, coin - 0.5));
  const shownP = pNow;

  // headline numbers in the band between the captions and the ring
  const headY = 700;

  const lines: React.ReactNode[] = [];
  const ringOpacity = toRing * (1 - rooms * rooms);
  const pos = (i: number) => {
    if (i < 23 && toRing < 1) {
      const [tx, ty] = tileXY(DAYS[i]); const [rx, ry] = ringXY(i, 23, R, rot);
      const k = ez(span(t, ring + i * 0.012, ring + 0.7 + i * 0.012));
      return [lerp(tx, rx, k), lerp(ty, ry, k)];
    }
    if (i >= 23) {
      const [rx, ry] = ringXY(i, nRing, R, rot);
      const k = ez(span(t, pj70(i) - 0.5, pj70(i)));
      const a = Math.atan2(ry - CY, rx - CX);
      return [lerp(CX + 900 * Math.cos(a), rx, k), lerp(CY + 900 * Math.sin(a), ry, k)];
    }
    return ringXY(i, nRing, R, rot);
  };
  const bob = (i: number, q: number[]) => [q[0] + 2.5 * Math.cos(t * 1.7 + i * 0.9), q[1] + 3.5 * Math.sin(t * 2.2 + i * 1.3)];
  const P23: number[][] = [], PALL: number[][] = [];
  for (let i = 0; i < 70; i++) { const q = bob(i, pos(i)); PALL.push(q); if (i < 23) P23.push(q); }

  if (t >= buildA - 0.1 && rooms < 1) {
    const N = t >= seventy ? 70 : 23;
    const base = t >= seventy ? lerp(0.5, 0.13, grow) : 0.5;
    for (let i = 1; i < N; i++) for (let j = 0; j < i; j++) {
      const at = i < 23 ? pairAt(i, j) : pj70(i) + j * 0.002;
      const k = span(t, at, at + 0.22);
      if (k <= 0) continue;
      const [x1, y1] = PALL[i], [x2, y2] = PALL[j];
      const idx = (i * (i - 1)) / 2 + j;
      let o = base * (t > pj(i) + 0.4 || i >= 23 ? 0.75 : 1);
      let col = GOLD;
      if (swp > 0 && i < 23 && t < seventy) {
        const head = swp * 253, d = head - idx;
        const ping = d >= 0 && d < 14 ? 1 - d / 14 : 0;
        o = 0.22 + 0.7 * ping;
        if (ping > 0) col = HOT;
      }
      // the held web: a beam of light turns through it (after 253 lands, and at 70 people)
      const beamOn = span(t, buildB + 0.3, buildB + 0.8) * (1 - span(t, sweepA - 0.3, sweepA)) + span(t, nn - 0.2, nn + 0.4) * (1 - span(t, coin - 1.0, coin - 0.6));
      if (beamOn > 0) {
        const ang = Math.atan2((y1 + y2) / 2 - CY, (x1 + x2) / 2 - CX);
        const beam = Math.max(0, Math.cos(ang - t * 2.4)); o *= 1 + beamOn * (1.6 * Math.pow(beam, 6) - 0.35);
        if (beam > 0.9) col = HOT;
      }
      const isMatch = (i === MATCH_B && j === MATCH_A);
      if (isMatch && flareK > 0) { o = lerp(o, 1, flareK); col = HOT; }
      o *= 1 - back * (i >= 23 ? 1 : 0);
      lines.push(<line key={idx} x1={x2} y1={y2} x2={lerp(x2, x1, ez(k))} y2={lerp(y2, y1, ez(k))} stroke={col}
        strokeWidth={isMatch && flareK > 0 ? lerp(2.2, 6, flareK) : t >= seventy ? 1.3 : 2.2} strokeOpacity={o} strokeLinecap="round" />);
    }
  }

  // background: the calendar wall as the film's world, big and dim, drifting
  const bgDrift = t * 6;

  return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden'}}>
      <Audio src={staticFile('mix.wav')} />
      <AbsoluteFill style={{transform: `translate(${5 * Math.sin(t * 0.41)}px, ${8 * Math.sin(t * 0.33)}px) scale(${1.02 + 0.02 * Math.sin(t * 0.5)})`}}>
      <svg width={W} height={1920} style={{position: 'absolute'}}>
        <defs>
          <radialGradient id="bead" cx="0.38" cy="0.32" r="0.75">
            <stop offset="0" stopColor="#FFF1C8" /><stop offset="0.35" stopColor="#FFC25A" /><stop offset="0.8" stopColor="#B86F12" /><stop offset="1" stopColor="#6B3D06" />
          </radialGradient>
          <radialGradient id="halo"><stop offset="0" stopColor="#FFB547" stopOpacity="0.55" /><stop offset="1" stopColor="#FFB547" stopOpacity="0" /></radialGradient>
          <radialGradient id="stage" cx="0.5" cy="0.6" r="0.6"><stop offset="0" stopColor="#2a1d0e" /><stop offset="1" stopColor={INK} /></radialGradient>
          <radialGradient id="spot"><stop offset="0" stopColor="#FFE3A6" stopOpacity="0.55" /><stop offset="1" stopColor="#FFE3A6" stopOpacity="0" /></radialGradient>
          <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3a2e20" /><stop offset="1" stopColor="#231b12" /></linearGradient>
        </defs>
        <rect width={W} height={1920} fill="url(#stage)" />
        {/* warm dust drifting through the stage light: the room's own life */}
        {Array.from({length: 60}, (_, k) => {
          const z = 0.4 + random('dz' + k) * 0.9, x = ((random('dx' + k) * (W + 100) + t * (8 + 14 * z) * (random('ds' + k) > 0.5 ? 1 : -1)) % (W + 100) + W + 100) % (W + 100) - 50;
          const y = ((random('dy' + k) * 2000 - t * 22 * z) % 2000 + 2000) % 2000 - 40;
          return <circle key={'m' + k} cx={x} cy={y} r={1.2 + 2.6 * z} fill="#FFD28A" opacity={(0.08 + 0.22 * z) * (0.6 + 0.4 * Math.sin(t * 2 + k))} />;
        })}
        {/* background world: a huge dim calendar drifting up */}
        <g opacity={0.07}>
          {Array.from({length: 13 * 22}, (_, k) => {
            const x = (k % 13) * 90 - 40, y = Math.floor(k / 13) * 90 - ((bgDrift) % 90) - 40;
            return <rect key={k} x={x} y={y} width={76} height={76} rx={10} fill="none" stroke="#c9a46a" strokeWidth={2} />;
          })}
        </g>

        {/* slider (l01) */}
        {sliderO > 0 && <g opacity={sliderO}>
          <rect x={140} y={CY - 7} width={800} height={14} rx={7} fill="#2b2218" stroke="#5a4732" />
          <rect x={140} y={CY - 7} width={800 * handle} height={14} rx={7} fill={GOLD} opacity={0.55} />
          {Array.from({length: 13}, (_, k) => <rect key={k} x={140 + k * (800 / 12) - 1.5} y={CY + 22} width={3} height={k % 3 ? 10 : 18} fill="#6d5a40" />)}
          <Bead x={140 + 800 * handle} y={CY} r={30} glow={0.8 + 0.2 * Math.sin(t * 8)} />
        </g>}

        {/* the wall of 365 days (l02-l03), then the background of the ring */}
        {t > L[1] && <g opacity={lerp(1, 0.16, wallBack)} transform={`translate(${CX} ${CY}) scale(${lerp(1, 1.25, wallBack)}) translate(${-CX} ${-CY})`}>
          {Array.from({length: 365}, (_, d) => {
            const k = wallIn(d); if (k <= 0) return null;
            const [x, y] = tileXY(d);
            const hit = toRing < 0.5 && DAYS.slice(0, landed).includes(d);
            const isM = toRing < 0.5 && d === DAYS[MATCH_A];
            return <rect key={d} x={x - (TS / 2) * k} y={y - (TS / 2) * k} width={TS * k} height={TS * k} rx={5}
              fill={isM && matchLit > 0 ? HOT : hit ? '#5c4320' : 'url(#tile)'} stroke={isM && matchLit > 0 ? HOT : '#4a3a26'} strokeWidth={1.2}
              opacity={isM && matchLit > 0 ? 0.5 + 0.5 * matchLit : 0.72 + 0.28 * Math.max(0, Math.sin((d % COLS) * 0.35 + Math.floor(d / COLS) * 0.25 - t * 4))} />;
          })}
        </g>}
        {/* beads landing on their birthdays (l02-l03) */}
        {t > feels && toRing < 1 && DAYS.slice(0, landed).map((d, i) => {
          const at = i < 8 ? feels + i * 0.22 : L[2] + (i - 7) * ((crush - 0.25 - L[2]) / 15);
          const k = ez(span(t, at - 0.0001, at + 0.25));
          const [x, y] = tileXY(d);
          return <Bead key={i} x={x + (i === MATCH_B ? 6 : 0)} y={lerp(y - 140, y, k) - (i === MATCH_B ? 6 : 0)} r={12} o={k}
            glow={(i === MATCH_A || i === MATCH_B) ? matchLit : 0} />;
        })}

        {matchLit > 0 && toRing < 1 && (() => { const [x, y] = tileXY(DAYS[MATCH_A]); return <g opacity={matchLit * (1 - toRing)}>
          <circle cx={x} cy={y} r={lerp(60, 30, matchLit)} fill="none" stroke={HOT} strokeWidth={4} />
        </g>; })()}

        {/* gauge arc around the ring */}
        {gaugeO > 0 && <g opacity={gaugeO}>
          <circle cx={CX} cy={CY} r={R + 52} fill="none" stroke="#2c2318" strokeWidth={14} />
          <circle cx={CX} cy={CY} r={R + 52} fill="none" stroke={GOLD} strokeWidth={14} strokeLinecap="round"
            strokeDasharray={`${2 * Math.PI * (R + 52) * shownP} ${2 * Math.PI * (R + 52)}`} transform={`rotate(-90 ${CX} ${CY})`} />
        </g>}

        {/* spotlight: YOU, then it splits across everyone (l04) */}
        {youOn > 0 && <circle cx={P23[0][0]} cy={P23[0][1]} r={150} fill="url(#spot)" opacity={youOn} />}

        <g transform={`translate(${lerp(0, 420 - CX * (64 / 300), rooms)} ${lerp(0, 1140 - CY * (64 / 300), rooms)}) scale(${lerp(1, 64 / 300, rooms)})`}>
        {/* ripples of light on the landings: 253 drawn, the match, 99.9% */}
        {[buildB, flare, nn].map((at, k) => { const q = span(t, at, at + 1.0); if (q <= 0 || q >= 1) return null;
          return <circle key={'rp' + k} cx={CX} cy={CY} r={lerp(40, R + 160, ez(q))} fill="none" stroke={HOT} strokeWidth={lerp(14, 1, q)} strokeOpacity={0.8 * (1 - q)} />; })}
        {/* pair lines */}
        <g opacity={ringOpacity}>{lines}</g>

        {/* beads on the ring */}
        {toRing > 0 && rooms < 1 && <g opacity={1 - rooms * rooms}>
          {PALL.slice(0, 70).map(([x, y], i) => {
            if (i >= 23 && (t < pj70(i) - 0.5 || back >= 1 || t < seventy)) return null;
            const joined = t < buildA - 0.2 ? 1 : i === 0 || t >= pj(i) ? 1 : 0.45;
            const hot = (i === MATCH_A || i === MATCH_B) ? flareK : 0;
            const just = i < 23 && t >= pj(i) && t < pj(i) + 0.35 && t > buildA ? 1 - (t - pj(i)) / 0.35 : 0;
            return <Bead key={i} x={x} y={y} r={beadR * (1 + 0.35 * hot + 0.25 * just)} o={(i >= 23 ? 1 - back : 1) * joined}
              glow={Math.max(spread * 0.7, hot, just, i === 0 ? youOn : 0)} />;
          })}
        </g>}
        </g>

        {/* 20 rooms of 23 (l09) */}
        {rooms > 0 && <g opacity={rooms}>
          {Array.from({length: 20}, (_, k) => {
            const cx = 180 + (k % 4) * 240, cy = 800 + Math.floor(k / 4) * 170 + (k % 2) * 0;
            const lit = [0, 3, 5, 6, 9, 10, 12, 15, 17, 18].includes(k);
            const a = random('ra' + k), b = random('rb' + k);
            const r = 64 * lerp(1.6, 1, rooms);
            const pts = Array.from({length: 23}, (_, i) => { const an = Math.PI / 2 + (i / 23) * Math.PI * 2 + rot; return [cx + r * Math.cos(an), cy + r * Math.sin(an)]; });
            const ia = Math.floor(a * 23), ib = (ia + 3 + Math.floor(b * 17)) % 23;
            const lk = lit ? roomsLit(k) : 0;
            return <g key={k}>
              {lk > 0 && <circle cx={cx} cy={cy} r={r * 1.5} fill="url(#halo)" opacity={0.6 * lk} />}
              {pts.map(([x, y], i) => pts.slice(0, i).map(([x2, y2], j) => <line key={i * 30 + j} x1={x} y1={y} x2={x2} y2={y2} stroke={GOLD} strokeOpacity={0.09} strokeWidth={1} />))}
              {lk > 0 && <line x1={pts[ia][0]} y1={pts[ia][1]} x2={pts[ib][0]} y2={pts[ib][1]} stroke={HOT} strokeWidth={4} strokeOpacity={lk} strokeLinecap="round" />}
              {pts.map(([x, y], i) => <circle key={'d' + i} cx={x} cy={y} r={(i === ia || i === ib) && lk > 0 ? 7 : 5} fill={(i === ia || i === ib) && lk > 0 ? HOT : '#c58a2e'} />)}
            </g>;
          })}
        </g>}
      </svg>

      {/* ---------- words in the picture (headline band) ---------- */}
      {/* l01: the guess */}
      {sliderO > 0 && <>
        <Big y={CY + 100} size={44} color="#bfa57c" o={sliderO} ls={2} weight={700}>1{' '.repeat(30)}365</Big>
        <Big y={CY - 120} size={64} color={HOT} o={sliderO} glow>{handleN}<span style={{fontSize: 34, letterSpacing: 2, color: '#d9c39c'}}> people</span></Big>
        <Big y={headY} size={150} color={GOLD} o={sliderO} s={1 + 0.06 * Math.sin(t * 6) * (inPause ? 1 : 0)} glow>?</Big>
      </>}
      <Big y={CY + 230} size={54} color="#fff" ls={1} o={sliderO}>How many people until<br />two share a birthday?</Big>
      {inPause && <Big y={headY + 175} size={46} color="#fff" o={ez(span(t, pauseA - 0.1, pauseA + 0.2)) * (1 - span(t, L[1] - 0.1, L[1] + 0.2))} ls={6} weight={800}>PAUSE &amp; GUESS</Big>}
      {inPause && <svg width={W} height={1920} style={{position: 'absolute'}} opacity={1 - span(t, L[1] - 0.1, L[1] + 0.2)}>
        <circle cx={CX} cy={headY - 2} r={120} fill="none" stroke={GOLD} strokeWidth={8} strokeOpacity={0.9}
          strokeDasharray={`${2 * Math.PI * 120 * (1 - pause)} ${2 * Math.PI * 120}`} transform={`rotate(-90 ${CX} ${headY - 2})`} />
      </svg>}
      {/* l02: 365 days, feels like 180 */}
      <Big y={headY - 20} size={120} color={HOT} glow o={ez(span(t, L[1] + 0.2, L[1] + 0.5)) * (1 - span(t, feels + 0.2, feels + 0.45))}>
        {Math.round(365 * ez(span(t, L[1] + 0.1, wallFull)))}<span style={{fontSize: 54, letterSpacing: 4}}> DAYS</span></Big>
      <Big y={headY - 20} size={110} color={MYTH} o={ez(span(t, feels + 0.45, feels + 0.75)) * (1 - span(t, crush - 0.05, crush + 0.1))}
        s={1 - 0.5 * ez(span(t, crush - 0.15, crush))}>~180 people?</Big>
      {/* l03: just 23 */}
      <Big y={headY - 40} size={190} color={GOLD} glow o={ez(span(t, crush, crush + 0.15)) * (1 - span(t, ring + 0.7, ring + 1.0))}
        s={lerp(1.5, 1, ez(span(t, crush, crush + 0.3)))}>23</Big>
      <Big y={headY + 105} size={50} color="#fff" ls={1} weight={800} o={ez(span(t, crush + 0.1, crush + 0.35)) * (1 - span(t, ring + 0.7, ring + 1.0))}>
        people = <span style={{color: GOLD}}>50.7%</span> chance of a match</Big>
      {matchLit > 0 && toRing < 1 && (() => { const [x, y] = tileXY(DAYS[MATCH_A]); return <div style={{position: 'absolute', left: Math.min(x - 130, W - 330), top: y + 40, width: 260, textAlign: 'center',
        fontFamily: SANS, fontWeight: 800, fontSize: 36, opacity: matchLit * (1 - toRing)}}><span style={{background: HOT, color: INK, borderRadius: 12, padding: '4px 14px'}}>SAME DAY!</span></div>; })()}
      {/* l04: YOU tag */}
      {youOn > 0 && <div style={{position: 'absolute', left: P23[0][0] - 100, width: 200, top: P23[0][1] + 30, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 40, letterSpacing: 4, color: HOT, opacity: youOn, textShadow: '0 0 30px rgba(255,181,71,0.6)'}}>YOU</div>}
      {/* l05-l08: pairs counter, one header for 23 and 70 people */}
      <Big y={headY - 70} size={150} color={HOT} glow o={span(t, buildA, buildA + 0.3) * (1 - span(t, coin - 1.0, coin - 0.6))}
        s={1 + 0.08 * (t > buildB && t < buildB + 0.4 ? 1 - (t - buildB) / 0.4 : 0)}>{pairs.toLocaleString('en-US')}</Big>
      <Big y={headY + 35} size={44} color="#fff" ls={6} weight={800} o={span(t, buildA, buildA + 0.3) * (1 - span(t, coin - 1.0, coin - 0.6))}>
        PAIRS <span style={{color: '#d9c39c', fontWeight: 700}}>· {people} PEOPLE</span></Big>
      {/* gauge label */}
      <Big y={CY + 3} size={64} color={GOLD} glow o={gaugeO * span(t, buildA + 0.3, buildA + 0.8) * (1 - span(t, seventy + 0.1, seventy + 0.4)) * (1 - flareK * 0.85) * (1 - span(t, sweepA, sweepA + 0.2) * (1 - span(t, flare - 0.2, flare)))}>
        {(shownP * 100).toFixed(1)}%</Big>
      <Big y={CY + 3} size={40} color={HOT} ls={2} o={span(t, sweepA + 0.1, sweepA + 0.3) * (1 - span(t, flare - 0.25, flare - 0.05))}>each pair:<br />same birthday?</Big>
      {/* l07: matching date tags */}
      {flareK > 0 && [MATCH_A, MATCH_B].map((i) => {
        const [x, y] = P23[i]; const out = x > CX ? 1 : -1;
        return <div key={i} style={{position: 'absolute', left: x + out * 34 - (out < 0 ? 170 : 0), top: y - 26, width: 170, textAlign: out < 0 ? 'right' : 'left',
          fontFamily: SANS, fontWeight: 800, fontSize: 38, color: INK, opacity: flareK}}>
          <span style={{background: HOT, borderRadius: 12, padding: '4px 12px', boxShadow: '0 0 30px rgba(255,200,110,0.6)'}}>{dateOf(DAYS[MATCH_A])}</span></div>;
      })}
      {flareK > 0 && <Big y={CY} size={58} color={HOT} glow o={flareK} ls={4}>MATCH!</Big>}
      {/* l08: 70 people */}
      <Big y={CY + 3} size={lerp(64, 96, ez(span(t, nn, nn + 0.4)))} color={HOT} glow o={span(t, seventy + 0.3, seventy + 0.6) * (1 - span(t, coin - 1.0, coin - 0.6))}>
        {(shownP * 100).toFixed(1)}%</Big>
      {/* l09: rooms */}
      <Big y={headY - 50} size={58} color="#fff" ls={3} weight={800} o={span(t, coin - 0.4, coin - 0.1) * (1 - span(t, coin + 0.4, coin + 0.6))}>
        20 ROOMS OF 23 PEOPLE</Big>
      <Big y={headY - 50} size={58} color={HOT} glow ls={3} o={ez(span(t, coin + 0.6, coin + 0.9)) * (1 - span(t, ask - 0.15, ask + 0.1))}>ABOUT HALF HAVE A MATCH</Big>
      <Big y={headY - 105} size={110} color={GOLD} glow ls={2} o={askK} s={lerp(0.8, 1, askK)}>ASK AROUND</Big>
      <Big y={headY - 10} size={44} color="#fff" ls={1} weight={800} o={ez(span(t, ask + 0.3, ask + 0.7))}>1 in 2 rooms of 23 has a shared birthday</Big>

      </AbsoluteFill>
      {captions && <Captions t={t} words={words} lines={T.captions} accent={GOLD} font={SANS} scrim="12,8,4" />}
    </AbsoluteFill>
  );
};
