// How a QR code still scans when torn. One real, decodable QR code (version 2, level H, "STILL SCANS"; qr/make_qr.py)
// on a dark stage, every damage shape checked with a real decoder (qr/tear_test.py). Thread: the code is torn and the
// phone's scan bracket still locks (✓ STILL SCANS) -> the piece returns, x-ray: message squares amber, backup silver
// -> backup bytes shimmer in 8-square chunks (error correction) -> the tear again, amber threads from the backup
// refill the missing bytes -> the L-M-Q-H gauge climbs to 30%, torn / smudged / logo each still lock -> the corner
// square is torn: red ✗, nothing scans; it snaps back and the three corner squares rise -> a triangle joins them, the
// code spins 30° and upside down and still locks -> the corners hold while a bite, a smudge and a sticker land: ✓.
// Visual language: amber = the message (and what the camera locks on), silver = backup, coral = fails.
import React from 'react';
import {AbsoluteFill, Audio, random, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {T} from './timeline';
import words from './words.json';
import qr from './qr.json';
import dmg from './damage.json';

export const FPS = 30;
export const DUR = Math.round(T.total * FPS);
const W = 1080;
const GOLD = '#FFB547', HOT = '#FFE9B0', SILVER = '#BFCADB', CORAL = '#FF5E4A', INK = '#17120C', PAPER = '#F3E9D8';
const N = 25, M = 26, CX = 540, CY = 960, X0 = CX - (N * M) / 2, Y0 = CY - (N * M) / 2;
type P = number[][];
const D = dmg as unknown as Record<string, P>;
const ROLE = qr.role as string[], DARK = qr.dark as number[][], CWI = qr.cw as number[][];
const ez = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(1 - t, 3));
const eio = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const span = (t: number, a: number, b: number) => (b <= a ? (t >= b ? 1 : 0) : Math.min(1, Math.max(0, (t - a) / (b - a))));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const kf = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], eio(span(t, keys[i - 1][0], keys[i][0])));
  return keys[keys.length - 1][1];
};
const pulse = (t: number, at: number, d = 0.45) => (t >= at && t < at + d ? Math.sin((Math.PI * (t - at)) / d) : 0);
const px = (p: number[]) => [X0 + p[0] * M, Y0 + p[1] * M];
const path = (poly: P) => 'M ' + poly.map((p) => px(p).map((v) => v.toFixed(1)).join(' ')).join(' L ') + ' Z';
const inPoly = (x: number, y: number, poly: P) => {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
};
// modules of the film's tear, grouped by codeword (for the rebuild)
const TORN = (() => {
  const out: {r: number; c: number; k: number}[] = [];
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (inPoly(c + 0.5, r + 0.5, D.tear) && CWI[r][c] >= 0) out.push({r, c, k: CWI[r][c]});
  return out;
})();
const TORN_CW = [...new Set(TORN.map((m) => m.k))].sort((a, b) => a - b);
// one backup codeword's centre per torn codeword: where its repair thread starts
const CW_CENTRE = (() => {
  const acc: Record<number, [number, number, number]> = {};
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) { const k = CWI[r][c]; if (k < 0) continue; acc[k] = acc[k] || [0, 0, 0]; acc[k][0] += c + 0.5; acc[k][1] += r + 0.5; acc[k][2]++; }
  return Object.fromEntries(Object.entries(acc).map(([k, v]) => [k, [v[0] / v[2], v[1] / v[2]]])) as Record<number, number[]>;
})();
const FINDERS = [[3.5, 3.5], [21.5, 3.5], [3.5, 21.5]];

