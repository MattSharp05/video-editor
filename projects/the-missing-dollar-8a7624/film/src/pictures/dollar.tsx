// The missing dollar: the six pictures (one per mechanism beat, plus the hook's desk). Each draws its event from
// the scene's cues (spec.json); the family keeps the headline, labels, camera and timing. Layout: the headline sits
// at y 520-600 (h1 hook: to ~730), so pictures live in y ~760-1420, x 64-930 (right rail clear below y 1100).
import React from 'react';
import {alpha, color, line, motion} from '../brand/tokens';
import {ramp} from '../families/parts';
import type {Picture, PictureProps} from './index';
import {Bill, Bracket, Drift, PILE, PILE_RIGHT, Person, Tag, Till, arc, bump, clamp01, easeIO, lerp, pileXY, pocketOf, slotOf} from './money';

// t is unused here since the world moved to the Backdrop (`world` picture); kept so every picture reads the same.
const Svg: React.FC<{t: number; children: React.ReactNode}> = ({children}) => (
  <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>{children}</svg>
);
const WorldD2: React.FC<PictureProps> = ({t}) => <Drift t={t} />;
export const World: Picture = {d2: WorldD2};

// ───────── 1. hook: the desk. Three $10 bills are already sliding into the hotel till at frame 0; a dashed $1
// outline on the counter (the riddle's gap, never a real bill) pulses on "vanishes".
const DeskD2: React.FC<PictureProps> = ({t, since, anchors}) => {
  const counterY = 1200, till = {x: 520, y: 1050, w: 330, h: 300};
  const slot = slotOf(till.x, till.y, till.h);
  const friends = [190, 340, 490];
  const us = friends.map((_, i) => clamp01((t + 0.3) / (1.4 + 0.5 * i))); // all three in flight at once, landing 1.1 / 1.6 / 2.1 s
  const landed = us.filter((u) => u >= 1).length;
  const kv = since(anchors.vanish), kr = since(anchors.react);
  const lit = ramp(kv, motion.fast);
  const pulse = bump(kv, 16);
  const breathe = kv > 16 ? Math.sin((kv - 16) / 9) * 0.03 : 0;
  return (
    <Svg t={t}>
      <g className="qa-graphic">
        <rect x={70} y={counterY} width={870} height={56} rx={line.rule * 3} fill={color.surface} stroke={color.edge} strokeWidth={line.rule} />
        {/* the desk bell */}
        <path d={`M 150 ${counterY} A 40 40 0 0 1 230 ${counterY} Z`} fill={color.muted} />
        <circle cx={190} cy={counterY - 46} r={7} fill={color.muted} />
      </g>
      <Till {...till} display={`$${landed * 10}`} lit={landed === 3 ? 1 - ramp(since(undefined) - 60, motion.slow) : 0} />
      {friends.map((fx, i) => <Person key={i} x={fx + (i % 2 ? -1 : 1) * 34 * bump(kr - i * 3, 30)} y={1330 - 20 * bump(kr - i * 3, 30)} s={0.8} />)}
      {friends.map((fx, i) => {
        const u = us[i];
        if (u >= 1) return null;
        const e = easeIO(u);
        const p = arc(fx + 20, 1250, slot.x, slot.y, 160, e);
        const s = lerp(1, 0.5, clamp01((e - 0.75) / 0.25));
        const o = 1 - clamp01((e - 0.85) / 0.15);
        return <Bill key={i} x={p.x} y={p.y} w={180} h={88} value="$10" rot={lerp(-12 + i * 8, 0, e)} s={s} o={o} />;
      })}
      <Bill x={800} y={counterY - 46} w={150} h={74} rot={-7} value="$1" mode="missing" s={1 + 0.16 * pulse + breathe} />
      {lit > 0 && (
        <g opacity={lit * (1 - 0.6 * clamp01((kv - 20) / 20))}>
          <rect x={800 - 75 - 14} y={counterY - 46 - 37 - 14} width={150 + 28} height={74 + 28} rx={16} fill="none" stroke={alpha(color.signal, 0.8)}
            strokeWidth={line.rule} strokeDasharray="14 10" transform={`rotate(-7 800 ${counterY - 46})`} className="qa-graphic" />
        </g>
      )}
    </Svg>
  );
};

