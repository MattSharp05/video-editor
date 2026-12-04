// Caption sense units, checked word for word against words.json at load. Key words are boxed (the slot's notes:
// "word-by-word captions at top with the key word boxed"): amber box for the facts, red for the fake.
const R = '#FF6B4A';
export const LINES = [
  `The famous lemming`, `cliff [jump]`, `was [faked|${R}] for a film.`,
  `In [1958,]`, `a nature movie showed`, `lemmings [leaping]`, `into the sea,`,
  `but the crew had`, `the lemmings [shipped] in.`,
  `They put them on a`, `spinning [turntable,]`, `so a few`, `looked like a [crowd.]`,
  `Then they [pushed|${R}] them`, `off a [ledge]`, `into a river.`,
  `Real lemmings`, `don't do that.`,
  `Every three or four [years,]`, `their numbers [boom,]`, `then [crash.|${R}]`,
  `When it gets [crowded,]`, `they spread out`, `to find [room,]`, `not to jump.`,
  `The jump was`, `[staged.|${R}]`,
];
