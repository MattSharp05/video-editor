// Caption sense units, checked word for word against words.json at load. Amber = the key's pins and the shear line;
// red = the wrong key.
const Rd = '#FF4A3D';
export const LINES = [
  `Your [key] is just a [ruler]`, `for [five] tiny [pins.]`,
  `Inside, a cylinder has to [turn]`, `and five stacks of pins [block] [it.]`,
  `Each stack is usually [two] [pins,]`, `and a [spring] pushes them down`, `into the cylinder.`,
  `The bottom pins come in`, `[different] [lengths.]`,
  `Slide in the [right] [key]`, `and each notch lifts its stack`, `to just the [right] [height.]`,
  `Now the gap in every stack`, `lines up with the cylinder's edge,`, `the [shear] [line.]`,
  `Nothing blocks that line,`, `so the cylinder [turns.]`,
  `A [wrong|${Rd}] [key|${Rd}] leaves a pin`, `[too|${Rd}] [high|${Rd}] or [too|${Rd}] [low,|${Rd}]`, `and nothing turns.`,
  `[Five] pins, up to [ten] heights each.`, `That's up to [a] [hundred] [thousand]`, `possible [keys.]`,
];