// ---------- the code ----------
type CodeLook = {xray: number; lift: number; wave: number; gold: number; finder: number; grey: number; shimmer: number};
const Code: React.FC<{t: number; look: CodeLook}> = ({t, look}) => {
  const {xray, lift, wave, gold, finder, grey, shimmer} = look;
  const cards = [] as React.ReactNode[];
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
    const role = ROLE[r][c], dark = DARK[r][c] === 1, k = CWI[r][c];
    const isD = role === 'D', isE = role === 'E', isP = role === 'P';
    // backup chunks shimmer one codeword at a time (8 squares together)
    const sh = isE && shimmer > 0 ? Math.max(0, 1 - Math.abs(((shimmer * 34) % 34) - (k - 16)) / 2.2) : 0;
    const l = (isD || isE ? lift : 0) * (0.6 + 0.4 * Math.sin(wave + c * 0.5 + r * 0.3)) + sh * 0.5;
    const s = M - 3 + (isP ? finder * 2 : 0);
    let fill = INK;
    if (xray > 0) {
      const role_c = isD ? (gold > 0 ? GOLD : SILVER) : isE ? SILVER : isP ? (finder > 0 ? GOLD : '#6C645A') : '#5A534A';
      fill = role_c;
    }
    if (grey > 0) fill = '#4A4540';
    const op = xray > 0 ? (isD ? lerp(0.85, 1, gold) : isE ? 0.8 + 0.2 * sh : isP ? lerp(0.5, 1, finder) : 0.42) : 1;
    const x = X0 + c * M + 1.5, y = Y0 + r * M + 1.5 - l * 6;
    if (dark) cards.push(<rect key={`${r}-${c}`} x={x} y={y} width={s} height={s} rx={xray * 6 + 2} fill={fill} opacity={xray > 0 ? op : 1} />);
    else if (xray > 0.3 && (isD || isE)) cards.push(<rect key={`${r}-${c}`} x={x + 3} y={y + 3} width={s - 6} height={s - 6} rx={5} fill="none" stroke={isD && gold > 0 ? GOLD : SILVER} strokeWidth={1.5} opacity={0.22 * xray} />);
  }
  return (
    <g>
      {/* card: cream paper; in x-ray it turns to dark glass */}
      <rect x={X0 - 2 * M} y={Y0 - 2 * M} width={(N + 4) * M} height={(N + 4) * M} rx={34} fill={PAPER} opacity={1 - xray} />
      <rect x={X0 - 2 * M} y={Y0 - 2 * M} width={(N + 4) * M} height={(N + 4) * M} rx={34} fill="url(#glass)" opacity={xray} />
      <rect x={X0 - 2 * M} y={Y0 - 2 * M} width={(N + 4) * M} height={(N + 4) * M} rx={34} fill="url(#gloss)" />
      <rect x={X0 - 2 * M + 1} y={Y0 - 2 * M + 1} width={(N + 4) * M - 2} height={(N + 4) * M - 2} rx={33} fill="none" stroke={xray > 0.5 ? 'rgba(255,220,160,0.35)' : 'rgba(255,255,255,0.7)'} strokeWidth={2} />
      {xray > 0 && gold > 0 && <rect x={X0 + 15 * M} y={Y0 + 9 * M} width={10 * M} height={16 * M} rx={20} fill={GOLD} opacity={0.12 * gold * xray} filter="url(#blur)" />}
      {cards}
      {finder > 0 && FINDERS.map(([fx, fy], i) => {
        const [x, y] = px([fx, fy]);
        return <rect key={i} x={x - 3.5 * M - 10} y={y - 3.5 * M - 10} width={7 * M + 20} height={7 * M + 20} rx={18} fill="none" stroke={GOLD} strokeWidth={5} opacity={finder} filter="url(#glow)" />;
      })}
    </g>
  );
};

// ---------- the phone's scan bracket and readout ----------
const Bracket: React.FC<{t: number; lock: number; fail: number; o: number}> = ({t, lock, fail, o}) => {
  const pad = lerp(110, 72, ez(lock)) + 8 * Math.sin(t * 5) * (1 - lock) * (1 - fail);
  const half = (N * M) / 2 + pad, len = 70, col = fail > 0 ? CORAL : lock > 0 ? GOLD : 'rgba(255,233,176,0.75)';
  const cs = [[-1, -1], [1, -1], [-1, 1], [1, 1]];
  return (
    <g opacity={o}>
      {cs.map(([sx, sy], i) => {
        const x = CX + sx * half, y = CY + sy * half;
        return <path key={i} d={`M ${x} ${y - sy * len} L ${x} ${y} L ${x - sx * len} ${y}`} fill="none" stroke={col} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" filter={lock > 0 || fail > 0 ? 'url(#glow)' : undefined} />;
      })}
    </g>
  );
};
const Readout: React.FC<{ok: number; fail: number; t: number}> = ({ok, fail}) => {
  const o = Math.max(ok, fail); if (o <= 0) return null;
  const good = fail <= 0, y = 1500, s = 0.9 + 0.1 * ez(o);
  return (
    <g opacity={o} transform={`translate(${CX} ${y}) scale(${s})`}>
      <rect x={-250} y={-52} width={500} height={104} rx={52} fill="rgba(20,15,10,0.85)" stroke={good ? GOLD : CORAL} strokeWidth={4} />
      <circle cx={-190} cy={0} r={30} fill={good ? GOLD : CORAL} />
      {good ? <path d="M -204 1 L -194 12 L -175 -12" stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        : <path d="M -201 -11 L -179 11 M -179 -11 L -201 11" stroke={INK} strokeWidth={8} strokeLinecap="round" />}
      <text x={30} y={16} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={44} fill={good ? HOT : '#FFC4B8'} letterSpacing={1}>{good ? 'STILL SCANS' : 'NO CODE FOUND'}</text>
    </g>
  );
};

