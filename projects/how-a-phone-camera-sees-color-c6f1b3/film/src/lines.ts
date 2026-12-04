// Caption sense units; each must match src/words.json word for word (checked at load). [key] words take the accent;
// [word|#hex] takes that colour: white = light counted, R/G/B = the filters, coral = missing, gold = guessed.
export const LINES = [
  'Your camera is [colorblind.]', 'It [guesses] most of every color.',
  'The sensor is a [grid]', 'of millions of tiny [light] [wells.]',
  'Each one only [counts] [light.]', 'How [much?]', 'Not what [color.|#FF6A4A]',
  'So on top of every well', 'sits a tiny [color] [filter.]',
  '[Red,|#FF4A3D] [green|#3EE07A] or [blue.|#4C8DFF]', 'Each well only sees its [one] [color.]',
  'Half of them are [green|#3EE07A]', 'because your eyes care most', 'about [green.|#3EE07A]',
  'So every pixel knows [one] color', 'and is [missing|#FF6A4A] [two.|#FF6A4A]',
  'The phone [guesses|#FFD27A] those two', 'by [peeking] at its [neighbors.]',
  'A [12] [megapixel] photo', 'has [36] [million] color numbers.',
  '[24|#FFD27A] [million|#FFD27A] of them', 'are [guesses.|#FFD27A]', 'Two out of every [three.]',
];