// ───────── 3. the bellhop: five returned $1 bills on his tray; two slide into his pocket on "keeps", three hop one
// each to the friends on "gives".
const BELL = {x: 270, y: 960, s: 1.2};
const FR3 = [540, 690, 840];
const BellhopD2: React.FC<PictureProps> = ({t, since, anchors}) => {
  const kk = since(anchors.keep), kg = since(anchors.give);
  const pocket = pocketOf(BELL.x, BELL.y, BELL.s);
  const tray = {x: 470, y: 1075};
  const pocketGlow = Math.max(bump(kk - 14, 20), bump(kk - 19, 20));
  return (
    <Svg t={t}>
      <Person x={BELL.x} y={BELL.y - 34 * bump(kk, 22)} s={BELL.s} bellhop pocketGlow={pocketGlow} />
      <g className="qa-graphic">
        <rect x={tray.x - 120} y={tray.y} width={240} height={line.connector * 2} rx={line.connector} fill={color.paper} />
        <path d={`M ${BELL.x + 70} ${BELL.y + 120} Q ${tray.x - 140} ${tray.y + 40} ${tray.x - 110} ${tray.y + 8}`} stroke={color.surface} strokeWidth={line.connector * 4} fill="none" strokeLinecap="round" />
      </g>
      {FR3.map((fx, i) => <Person key={i} x={fx} y={1150 - 40 * bump(kg + 4 - i * 2 - 22, 16)} s={0.75} />)}
      {[0, 1, 2, 3, 4].map((i) => {
        const home = {x: tray.x - 80 + i * 40, y: tray.y - 34 - i * 6 + Math.sin(t * 3 + i) * 3};
        const rot0 = -12 + i * 6;
        if (i < 2) {
          const u = easeIO(ramp(kk - i * 5, 18));
          const p = arc(home.x, home.y, pocket.x, pocket.y, 80, u);
          return <Bill key={i} x={p.x} y={p.y} w={120} h={60} role="signal" value="$1" rot={lerp(rot0, 70, u)} s={lerp(1, 0.4, u)} o={1 - clamp01((u - 0.85) / 0.15)} />;
        }
        const j = i - 2, u = easeIO(ramp(kg + 4 - j * 2, 26));
        const dest = {x: FR3[j], y: 1235};
        const p = arc(home.x, home.y, dest.x, dest.y, 150, u);
        return <Bill key={i} x={p.x} y={p.y} w={120} h={60} role="signal" value="$1" rot={lerp(rot0, -4 + j * 4, u)} s={lerp(1, 0.9, u)} />;
      })}
    </Svg>
  );
};

