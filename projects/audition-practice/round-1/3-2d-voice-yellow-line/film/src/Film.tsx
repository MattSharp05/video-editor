// "You're the yellow line": one lamp-lit page. Every time comes from timeline.json (vo/assemble.py), so a new voice re-times the film.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, Easing, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {Cta} from './Cta';
import T from './timeline.json';

const INK = '#10204F', BLUE = '#1F45C4', YEL = '#FFE14A', PALE = '#FFF3AE', RED = '#FF8A7A', SOFT = '#DBE4FF';
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all(([['A', '600', 'archivo-latin-600-normal'], ['A', '800', 'archivo-latin-800-normal'], ['C', '700', 'courier-prime-latin-700-normal']] as const).map(([f, weight, n]) =>
    new FontFace(f, `url(${staticFile(`fonts/${n}.woff2`)})`, {weight}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));
}
const io = Easing.bezier(0.65, 0, 0.2, 1), out = Easing.bezier(0.16, 1, 0.3, 1), lin = Easing.linear;
const p = (t: number, a: number, d: number, e = io) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const mix = (a: number, b: number, k: number) => a + (b - a) * k;

const CUT = T.cut.at - 0.04, BACK = T.again.at + 0.15, LOGO = T.name.at - 0.35;
/** The knock: a short, damped shake of the page and the lamp when the reader cuts in. */
const jolt = (t: number, f = 26, k = 5) => (t < CUT ? 0 : Math.exp(-(t - CUT) * k) * Math.sin((t - CUT) * f));

const World: React.FC<{t: number}> = ({t}) => {
  const swing = 3.2 * Math.sin(t * 1.25) + 15 * jolt(t, 5.5, 0.9), on = Math.min(1, 0.75 + 0.25 * p(t, 0, 0.5)) - 0.45 * p(t, CUT, 0.12) + 0.45 * p(t, BACK, 0.5);
  return <AbsoluteFill style={{background: 'radial-gradient(1200px 1300px at 50% 30%, #243f96, #15265f 55%, #0d1a43)'}}>
    {Array.from({length: 20}, (_, i) => {
      const near = i >= 8, r = (k: string) => random(`pg${i}${k}`), H = near ? 190 : 320, sp = near ? 120 : 26 + r('s') * 30;
      const y = (((near ? (i - 8) / 12 : i / 8 + r('y') * 0.1) * 2600 + t * sp) % 2600) - 400, sway = Math.sin(t * (0.9 + r('q')) + i * 2);
      const mid = y + H / 2, low = mix(530, 1520, p(t, LOGO, 0.8)), clear = Math.min(1, Math.max(0, mid < 130 ? (130 - mid) / 80 : 0, (mid - low) / 110));
      return <div key={i} style={{position: 'absolute', left: ((i * 0.382 + r('x') * 0.1) % 1) * 1230 - 120 + sway * (near ? 58 : 20), top: y, width: H * 0.74, height: H, opacity: near ? 0.5 * clear : 0.2,
        background: `repeating-linear-gradient(#8fabff 0 6px, transparent 6px ${near ? 22 : 34}px) 50% 50%/70% 76% no-repeat, #3654ad`, filter: near ? 'none' : 'blur(5px)', transform: `rotate(${r('r') * 60 - 30 + sway * (near ? 20 : 8)}deg)`}} />;
    })}
    {/* the lamp and its light */}
    <div style={{position: 'absolute', left: 540, top: -260, width: 0, height: 0, transform: `rotate(${swing}deg)`, transformOrigin: '0 0'}}>
      <div style={{position: 'absolute', left: -900, top: 420, width: 1800, height: 1750, clipPath: 'polygon(45% 0, 55% 0, 100% 100%, 0 100%)', background: 'linear-gradient(#fff4dd66, #ffe9c622 55%, transparent)', opacity: on}} />
      <div style={{position: 'absolute', left: -4, top: 0, width: 8, height: 330, background: '#0a1433'}} />
      <div style={{position: 'absolute', left: -105, top: 322, width: 210, height: 100, borderRadius: '105px 105px 8px 8px', background: 'linear-gradient(100deg,#7d97ea,#2f4fb4 45%,#182f7d)'}} />
      <div style={{position: 'absolute', left: -78, top: 416, width: 156, height: 14, borderRadius: 9, background: '#fff6e2', opacity: 0.35 + 0.65 * on}} />
    </div>
    {Array.from({length: 26}, (_, i) => {
      const r = (k: string) => random(`d${i}${k}`);
      return <div key={i} style={{position: 'absolute', left: 120 + r('x') * 840 + 30 * Math.sin(t * 0.6 + i), top: ((r('y') * 1980 - t * (14 + r('s') * 34)) % 1980 + 1980) % 1980, width: 4 + r('w') * 5, height: 4 + r('w') * 5, borderRadius: 9, background: '#fff1d6', opacity: 0.12 + 0.35 * r('o')}} />;
    })}
  </AbsoluteFill>;
};

