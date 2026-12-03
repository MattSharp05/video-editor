// Caption sense units, checked word for word against words.json at load. Key words take the film's "found" look (amber);
// the cold years take ice blue, the statue bronze.
const I = '#8CC8FF', B = '#E0A060';
export const LINES = [
  `Every day for [almost] [10] [years,]`, `this dog went back.`,
  `His name was [Hachiko.]`, `He lived in Tokyo`, `with a professor named [Ueno.]`,
  `Every [morning,] Ueno took the train`, `from [Shibuya] [station,]`,
  `and at the [end] [of] [each] [day,]`, `Hachiko waited there`, `to walk him home.`,
  `Then, in [1925,]`, `Ueno died at work.`, `He [never] [came] [back.]`,
  `But Hachiko [kept] [going] [back]`, `to the station`, `[day|${I}] [after|${I}] [day.|${I}]`,
  `[Rain,|${I}] [snow,|${I}] summer heat,`, `[year] [after] [year.]`,
  `People noticed,`, `in 1934, they built him`, `a [bronze|${B}] [statue|${B}] at the station.`,
  `Today, his statue is one of`, `Tokyo's most famous [meeting] [spots.]`,
  `His statue is still there,`, `[still] [waiting.]`,
];
