// Caption sense units, checked word for word against words.json at load. Key words take the film's amber ("on / found");
// heat words hot orange, cold words cold blue.
const H = '#FF6A1A', C = '#8FC8FF';
export const LINES = [
  `[Three] switches, [one] [bulb,]`, `one [look.]`, `Can you solve it?`,
  `The [switches] are out here.`, `An old-style bulb, not an LED,`, `hangs behind this [closed] [door.]`,
  `You can open the door`, `only [once.]`, `Which switch lights the [bulb?]`,
  `Pause now and take a [guess.]`,
  `Got it?`, `Turn switch [one] [on,]`, `and wait [five|${H}] [minutes.|${H}]`,
  `Then turn it [off,]`, `and turn switch [two] [on.]`, `Now [open] the door.`,
  `Bulb [on?]`, `It's switch [two.]`,
  `Bulb off, but [warm?|${H}]`, `Switch [one.|${H}]`, `It was on for five minutes.`,
  `Off and [cold?|${C}]`, `Switch [three.|${C}]`, `It was never on.`,
  `Your eyes check the [light.]`, `Your hand checks the [heat.|${H}]`,
];