type Said = {at: number; end: number; text: string; words: number[]};
/** The caption band: what is said, word for word. With a card, the card is big and the words sit under it. */
const Caption: React.FC<{t: number; from: number; to: number; said?: Said; who?: string; card?: React.ReactNode; size?: number}> = ({t, from, to, said, who, card, size = 76}) => {
  if (t < from || t >= to) return null;
  const a = from <= 0 ? 1 : p(t, from, 0.22, out), z = p(t, to - 0.12, 0.12);
  const line = said && <div style={{font: card ? '600 50px/1.15 A' : `800 ${size}px/1.05 A`, color: card ? SOFT : '#fff', marginTop: card ? 16 : 0, textWrap: 'balance'}}>
    {said.text.split(' ').map((w, i) => <span key={i} style={{opacity: t >= said.words[i] - 0.05 ? 1 : 0.5}}>{w} </span>)}</div>;
  return <div style={{position: 'absolute', left: 64, right: 64, top: 236, height: 250, display: 'grid', placeContent: 'center', textAlign: 'center', letterSpacing: '-0.015em', color: '#fff', opacity: a * (1 - z), transform: `translateY(${mix(26, 0, a)}px)`}}>
    {who && <div style={{font: '800 40px/1 A', color: SOFT, marginBottom: 14, letterSpacing: 0}}>{who}</div>}
    {card && <div style={{font: `800 ${size}px/1.02 A`}}>{card}</div>}{line}</div>;
};

const FS = 48, CW = FS * 0.6, PX = 84, PY = 560, IN = 50; // page left, top; text inset. Courier Prime is 0.6 em wide
const Y = {l1: 40, r1: 88, l2: 178, a: 230, pause: 304, b: 392, l3: 482, r2: 530, l4: 620, c1: 672, c2: 738, c3: 804};
const Label: React.FC<{y: number; o: number; children: string}> = ({y, o, children}) => <div style={{position: 'absolute', left: IN, top: y, font: '800 34px/1 A', color: INK, opacity: o}}>{children}</div>;

/** Riley's words: grey until spoken, then dark. */
const Riley: React.FC<{t: number; text: string; takes: Said[]; until: number[]}> = ({t, text, takes, until}) => <>{text.split(' ').map((w, i) => {
  let k = 0; takes.forEach((s, n) => { if (t >= s.words[i] - 0.05 && t < until[n]) k = p(t, s.words[i] - 0.05, 0.14, out); });
  return <span key={i} style={{opacity: mix(0.42, 1, k)}}>{w} </span>;
})}</>;

