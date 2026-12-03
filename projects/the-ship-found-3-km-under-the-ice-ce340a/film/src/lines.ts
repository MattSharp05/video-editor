// Caption sense units, checked word for word against words.json at load. Gold = the ship's name and what was found;
// ice blue = the ice.
const I = '#9FD3F2';
export const LINES = [
  `Their ship [sank] in [1915.]`, `In [2022,] it was [found.]`,
  `This is [Endurance] Shackleton's ship`, `sailing to [Antarctica.]`,
  `Then, thick [sea|${I}] [ice|${I}] trapped it tight.`, `The ice [squeezed]`, `until the ship [cracked.]`, `Then, it [sank.]`,
  `[Twenty-eight] men were stuck`, `on floating ice for [months.]`,
  `Six of them sailed a [tiny] [boat]`, `through wild, stormy seas`, `to get [help.]`,
  `And [every] [man] from that ship`, `came [home.]`,
  `The ship stayed [lost]`, `for over a [hundred] [years.]`,
  `Then, a [robot] [sub] found it.`, `[Three] thousand and [eight] meters down.`,
  `In great shape.`, `Its [name] still on the back.`,
];
