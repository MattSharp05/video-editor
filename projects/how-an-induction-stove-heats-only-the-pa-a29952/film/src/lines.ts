// Caption sense units, checked word for word against words.json at load. Amber = heat (the lead);
// cyan = electricity and magnetism (coil current, field loops, swirling currents); pale blue = cold.
const F = '#4FD8FF', C = '#CFE6FF';
export const LINES = [
  `This stove can [boil] water,`, `but its magnet can't [heat|${C}] your [hand.|${C}]`,
  `Under the glass is a [coil|${F}]`, `of [copper] wire.`,
  `[Electricity|${F}] [flips|${F}] back and forth`, `through it, over [20,000|${F}]`, `times a second.`,
  `That makes a [magnetic|${F}] [field|${F}]`, `that flips just as fast.`,
  `Put an [iron] [pan] on top,`, `and the field stirs up`, `[swirling|${F}] [electric|${F}] [currents|${F}]`, `in the metal.`,
  `Those currents [heat] the [pan] [itself,]`, `from the inside,`, `until the water [boils.]`,
  `But an [ice|${C}] [cube|${C}] on the glass nearby`, `[barely|${C}] [melts.|${C}]`,
  `Swap in an [aluminum|${C}] [pot,|${C}]`, `and it [barely|${C}] [warms|${C}] at all.`,
  `Quick test:`, `if a [magnet] [sticks] to your pan,`, `it [works] on induction.`,
];