// ───────── 4. the riddle's sum: three rows of nine $1 bills, each tagged "paid $9"; on "27" they close into the
// $27 pile; on "Plus" the bellhop's two bills slide in beside it; the total counts 27 -> 29 and stops, one dashed
// outline short of 30.
const ROW_OPEN = 84, ROW_SHUT = 46, PILE_TOP = 800;
const pileRowStep = (kPaid: number) => lerp(ROW_OPEN, ROW_SHUT, easeIO(ramp(kPaid - 10, 20)));
const WrongSumD2: React.FC<PictureProps> = ({t, since, anchors, fps}) => {
  const kp = since(anchors.paid), kplus = since(anchors.plus), kt = since(anchors.total);
  const step = pileRowStep(kplus - 6);  // the rows stay apart, each tagged "paid $9", until "Plus"
  const tagO = 1 - ramp(kplus, motion.fast);
  const pileO = ramp(kp, motion.base);
  const twoU = easeIO(ramp(kplus, 22));
  const count = 27 + Math.round(2 * ramp(kplus + 6, 24));
  const totalO = ramp(kp - 18, motion.base);
  const red = ramp(kt, motion.fast);
  const twoX = PILE_RIGHT + 110;
  return (
    <Svg t={t}>
      {Array.from({length: 27}, (_, i) => {
        const r = Math.floor(i / PILE.cols);
        const p = pileXY(i, PILE_TOP, step);
        const pin = ramp(Math.round(t * fps) - r * 4 - (i % PILE.cols), motion.fast);
        return <Bill key={i} x={p.x} y={p.y + (1 - pin) * 20} w={PILE.w} h={PILE.h} o={pin} />;
      })}
      {[0, 1, 2].map((r) => <Tag key={r} x={PILE_RIGHT + 22} y={PILE_TOP + r * step} text="paid $9" anchor="start" face="body" o={tagO} />)}
      <Tag x={(PILE.x0 + PILE_RIGHT) / 2} y={PILE_TOP + 2 * step + 72} text="$27 paid" role="second" size="body" o={pileO} s={1 + 0.1 * bump(kp, 14)} />
      <Tag x={PILE_RIGHT + 50} y={PILE_TOP + ROW_SHUT} text="+" size="h1" o={ramp(kplus, motion.fast)} />
      {[0, 1].map((j) => (
        <Bill key={j} x={lerp(1160, twoX, twoU)} y={PILE_TOP + 20 + j * ROW_SHUT} w={PILE.w} h={PILE.h} role="signal" />
      ))}
      <Tag x={twoX} y={PILE_TOP + 2 * ROW_SHUT + 72} text="$2" role="signal" size="body" o={ramp(kplus - 14, motion.base)} />
      <g opacity={totalO}>
        <Tag x={150} y={1200} text="=" role="muted" size="h1" />
        <Tag x={410} y={1200} text={`$${count}`} role={red > 0.5 ? 'problem' : 'paper'} size="hero" s={1 + 0.08 * bump(kt, 14)} />
      </g>
      <Bill x={720} y={1200} w={150} h={74} rot={-7} value="$1" mode="missing" o={ramp(kt - 4, motion.base)} s={1 + 0.12 * bump(kt - 4, 16)} />
    </Svg>
  );
};

// ───────── 6. follow the $27: the pile lifts on "Follow"; 25 bills fly into the hotel till on "25"; the last two
// turn amber and fly into the bellhop's pocket on "2 are"; a $27 bracket draws over both.
const TILL6 = {x: 270, y: 1180, w: 300, h: 260};
const BELL6 = {x: 700, y: 1125, s: 1};
const FollowD2: React.FC<PictureProps> = ({t, since, anchors}) => {
  const kl = since(anchors.lift), kt = since(anchors.till), kb = since(anchors.bell);
  const lift = easeIO(ramp(kl, motion.base));
  const slot = slotOf(TILL6.x, TILL6.y, TILL6.h);
  const pocket = pocketOf(BELL6.x, BELL6.y, BELL6.s);
  const inTill = Array.from({length: 25}, (_, i) => ramp(kt - i * 1.2, 18)).filter((u) => u >= 1).length;
  const bracket = ramp(kb - 26, motion.slow);
  const pocketGlow = bump(kb - 18, 24);
  const glowPile = lift * (1 - ramp(kt, motion.fast));
  return (
    <Svg t={t}>
      <Till {...TILL6} display={`$${inTill}`} lit={inTill > 0 ? 1 - ramp(kb, motion.base) : 0} />
      <Person x={BELL6.x} y={BELL6.y} s={BELL6.s} bellhop pocketGlow={pocketGlow} />
      {glowPile > 0 && (
        <rect x={PILE.x0 - 18} y={PILE_TOP - 17 - 18 - 16 * lift} width={PILE_RIGHT - PILE.x0 + 36} height={2 * ROW_SHUT + 34 + 36} rx={16}
          fill="none" stroke={alpha(color.signal, 0.9 * glowPile)} strokeWidth={line.rule} className="qa-graphic" />
      )}
      {Array.from({length: 27}, (_, i) => {
        const wave = 34 * bump(kl - (i % PILE.cols) * 2 - Math.floor(i / PILE.cols), 16);
        const p0 = pileXY(i, PILE_TOP - 16 * lift - wave, ROW_SHUT);
        const toBell = i >= 25;
        const k = toBell ? kb - (i - 25) * 5 : kt - i * 1.2;
        const u = easeIO(ramp(k, 18));
        const dest = toBell ? pocket : slot;
        const p = arc(p0.x, p0.y, dest.x, dest.y, toBell ? 60 : 90, u);
        const amber = toBell && kb >= 0;
        return <Bill key={i} x={p.x} y={p.y} w={PILE.w} h={PILE.h} role={amber ? 'signal' : 'second'} s={lerp(1, 0.55, u)}
          o={1 - clamp01((u - 0.85) / 0.15)} glow={amber ? 1 - u : 0} />;
      })}
      <Bracket x1={TILL6.x - TILL6.w / 2} x2={BELL6.x + 70} y={1000} u={bracket} />
      <Tag x={(TILL6.x - TILL6.w / 2 + BELL6.x + 70) / 2} y={955} text="$27" size="h2" o={bracket} />
      <Tag x={pocket.x + 64} y={pocket.y - 4} text="$2" role="signal" size="body" anchor="start" o={ramp(kb - 20, motion.base)} />
    </Svg>
  );
};

