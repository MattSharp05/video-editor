// Planted lint errors for scripts/test-checks.mts: every rule of scripts/lint.mts must fire on this file. Not part of
// the film (outside src/).
import React from 'react';

export const Planted: React.FC = () => {
  const Inner = () => <div>{Math.random()}</div>; // nested component + unseeded random
  const t = Date.now() + performance.now();      // two clocks
  const d = new Date();                          // the clock again
  return <div><Inner />{t}{String(d)}{crypto.randomUUID()}</div>;
};