/** One of your lines on its highlighter: pale while it waits, filling as you say it. */
const Yours: React.FC<{y: number; text: string; t: number; fill: number; sweep: number; hideText?: boolean; o?: number}> = ({y, text, fill, sweep, hideText, o = 1}) => (
  <div style={{position: 'absolute', left: IN - 12, top: y - 4, width: text.length * CW + 24, height: 62, opacity: o}}>
    <div style={{position: 'absolute', inset: 0, background: PALE, clipPath: `inset(0 ${100 - 100 * sweep}% 0 0)`}} />
    <div style={{position: 'absolute', inset: 0, background: YEL, clipPath: `inset(0 ${100 - 100 * fill}% 0 0)`}} />
    {!hideText && <div style={{position: 'absolute', left: 12, top: 5, font: `700 ${FS}px/56px C`, color: INK, whiteSpace: 'pre'}}>{text}</div>}
  </div>
);

const B = "I just couldn't come in.";
export const Film: React.FC<{captions: boolean}> = ({captions}) => {
  const f = useCurrentFrame(), t = f / 30, {you1, you2, you3} = T;
  const intro = (i: number) => p(t, -0.4 + i * 0.32, 0.62, io), glow = 1 - p(t, T.r1.at - 0.35, 0.3); // the first sweep is full yellow, then settles
  const reset = p(t, BACK, 0.4), leave = p(t, LOGO, 0.7), mark = p(t, LOGO, 0.6);
  const span = (s: number[]) => p(t, s[0], s[1] - s[0], lin);
  const fa = t < BACK + 0.4 ? Math.max(intro(0) * glow, span(you1.a) * (1 - reset)) : span(you2.a), fb = t < BACK + 0.4 ? intro(1) * glow : span(you2.b);
  const tail = (i: number) => Math.max(intro(2 + i) * glow, t < you3.a[0] ? 0 : i === 0 ? span(you3.a) : p(t, you3.b[0] + (i - 1) * 1.6, i === 1 ? 1.6 : you3.b[1] - you3.b[0] - 1.6, lin));
  const end = p(t, you3.at, 0.6) * (1 - p(t, T.building.at - 0.2, 0.5)), dim = mix(1, 0.32, end), last = p(t, T.building.at - 0.1, 0.5), shade = mix(1, 0.3, last);
  const slam = p(t, CUT - 0.13, 0.13, Easing.in(Easing.quad)) * (1 - p(t, BACK - 0.05, 0.6)), turned = (t > you1.at && t < CUT) || (t > you2.at && t < you2.end) || (t > you3.at && t < you3.end);
  const pausing = Math.max(t < BACK ? p(t, you1.pause[0] - 0.1, 0.15) * (1 - p(t, CUT, 0.1)) : p(t, you2.pause[0] - 0.1, 0.25) * (1 - p(t, you2.pause[1], 0.3)), last), beat = 0.5 + 0.5 * Math.sin(t * 5);
  // your later line steps back while an earlier one is being said
  const wait = 1 - 0.65 * Math.max(p(t, you1.at - 0.1, 0.3) * (1 - p(t, BACK, 0.4)), p(t, you2.at - 0.1, 0.3) * (1 - p(t, T.lands.at - 0.1, 0.4)));
  return <AbsoluteFill style={{overflow: 'hidden', background: INK}}>
    <World t={t} />
    <AbsoluteFill style={{background: 'linear-gradient(transparent 170px, #14276088 270px, #142760a0 440px, transparent 560px)'}} />
    <AbsoluteFill style={{transform: `scale(${interpolate(t, [0, T.total], [1, 1.04])})`, transformOrigin: '50% 50%'}}>
      {leave < 1 && <div style={{position: 'absolute', left: PX, top: PY, width: 912, height: 892, background: 'linear-gradient(160deg,#fffdf8 40%,#e8ecf8)', boxShadow: '10px 16px 22px #07164088, 40px 56px 90px #07164077', color: INK, font: `700 ${FS}px/56px C`,
        transform: `translate(${10 * jolt(t)}px, ${mix(70 * (1 - p(t, -0.5, 1.1, out)), 1600, leave)}px) rotate(${-1.2 + 0.5 * Math.sin(t * 0.9) + 1.6 * jolt(t, 19) + 9 * leave}deg)`}}>
        <Label y={Y.l1} o={dim * shade}>RILEY</Label>
        <div style={{position: 'absolute', left: IN, top: Y.r1, opacity: dim * shade}}><Riley t={t} text={T.r1.text} takes={[T.r1, T.r1b]} until={[BACK, 999]} /></div>
        <Label y={Y.l2} o={dim * shade}>YOU</Label>
        <Yours y={Y.a} text="I was there." t={t} fill={t >= LOGO ? 0 : Math.max(fa, last)} sweep={t >= LOGO ? 0 : intro(0)} o={dim} />
        {/* the pause: two bars that breathe while it's yours */}
        <div style={{position: 'absolute', left: IN, top: Y.pause, height: 74, display: 'flex', alignItems: 'center', gap: 20, opacity: dim * mix(0.45, 1, pausing), color: BLUE, font: '800 44px/1 A', transformOrigin: '0 50%', transform: `scale(${1 + pausing * (0.06 + 0.07 * beat)})`}}>
          <div style={{width: 40, height: 62, borderLeft: `13px solid ${BLUE}`, borderRight: `13px solid ${BLUE}`, boxSizing: 'border-box', boxShadow: `0 0 ${46 * pausing}px ${18 * pausing * beat}px #6f93ff88`}} />your pause</div>
        <Yours y={Y.b} text={B} t={t} fill={Math.max(fb, last)} sweep={intro(1)} hideText o={dim} />
        {B.split(' ').map((w, i, all) => {
          // knocked loose when the reader cuts in, hanging in the air word by word, then home again
          const go = p(t, CUT, 0.7, out) * (1 - p(t, BACK + i * 0.06, 0.6)), float = Math.sin(t * (1.7 + i * 0.23) + i * 2), col = all.slice(0, i).join(' ').length + (i ? 1 : 0);
          const [x, y, r] = [[70, 590, -14], [190, 690, 9], [450, 600, -7], [330, 790, 12], [690, 740, -16]][i], hx = IN + col * CW;
          return <span key={i} style={{position: 'absolute', left: hx, top: Y.b + 1, whiteSpace: 'pre', color: go > 0.3 ? '#c93a28' : INK, opacity: dim,
            transform: `translate(${go * (x - hx + 12 * float)}px, ${go * (y - Y.b + 16 * float)}px) rotate(${go * (r + 5 * float)}deg) scale(${1 + 0.35 * go})`}}>{w}</span>;
        })}
        <Label y={Y.l4} o={(1 - slam) * shade * wait}>YOU</Label>
        {['You were laughing.', "I hadn't heard that", 'in a while.'].map((s, i) => <Yours key={s} y={[Y.c1, Y.c2, Y.c3][i]} text={s} t={t} fill={tail(i)} sweep={intro(2 + i)} o={(1 - slam) * shade * wait} />)}
        {/* Riley's next line: leaps out of its place and lands on your pause */}
        <div style={{position: 'absolute', left: IN - 24, top: Y.l3 - 22, width: 800, height: 134, background: `rgba(255,255,255,${slam > 0.02 ? 1 : 0})`, boxShadow: slam > 0.02 ? `${8 * slam}px ${16 * slam}px ${34 * slam}px #071640aa` : 'none', opacity: dim * shade,
          transform: `translate(${110 * slam}px, ${-196 * slam}px) rotate(${-5 * slam}deg) scale(${1 + 0.1 * slam})`}}>
          <div style={{position: 'absolute', left: 24, top: 22, font: '800 34px/1 A'}}>RILEY</div>
          <div style={{position: 'absolute', left: 24, top: 70, whiteSpace: 'pre'}}><Riley t={t} text={T.cut.text} takes={[T.cut, T.lands]} until={[BACK, 999]} /></div>
        </div>
        {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 60 - 26 * i + (i === 1 ? -14 : 0), top: 296 + i * 46, width: 74, height: 15, borderRadius: 8, background: RED, transformOrigin: '100% 50%', transform: `rotate(${18 - i * 20}deg) scaleX(${p(t, CUT, 0.12, out)})`, opacity: p(t, CUT, 0.03) * (1 - p(t, CUT + 0.55, 0.3))}} />)}
      </div>}
      {leave > 0 && <>
        {([[660, 280], [1012, 200]] as const).map(([y, w], i) => { const a = p(t, LOGO + 0.35 + i * 0.1, 0.5, out); return <div key={i} style={{position: 'absolute', left: 540 - (w * a) / 2, top: y, width: w * a, height: 66, borderRadius: 33, background: '#fff', opacity: a ? 1 : 0}} />; })}
        <div style={{position: 'absolute', left: mix(PX + IN - 12, 290, mark), top: mix(PY + Y.a - 4, 800, mark), width: mix(370, 500, mark), height: mix(62, 162, mark), borderRadius: mix(2, 28, mark), background: YEL}}>
          <div style={{position: 'absolute', left: '12%', top: '30%', height: '40%', width: `${76 * p(t, LOGO + 0.55, 0.7)}%`, borderRadius: 40, background: INK}} /></div>
        <div style={{position: 'absolute', left: 60, right: 60, top: 1150, textAlign: 'center', color: '#fff', letterSpacing: '-0.015em'}}>
          {(() => { const w = T.name.text.split(' '), on = (i: number) => p(t, T.name.words[i] - 0.05, 0.2, out);
            return <><div style={{font: '800 88px/1.1 A'}}>{w.slice(0, 2).map((x, i) => <span key={i} style={{opacity: on(0)}}>{x.replace('.', '')} </span>)}</div>
              <div style={{font: '600 58px/1.22 A', marginTop: 16, opacity: 1 - p(t, T.cta.at - 0.3, 0.25)}}>{w.slice(2).map((x, i) => <span key={i} style={{opacity: on(i + 2)}}>{x} {i === 3 ? <br /> : null}</span>)}</div></>; })()}
        </div>
        <Cta t={t} at={T.cta.words[3] - 0.2} tap={T.cta.words[3]} /></>}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1476, display: 'grid', placeItems: 'center', opacity: 1 - p(t, LOGO - 0.25, 0.25)}}><div style={{font: '600 34px/1 A', color: '#fff', border: '3px solid #ffffffb0', borderRadius: 40, padding: '13px 26px', background: '#10204fd0'}}>Just a video. It can't hear you.</div></div>
    </AbsoluteFill>
    {captions && <>
      <Caption t={t} from={0} to={T.r1.at - 0.15} said={T.ready} card={<>READ THE YELLOW<br />WORDS ALOUD</>} size={82} />
      <Caption t={t} from={T.r1.at - 0.12} to={you1.at} said={T.r1} who="RILEY" />
      <Caption t={t} from={you1.at} to={CUT} card="YOUR TURN" size={112} />
      <Caption t={t} from={CUT} to={T.unfinished.at - 0.1} said={T.cut} who="RILEY" />
      <Caption t={t} from={T.unfinished.at - 0.08} to={T.again.at - 0.12} said={T.unfinished} card={<>THE READER<br />CUT YOU OFF</>} size={82} />
      <Caption t={t} from={T.again.at - 0.1} to={T.r1b.at - 0.15} said={T.again} size={84} />
      <Caption t={t} from={T.r1b.at - 0.12} to={you2.at} said={T.r1b} who="RILEY" />
      <Caption t={t} from={you2.at} to={you2.end} card="YOUR TURN" size={112} />
      <Caption t={t} from={you2.end} to={you3.at} said={T.lands} who="RILEY" />
      <Caption t={t} from={you3.at} to={you3.end + 0.1} card="YOUR TURN" size={112} />
      <Caption t={t} from={T.building.at - 0.12} to={LOGO + 0.15} said={T.building} size={68} />
      <Caption t={t} from={T.cta.at - 0.08} to={T.total + 1} card="WANT THIS APP?" size={112} />
    </>}
  </AbsoluteFill>;
};