// ───────── 7. counted twice: top, where the $27 is ($25 in the till, the bellhop's two bills); bottom, the riddle's
// sum $27 + two bills = $29. On "already" the two bills inside the $27 glow; on "Adding" the sum's two bills turn into
// ghost copies linked to the originals by dotted lines; on "twice" the ghosts fade and the $29 dims.
const GRID = {x0: 120, y0: 790, cols: 5};
const ORIG = [{x: 620, y: 850}, {x: 620, y: 910}];
const GHOST = [{x: 470, y: 1205}, {x: 470, y: 1263}];
const GB = {w: 96, h: 48}; // the sum's two bills, drawn larger so the ghost edge reads
const GhostD2: React.FC<PictureProps> = ({t, since, anchors}) => {
  const ki = since(anchors.inside), kl = since(anchors.link), kw = since(anchors.twice), k27 = since(anchors.in27);
  const glow = ramp(ki, motion.fast) * (1 - 0.5 * ramp(kw, motion.base));
  const ghost = ramp(kl, motion.fast);
  const links = ramp(kl - 4, motion.slow);
  const gone = ramp(kw, motion.slow);
  const gridRight = GRID.x0 + GRID.cols * (PILE.w + PILE.gap) - PILE.gap;
  return (
    <Svg t={t}>
      {Array.from({length: 25}, (_, i) => {
        const c = i % GRID.cols, r = Math.floor(i / GRID.cols);
        return <Bill key={i} x={GRID.x0 + PILE.w / 2 + c * (PILE.w + PILE.gap)} y={GRID.y0 + r * ROW_SHUT - 30 * bump(k27 - c * 3 - r, 16)} w={PILE.w} h={PILE.h} o={1 - 0.45 * glow} />;
      })}
      {ORIG.map((p, j) => <Bill key={j} x={p.x + 14 * bump(kl - 2, 20)} y={p.y - 30 * bump(k27 - 16 - j, 16)} w={PILE.w} h={PILE.h} role="signal" glow={glow} s={1 + 0.1 * bump(ki - j * 4, 14) + 0.12 * bump(kl - 2, 20)} />)}
      <Bracket x1={GRID.x0} x2={ORIG[0].x + PILE.w / 2} y={742} u={1} />
      <Tag x={(GRID.x0 + ORIG[0].x + PILE.w / 2) / 2} y={700} text="$27" size="h2" />
      <Tag x={(GRID.x0 + gridRight) / 2} y={GRID.y0 + 4 * ROW_SHUT + 62} text="$25 till" role="second" size="label" />
      <Tag x={ORIG[0].x} y={GRID.y0 + 4 * ROW_SHUT + 62} text="$2" role="signal" size="label" />
      <g className="qa-graphic" opacity={1 - 0.5 * gone}>
        <rect x={100} y={1184} width={220} height={100} rx={line.rule * 3} fill={alpha(color.second, 0.9)} />
      </g>
      <Tag x={210} y={1234} text="$27" role="ink" size="h2" o={1 - 0.5 * gone} />
      <Tag x={370} y={1234} text="+" size="h1" o={1 - gone} />
      {GHOST.map((g, j) => {
        const o = ORIG[j];
        const ex = lerp(g.x, o.x, links), ey = lerp(g.y - GB.h / 2, o.y + PILE.h / 2, links);
        return (
          <g key={j} opacity={1 - gone}>
            {links > 0 && <line x1={g.x + 8 * j} y1={g.y - GB.h / 2} x2={ex + 8 * j} y2={ey} stroke={color.signal} strokeWidth={line.rule}
              strokeDasharray="2 12" strokeLinecap="round" className="qa-graphic" />}
            <Bill x={g.x} y={g.y - 26 * bump(kl, 20)} w={GB.w} h={GB.h} role="signal" mode={ghost > 0.5 ? 'ghost' : 'real'} s={1 + 0.12 * bump(kl, 20)} />
          </g>
        );
      })}
      <Tag x={575} y={1234} text="=" role="muted" size="h1" />
      <Tag x={750} y={1234} text="$29" role={gone > 0.5 ? 'muted' : 'problem'} size="hero" o={1 - 0.4 * gone} />
      {gone > 0 && <line x1={655} y1={1234} x2={lerp(655, 850, gone)} y2={1234} stroke={color.problem} strokeWidth={line.connector} strokeLinecap="round" className="qa-graphic" />}
    </Svg>
  );
};

