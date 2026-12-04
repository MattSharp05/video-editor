// Caption sense units, checked word for word against words.json at load. Amber = the car (the lead);
// coral = the load; steel blue = the counterweight; green = the motor's work; red = the motor straining.
const L = '#FF7A5C', B = '#8CC4FF', G = '#6CFFA8', R = '#FF4A3A';
export const LINES = [
  `An elevator's [motor|${G}]`, `lifts [far] [less] than you'd think.`, `Here's the trick.`,
  `The [car] hangs from [steel] [cables]`, `that loop over a [wheel] at the top.`,
  `On the other end hangs`, `a heavy [counterweight.|${B}]`,
  `It weighs as much as the [car,]`, `plus about [half|${L}] a [full|${L}] [load.|${L}]`,
  `So the two sides [nearly] [balance,]`, `like a [seesaw]`, `with a [friend|${B}] on the other end.`,
  `Say [six|${L}] [people|${L}] get in.`, `Now it's [1,450|${L}] kilos`, `against [1,500.|${B}]`,
  `So the [motor|${G}] mostly handles`, `the [difference,|${G}] about [50|${G}] [kilos.|${G}]`,
  `Without the [counterweight,|${B}]`, `it would have to lift all [1,450.|${R}]`,
];
