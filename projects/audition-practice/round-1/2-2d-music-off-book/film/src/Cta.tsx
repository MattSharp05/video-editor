// The call to action every Audition Practice ad ends on (Matthew, 2026-12-29). Sits under the logo and name; the heading above says WANT THIS APP?
import React from 'react';
import {Easing, interpolate} from 'remotion';
const p = (t: number, a: number, d: number, e = Easing.bezier(0.16, 1, 0.3, 1)) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const Cta: React.FC<{t: number; at: number; tap: number}> = ({t, at, tap}) => {
  if (t < at) return null;
  const a = p(t, at, 0.45), press = p(t, tap, 0.12) * (1 - p(t, tap + 0.14, 0.4)), ring = p(t, tap + 0.1, 0.9), breathe = 1 + 0.015 * Math.sin((t - at) * 5);
  return <div style={{position: 'absolute', left: 80, right: 80, top: 1280, textAlign: 'center', opacity: a, transform: `translateY(${50 * (1 - a)}px) scale(${breathe - 0.05 * press})`}}>
    <div style={{position: 'absolute', left: -26 * ring, right: -26 * ring, top: -26 * ring, height: 128 + 52 * ring, borderRadius: 99, border: '6px solid #fff', boxSizing: 'border-box', opacity: ring > 0 ? 1 - ring : 0}} />
    <div style={{font: '800 56px/128px A', letterSpacing: '-0.015em', background: '#fff', color: '#1F45C4', borderRadius: 64, whiteSpace: 'nowrap', boxShadow: '0 18px 40px #07164088'}}>Tap the link in my bio today</div>
    <div style={{font: '600 46px/1 A', color: '#fff', marginTop: 30}}>Coming soon</div></div>;
};
