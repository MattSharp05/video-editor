// Caption sense units, checked word for word against words.json at load. Key words take the film's amber "found" look
// (boxed, as the references); the myth takes red, water takes ice blue.
const R = '#FF7A5A', I = '#7CC6F0';
export const LINES = [
  `Everest is the [highest] mountain,`, `not the [tallest.|${R}]`,
  `Its peak is almost`, `[9,000] [meters]`, `above the [sea,|${I}]`,
  `but [Mauna] [Kea] in Hawaii`, `starts deep [under] the [ocean.|${I}]`,
  `From bottom to top,`, `it's over [10,000] [meters,]`, `[taller] than Everest.`,
  `And the peak [farthest]`, `from Earth's [center?]`, `Not Everest either.`,
  `Earth [bulges]`, `at the middle,`, `so [Chimborazo] in Ecuador`, `pokes out the [most.]`,
  `[Highest,] [tallest,] [farthest,]`, `three different [mountains.]`,
];