// ───────── 8. where all of it is: the friends hold the three returned bills; they fly up into the row beside $25
// and $2; the total counts 25 -> 27 -> 30 on the words; on "30" the dashed outline and the $29 tag dissolve (they
// never were money: nothing fills them).
const ROW8 = 820;
const CHIP = {a: {x: 200, w: 210}, b: {x: 470, w: 150}, c: {x: 700, w: 150}};
const FR8 = [250, 450, 650];
const TotalD2: React.FC<PictureProps> = ({t, since, anchors}) => {
  const kback = since(anchors.back);
  const kf = since(anchors.friends), ka = since(anchors.a25), k2 = since(anchors.a2), k3 = since(anchors.a3), k30 = since(anchors.a30);
  const total = ka < 0 ? null : 25 + (k2 >= 0 ? Math.round(2 * ramp(k2, motion.fast)) : 0) + (k3 >= 0 ? Math.round(3 * ramp(k3 + 4, motion.base)) : 0);
  const fly = (j: number) => easeIO(ramp(ka - j * 4, 22));
  const cIn = ramp(ka + 14, motion.fast);
  const dissolve = ramp(k30, motion.slow);
  const hl = (k: number) => bump(k, 18);
  const friendsGlow = ramp(kf, motion.fast) * (1 - ramp(ka, motion.fast));
  return (
    <Svg t={t}>
      {/* the row: $25 in the till, $2 with the bellhop, then the friends' $3 */}
      <Bill x={CHIP.a.x} y={ROW8} w={CHIP.a.w} h={100} value="$25" s={1 + 0.1 * hl(ka)} glow={hl(ka)} />
      <Tag x={(CHIP.a.x + CHIP.a.w / 2 + CHIP.b.x - CHIP.b.w / 2) / 2} y={ROW8} text="+" size="h1" />
      <Bill x={CHIP.b.x} y={ROW8} w={CHIP.b.w} h={100} role="signal" value="$2" s={1 + 0.1 * hl(k2)} glow={hl(k2)} />
      <Tag x={(CHIP.b.x + CHIP.b.w / 2 + CHIP.c.x - CHIP.c.w / 2) / 2} y={ROW8} text="+" size="h1" o={cIn} />
      <Bill x={CHIP.c.x} y={ROW8} w={CHIP.c.w} h={100} role="signal" value="$3" o={cIn} s={1 + 0.1 * hl(k3)} glow={hl(k3)} />
      {/* the total, and the riddle's leftovers beside it */}
      <Tag x={150} y={1010} text="=" role="muted" size="h1" />
      {total !== null && <Tag x={330} y={1010} text={`$${total}`} role={k30 >= 0 ? 'signal' : 'paper'} size="hero" s={1 + 0.1 * bump(k30, 16)} />}
      <g opacity={1 - dissolve} transform={`translate(${lerp(0, -10, dissolve)} ${lerp(0, -30, dissolve)})`}>
        <Bill x={590} y={1010} w={140} h={70} rot={-7} value="$1" mode="missing" s={1 + 0.3 * dissolve} />
        <Tag x={770} y={1010} text="$29" role="problem" size="h2" s={1 + 0.3 * dissolve} />
        {dissolve > 0 && Array.from({length: 10}, (_, i) => {
          const a = (i / 10) * Math.PI * 2, r = 60 + 120 * dissolve;
          return <rect key={i} x={700 + Math.cos(a) * r * 1.3} y={1010 + Math.sin(a) * r * 0.6} width={18} height={line.rule} rx={2}
            fill={color.muted} transform={`rotate(${(a * 180) / Math.PI} ${700 + Math.cos(a) * r * 1.3} ${1010 + Math.sin(a) * r * 0.6})`} />;
        })}
      </g>
      {FR8.map((fx, j) => <Person key={j} x={fx} y={1215} s={0.75} />)}
      {FR8.map((fx, j) => {
        const u = fly(j);
        const p = arc(fx, 1300 - 46 * bump(kback - j * 2, 22), CHIP.c.x, ROW8, 120, u);
        return <Bill key={j} x={p.x} y={p.y} w={110} h={56} role="signal" value="$1" s={lerp(1, 0.6, u)} o={1 - clamp01((u - 0.8) / 0.2)}
          glow={friendsGlow} />;
      })}
    </Svg>
  );
};

