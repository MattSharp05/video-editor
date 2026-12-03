// Caption sense units, checked word for word against words.json at load. Gold = the fix and what saves them;
// grey-green = CO2; ice = the oxygen blast; steel = the parts that don't fit.
const C = '#A9C2AE', I = '#DDEBF5', S = '#B9C3CB', R = '#FF7A5C';
export const LINES = [
  `[duct] [tape] and a [plastic] [bag]`, `helped [save] three astronauts.`,
  `In [1970,|${S}] Apollo 13`, `was flying to the moon`, `when an [oxygen|${I}] [tank|${I}] [blew|${R}] [up.|${R}]`,
  `The crew moved into`, `the tiny [moon] [lander.]`, `It was built for [two] people`, `for [two] days.`,
  `Now [three|${R}] people had to live in it`, `for almost [four|${R}] days.`, `Their breath kept adding`, `[carbon|${C}] [dioxide.|${C}]`,
  `There were spare air filters,`, `but they were [square|${S}]`, `and the lander's holes were [round.|${S}]`,
  `So engineers on Earth`, `used only things [on] [board.]`, `[Bags,] [cardboard,] a [hose] and [tape.]`,
  `They read each step`, `over the [radio]`, `and the crew [built] [it.]`,
  `The air got [better.]`, `All [three] came [home.]`,
];
