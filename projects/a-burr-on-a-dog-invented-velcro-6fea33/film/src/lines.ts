// Caption sense units, checked word for word against words.json at load. Key words take the film's "found" look (gold);
// cotton takes its own dull colour.
const C = '#B9AE9C', K = '#F1E4CC';
export const LINES = [
  `A walk with a dog`, `gave us [Velcro.]`,
  `In [1941,] Swiss engineer`, `[George] [de] [Mestral]`, `took his dog for a walk`, `in the mountains.`,
  `They came home`, `covered in [burrs.]`,
  `Most people would`, `just pull them off.`, `George put one`, `under a [microscope.]`,
  `It was covered in`, `[tiny] [hooks.]`, `They caught on anything`, `with a [loop,|${K}]`, `like fur and cloth.`,
  `So he [copied] [it.]`, `[Hooks] on one strip,`, `[loops|${K}] on the other`,
  `[Cotton|${C}] [wore|${C}] [out.|${C}]`, `It took him years`, `to get it right`, `in [nylon.]`,
  `In [1955,] he patented it`, `and named it [Velcro,]`, `from the French`, `for [velvet] and [hook.]`,
  `Now it's on [shoes,]`, `[jackets,] even [space] [suits,]`, `all from one walk`, `with a [dog]`,
];