// ───────── 9. payoff: every dollar where it sits (till $25, the bellhop's $2, the friends' $1 each) lights up together
// on "vanished"; on "never" the riddle's $29 tag shatters and falls out of the picture; on "real" the true total,
// $30, lands where it was.
const TILL9 = {x: 260, y: 880, w: 290, h: 250};
const BELL9 = {x: 720, y: 830, s: 0.95};
const FR9 = [300, 520, 740];
const SHARDS = Array.from({length: 7}, (_, i) => ({dx: (i - 3) * 34, vx: (i - 3) * 2.2 + (i % 2 ? 1.5 : -1.5), spin: (i % 2 ? 1 : -1) * (6 + i * 2)}));
const PayoffD2: React.FC<PictureProps> = ({since, anchors}) => {
  const kl = since(anchors.lit), kn = since(anchors.never), kr = since(anchors.real);
  const lit = ramp(kl, motion.fast), b = bump(kl, 26);
  const pocket = pocketOf(BELL9.x, BELL9.y, BELL9.s);
  const tagY = 1075;
  return (
    <Svg t={0}>
      <Till {...TILL9} display="$25" lit={lit} />
      <g transform={`translate(0 ${-18 * b})`}><Person x={BELL9.x} y={BELL9.y} s={BELL9.s} bellhop pocketGlow={Math.max(b, 0.4 * lit)} /></g>
      <Tag x={pocket.x + 60} y={pocket.y - 18 * b} text="$2" role="signal" size="body" anchor="start" o={0.5 + 0.5 * lit} />
      {FR9.map((fx, j) => <Person key={j} x={fx} y={1250} s={0.7} />)}
      {FR9.map((fx, j) => (
        <Bill key={j} x={fx} y={1318 - 40 * bump(kl - j * 3, 24)} w={110} h={56} role="signal" value="$1" glow={b} s={1 + 0.1 * b} />
      ))}
      {kn < 0 ? (
        <Tag x={540} y={tagY} text="$29" role="problem" size="h1" s={1 + 0.06 * Math.sin(Math.max(0, kl) / 6) * lit} />
      ) : (
        SHARDS.map((sh, i) => {
          const f = kn;
          const x = 540 + sh.dx + sh.vx * f, y = tagY + 0.9 * f * f * 0.5 + (i % 3) * 4;
          return (
            <g key={i} opacity={1 - clamp01((f - 24) / 18)} transform={`translate(${x} ${y}) rotate(${sh.spin * f * 0.5})`}>
              <rect x={-16} y={-22} width={32} height={44} rx={4} fill={color.problem} className="qa-graphic" />
            </g>
          );
        })
      )}
      {kr >= 0 && <Tag x={540} y={tagY} text="$30" role="signal" size="hero" s={0.7 + 0.3 * ramp(kr, motion.base) + 0.06 * bump(kr, 16)} o={ramp(kr, motion.fast)} />}
    </Svg>
  );
};

export const Payoff: Picture = {d2: PayoffD2};
export const Desk: Picture = {d2: DeskD2};
export const Bellhop: Picture = {d2: BellhopD2};
export const WrongSum: Picture = {d2: WrongSumD2};
export const Follow: Picture = {d2: FollowD2};
export const Ghost: Picture = {d2: GhostD2};
export const Total: Picture = {d2: TotalD2};