// ---------- stage ----------
const Stage: React.FC<{t: number}> = ({t}) => {
  // the film's world, far back: a wall of tiny codes drifting slowly, one of them catching amber now and then
  const tiles = [] as React.ReactNode[];
  for (let i = 0; i < 60; i++) {
    const gx = (i % 6) * 210 - 90 + ((t * 9) % 210), gy = Math.floor(i / 6) * 210 - 60 + (i % 2) * 40;
    const hot = Math.max(0, Math.sin(t * 0.9 + i * 2.3)) ** 12;
    tiles.push(<g key={i} opacity={0.1 + 0.18 * hot}>
      <rect x={gx} y={gy} width={120} height={120} rx={12} fill="none" stroke={hot > 0.3 ? GOLD : '#8c7a62'} strokeWidth={2} />
      {[0, 1, 2].map((j) => <rect key={j} x={gx + [10, 80, 10][j]} y={gy + [10, 10, 80][j]} width={30} height={30} rx={4} fill={hot > 0.3 ? GOLD : '#8c7a62'} />)}
    </g>);
  }
  return <g filter="url(#soft)">{tiles}</g>;
};

const Damage: React.FC<{name: string; o: number; drop?: number; kind: 'ink' | 'logo'}> = ({name, o, drop = 0, kind}) => {
  if (o <= 0) return null;
  const poly = D[name];
  if (kind === 'ink') return <path d={path(poly)} fill="#0E0B09" opacity={0.93 * o} filter="url(#inkblur)" />;
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
  const [x0, y0] = px([Math.min(...xs), Math.min(...ys)]), [x1, y1] = px([Math.max(...xs), Math.max(...ys)]);
  const w = x1 - x0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  return (
    <g opacity={o} transform={`translate(${cx} ${cy - drop * 140}) scale(${1 + drop * 0.4})`}>
      <rect x={-w / 2 + 6} y={-w / 2 + 14} width={w} height={w} rx={w * 0.22} fill="rgba(0,0,0,0.45)" filter="url(#blur)" />
      <rect x={-w / 2} y={-w / 2} width={w} height={w} rx={w * 0.22} fill="url(#logo)" />
      <rect x={-w / 2 + 8} y={-w / 2 + 6} width={w - 16} height={w * 0.3} rx={w * 0.15} fill="rgba(255,255,255,0.3)" />
      <path d={[...Array(10)].map((_, i) => { const r = (i % 2 ? 0.13 : 0.3) * w, an = -Math.PI / 2 + i * Math.PI / 5; return `${i ? 'L' : 'M'} ${(r * Math.cos(an)).toFixed(1)} ${(r * Math.sin(an)).toFixed(1)}`; }).join(' ') + ' Z'} fill={INK} opacity={0.85} />
    </g>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const B = T;
  // ---- tear 1 (hook) and its return
  const tear1 = ez(span(t, B.tearA, B.tearA + 0.9)) * (1 - eio(span(t, B.trick - 0.2, B.trick + 0.5)));
  // ---- tear 2 (missing) and rebuild
  const tear2 = ez(span(t, B.missing, B.missing + 0.8)) * (1 - eio(span(t, B.rebuild + 1.2, B.rebuild + 1.7)));
  const rebuild = span(t, B.rebuild - 0.1, B.rebuild + 1.4);
  // ---- l05 damage cycle
  const tearT = ez(span(t, B.torn - 0.15, B.torn + 0.35)) * (1 - ez(span(t, B.smudged - 0.25, B.smudged)));
  const smudgeO = ez(span(t, B.smudged - 0.05, B.smudged + 0.25)) * (1 - ez(span(t, B.logo - 0.3, B.logo - 0.05)));
  const logoO = span(t, B.logo - 0.05, B.logo + 0.1) * (1 - ez(span(t, B.catchA - 0.35, B.catchA)));
  const logoDrop = 1 - ez(span(t, B.logo - 0.05, B.logo + 0.3));
  // ---- corner fail
  const cornerOff = ez(span(t, B.catchA + 0.15, B.catchA + 0.65)) * (1 - eio(span(t, B.three - 0.1, B.three + 0.4)));
  const failO = span(t, B.catchA + 0.55, B.catchA + 0.7) * (1 - span(t, B.three - 0.15, B.three + 0.05));
  // ---- finders
  const finder = ez(span(t, B.three, B.three + 0.5));
  // ---- rotation (l07): 30°, then upside down, back upright on "keep"
  const rot = kf(t, [[B.where - 0.2, 0], [B.where + 0.8, 20], [B.up - 0.6, 20], [B.up + 0.4, 180], [B.keep - 0.3, 180], [B.keep + 0.6, 360]]);
  const tri = ez(span(t, B.where - 0.1, B.where + 0.5)) * (1 - ez(span(t, B.beating + 0.2, B.beating + 0.8)));
  // ---- beating (l08)
  const biteO = span(t, B.rest, B.rest + 0.2), smO = ez(span(t, B.take, B.take + 0.25)), stO = span(t, B.beating - 0.15, B.beating);
  const stDrop = 1 - ez(span(t, B.beating - 0.15, B.beating + 0.15));
  // ---- x-ray (l02-l04)
  const xray = eio(span(t, B.squares - 0.2, B.squares + 0.4)) * (1 - eio(span(t, B.level + 0.1, B.level + 0.7)));
  const gold = ez(span(t, B.message - 0.1, B.message + 0.3));
  const lift = xray * (0.6 + 0.4 * pulse(t, B.squares, 1.2));
  const shimmer = t > B.backup - 0.1 && t < B.missing ? (t - B.backup) / 1.6 : 0;
  const look: CodeLook = {xray, lift, wave: t * 4, gold, finder: Math.max(finder * (1 - span(t, B.end - 0.5, B.end)), 0), grey: failO, shimmer};
  // ---- what's torn right now (one tear shape at a time)
  const tearK = Math.max(tear1, tear2, tearT);
  const tornName = cornerOff > 0 ? 'corner' : tearK > 0 ? 'tear' : '';
  const tornK = cornerOff > 0 ? cornerOff : tearK;
  const bite = biteO > 0 && t > B.rest ? 'bite' : '';
  // ---- bracket lock moments
  const locks = [B.still, B.rebuild + 1.2, B.torn + 0.45, B.smudged + 0.35, B.logo + 0.35, B.where + 0.9, B.up + 0.5, B.beating + 0.35];
  const lastLock = Math.max(-99, ...locks.filter((l) => l <= t));
  const nextBreak = [B.tearA, B.trick, B.missing, B.torn - 0.15, B.smudged - 0.25, B.logo - 0.3, B.catchA + 0.15, B.where - 0.2, B.up - 0.6, B.rest].filter((x) => x > lastLock && x <= t);
  const lock = lastLock > 0 && nextBreak.length === 0 && failO <= 0 ? ez(span(t, lastLock, lastLock + 0.25)) : 0;
  const readOk = lock * (xray > 0.5 ? 0 : 1) * (t > B.level && t < B.torn ? 0 : 1);
  const bracketO = 1 - xray * 0.85;
  // ---- camera: never parks
  const camS = kf(t, [[0, 1.06], [B.tearA, 1.0], [B.squares, 1.08], [B.missing, 1.04], [B.level, 0.97], [B.catchA, 1.02], [B.where, 0.9], [B.keep, 1.0], [B.total, 1.04]]);
  const camY = kf(t, [[0, 0], [B.level, 0], [B.level + 0.6, -30], [B.catchA, -30], [B.catchA + 0.5, 0]]);
  const drift = Math.sin(t * 0.7) * 1.2;
  const pieceTo = (k: number, dx: number, dy: number, dr: number) => `translate(${dx * k} ${dy * k + 400 * k * k}) rotate(${dr * k} ${CX} ${CY})`;
  const Torn: React.FC = () => (
    <>
      <clipPath id="tornpiece"><path d={path(D[tornName || 'tear'])} /></clipPath>
      <mask id="hole">
        <rect x={0} y={0} width={W} height={1920} fill="white" />
        {tornName && tornK > 0.02 && <path d={path(D[tornName])} fill="black" />}
        {bite && <path d={path(D.bite)} fill="black" />}
      </mask>
    </>
  );
  // gauge (l05)
  const gaugeO = span(t, B.level - 0.1, B.level + 0.3) * (1 - span(t, B.torn - 0.2, B.torn + 0.1));
  const lvl = kf(t, [[B.level, 0], [B.level + 1.2, 3]]);
  const big30 = span(t, B.thirty - 0.1, B.thirty + 0.15) * (1 - span(t, B.torn - 0.2, B.torn + 0.1));
  // labels (l02/l03)
  const lbl1 = span(t, B.message, B.message + 0.25) * (1 - span(t, B.missing - 0.2, B.missing));
  const lbl2 = span(t, B.backup - 0.1, B.backup + 0.2) * (1 - span(t, B.missing - 0.2, B.missing));
  const lblEC = span(t, B.ec - 0.1, B.ec + 0.2) * (1 - span(t, B.missing - 0.2, B.missing));
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 45%, #2a2016 0%, #120e0a 55%, #070605 100%)'}}>
      <svg width={W} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute'}}>
        <defs>
          <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={18} /></filter>
          <filter id="soft"><feGaussianBlur stdDeviation={2.5} /></filter>
          <filter id="inkblur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={2.5} /></filter>
          <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={6} result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
          <linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="rgba(255,255,255,0.28)" /><stop offset="0.35" stopColor="rgba(255,255,255,0.05)" /><stop offset="0.36" stopColor="rgba(255,255,255,0)" /><stop offset="1" stopColor="rgba(0,0,0,0.12)" /></linearGradient>
          <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2b241c" /><stop offset="1" stopColor="#15110d" /></linearGradient>
          <linearGradient id="logo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFE3A3" /><stop offset="0.5" stopColor={GOLD} /><stop offset="1" stopColor="#C77A1E" /></linearGradient>
          <Torn />
          <clipPath id="cardclip"><rect x={X0 - 2 * M} y={Y0 - 2 * M} width={(N + 4) * M} height={(N + 4) * M} rx={34} /></clipPath>
        </defs>
        <g transform={`translate(0 ${-camY * 0.2})`}><Stage t={t} /></g>
        <g transform={`translate(${CX} ${CY + camY}) scale(${camS}) rotate(${drift}) translate(${-CX} ${-CY})`}>
          {/* contact shadow */}
          <ellipse cx={CX} cy={CY + 470} rx={380} ry={36} fill="rgba(0,0,0,0.55)" filter="url(#blur)" />
          <g transform={`rotate(${rot} ${CX} ${CY})`}>
            <g mask="url(#hole)">
              <Code t={t} look={look} />
              <Damage name="smudge" o={smudgeO} kind="ink" />
              <Damage name="logo" o={logoO} drop={logoDrop} kind="logo" />
              <Damage name="smudge2" o={smO} kind="ink" />
              <Damage name="sticker" o={stO} drop={stDrop} kind="logo" />
            </g>
            {/* torn edge fibres on the code */}
            {tornName && tornK > 0.05 && <path d={path(D[tornName])} fill="none" stroke="rgba(255,248,235,0.95)" strokeWidth={8} clipPath="url(#cardclip)" opacity={1 - xray * 0.6} />}
            {bite && <path d={path(D.bite)} fill="none" stroke="rgba(255,248,235,0.95)" strokeWidth={8} clipPath="url(#cardclip)" />}
            {/* the torn piece flies off */}
            {tornName && tornK > 0.02 && tornK < 0.995 && (
              <g transform={tornName === 'corner' ? pieceTo(tornK, -160, -120, -25) : pieceTo(tornK, 260, -60, 28)} opacity={1 - tornK * tornK}>
                <g clipPath="url(#tornpiece)"><Code t={t} look={look} /></g>
              </g>
            )}
            {/* missing bytes: dashed ghosts, then amber threads from the backup refill them */}
            {tear2 > 0.5 && TORN_CW.map((k, i) => {
              const at = i / TORN_CW.length, fill = ez(span(rebuild, at * 0.7, at * 0.7 + 0.3));
              const from = CW_CENTRE[Math.min(43, 16 + ((k * 7) % 28))], to = CW_CENTRE[k];
              const [ax, ay] = px(from), [bx, by] = px(to), th = span(rebuild, at * 0.7 - 0.15, at * 0.7 + 0.1);
              return <g key={k}>
                {th > 0 && fill < 1 && <path d={`M ${ax} ${ay} Q ${(ax + bx) / 2} ${Math.min(ay, by) - 120} ${lerp(ax, bx, th)} ${lerp(ay, by, th)}`} stroke={GOLD} strokeWidth={4} fill="none" opacity={0.85} filter="url(#glow)" />}
                {TORN.filter((m) => m.k === k).map((m) => DARK[m.r][m.c] ? <rect key={`${m.r}-${m.c}`} x={X0 + m.c * M + 3} y={Y0 + m.r * M + 3} width={M - 6} height={M - 6} rx={6}
                  fill={fill > 0 ? GOLD : 'none'} fillOpacity={fill} stroke={GOLD} strokeOpacity={0.6 * tear2} strokeDasharray={fill > 0 ? undefined : '5 4'} strokeWidth={2} /> : null)}
              </g>;
            })}
            {/* l07: the camera finds the three corner squares; their triangle points up the code */}
            {tri > 0 && (() => {
              const [a, b, c] = FINDERS.map((f) => px(f));
              return <g opacity={tri}>
                {FINDERS.map((f, i) => { const [x, y] = px(f), pr = span(t, B.where + i * 0.12, B.where + i * 0.12 + 0.7);
                  return pr > 0 && pr < 1 ? <circle key={i} cx={x} cy={y} r={60 + 140 * pr} fill="none" stroke={GOLD} strokeWidth={5} opacity={1 - pr} /> : null; })}
                <path d={`M ${a[0]} ${a[1]} L ${b[0]} ${b[1]} M ${a[0]} ${a[1]} L ${c[0]} ${c[1]}`} stroke={GOLD} strokeWidth={7} strokeLinecap="round" fill="none" filter="url(#glow)" />
                <path d={`M ${b[0]} ${b[1]} L ${c[0]} ${c[1]}`} stroke={GOLD} strokeWidth={4} strokeDasharray="14 12" fill="none" opacity={0.7} />
                <g transform={`translate(${(a[0] + b[0]) / 2} ${Y0 - 2 * M - 46})`}>
                  <path d="M -26 14 L 0 -16 L 26 14" stroke={HOT} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
                  <text x={0} y={-30} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={40} fill={HOT}>UP</text>
                </g>
              </g>;
            })()}
          </g>
          <Bracket t={t} lock={lock} fail={failO} o={bracketO} />
        </g>
        {/* labels under the code */}
        {lbl1 > 0 && <g opacity={lbl1}><rect x={CX - 250} y={1386} width={40} height={40} rx={9} fill={GOLD} /><text x={CX + 25} y={1422} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={60} fill={GOLD}>16 data bytes</text></g>}
        {lbl2 > 0 && <g opacity={lbl2}><rect x={CX - 270} y={1458} width={40} height={40} rx={9} fill={SILVER} /><text x={CX + 25} y={1494} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={60} fill={SILVER}>28 backup bytes</text></g>}
        {lblEC > 0 && <text x={CX} y={1555} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={44} fill={SILVER} opacity={lblEC} letterSpacing={3}>= ERROR CORRECTION</text>}
        {gaugeO > 0 && <g opacity={gaugeO} transform="translate(0 0)">
          {['L', 'M', 'Q', 'H'].map((n, i) => {
            const on = lvl >= i - 0.05 ? 1 : 0.45, x = CX - 300 + i * 200;
            return <g key={n} opacity={on}>
              <rect x={x - 80} y={1395} width={160} height={110} rx={22} fill={i === 3 && lvl > 2.9 ? GOLD : 'rgba(255,233,176,0.12)'} stroke={GOLD} strokeWidth={3} />
              <text x={x} y={1446} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={44} fill={i === 3 && lvl > 2.9 ? INK : HOT}>{n}</text>
              <text x={x} y={1488} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={36} fill={i === 3 && lvl > 2.9 ? INK : HOT}>{['7%', '15%', '25%', '30%'][i]}</text>
            </g>;
          })}
        </g>}
        {big30 > 0 && <text x={CX} y={1640} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={110 + 10 * pulse(t, B.thirty, 0.5)} fill={GOLD} opacity={big30} filter="url(#glow)">up to 30%</text>}
        <Readout ok={readOk} fail={failO} t={t} />
      </svg>
      {captions && <Captions t={t} words={words as {w: string; s: number; e: number}[]} lines={T.captions} accent={GOLD} font={SANS} scrim="12,9,6" />}
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
