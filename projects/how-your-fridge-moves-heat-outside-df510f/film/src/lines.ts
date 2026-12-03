// Caption sense units, checked word for word against words.json at load. Amber = heat (the film's lead);
// blue = cold, as the refrigerant beads and the cold labels.
const C = '#5BB8FF';
export const LINES = [
  `Your fridge doesn't make [cold,|${C}]`, `it moves [heat.]`,
  `A special liquid flows in a [loop]`, `of pipes through the fridge.`,
  `In the [coils|${C}] [inside,|${C}]`, `it [boils] into a [gas]`, `and boiling [soaks] [up] [heat]`, `from your food.`,
  `Then a pump called the [compressor]`, `[squeezes] that gas`, `and squeezing makes it [hot.]`,
  `The hot gas runs through coils`, `[outside] the fridge`, `and the [heat] [spills]`, `into your kitchen.`,
  `It cools back into a liquid,`, `squeezes through a [tiny|${C}] [tube|${C}]`, `and gets [cold|${C}] [again.|${C}]`,
  `That's why the outside`, `of a fridge feels [warm.]`, `While your milk stays [cold,|${C}]`, `about [four|${C}] [degrees|${C}] [Celsius.|${C}]`,
  `So leaving the door open`, `doesn't [cool|${C}] your kitchen,`, `it makes it [warmer.]`,
];
