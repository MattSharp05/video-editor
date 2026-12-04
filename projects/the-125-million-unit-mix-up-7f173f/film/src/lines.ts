// Caption sense units, checked word for word against words.json at load. Amber = pounds / the real probe,
// cyan = newtons / what navigation thought, heat = Mars' air.
const C = '#5FD3FF', H = '#FF6A3A';
export const LINES = [
  `NASA lost a Mars probe`, `to a [units] [mix-up.]`,
  `In [1999,] the Mars Climate Orbiter`, `reached Mars after a [nine-month] trip.`,
  `On the way, small thruster [puffs]`, `gave its path tiny [nudges.]`,
  `One team's software`, `measured those puffs`, `in [pounds] of force.`,
  `The other team's software`, `read the numbers as [newtons.|${C}]`,
  `But one [pound] of force`, `is about [four] [and] [a] [half] [newtons.|${C}]`,
  `So every puff was really`, `[four] [and] [a] [half] [times] [bigger]`, `than the [navigators|${C}] thought.`,
  `The tiny errors [added] [up.]`,
  `It should have passed`, `[226|${C}] kilometers above Mars.`, `It dipped to about [57.|${H}]`,
  `[Too] [low.|${H}]`, `It was probably [destroyed.|${H}]`,
  `[$125] [million] spacecraft`, `lost to one missing [conversion.]`,
];
