# Script: How a phone camera sees color (v2, after fact-check)

Explainer, ~32 s, r3-m02. One world: a camera sensor in close-up (light wells, colour filters, microlenses).

| # | Spoken line | Picture |
|---|---|---|
| l01 | Your camera is colorblind. It guesses most of every color. | A glowing pixel photo of an apple on the sensor; on "colorblind" the colour drains to grey; on "guesses" the colours sparkle back in. |
| l02 | The sensor is a grid of millions of tiny light wells. | Dive to the surface: rows of dark wells running to the horizon. LIGHT WELL tag. |
| l03 | Each one only counts light. How much, not what color. | Sparks of every colour rain in; each well fills with white light, brighter or dimmer. NO COLOR. |
| l04 | So on top of every well sits a tiny color filter. | Glass tiles of red, green and blue drop onto the wells in a wave. |
| l05 | Red, green, or blue. Each well only sees its one color. | Sparks rain again: the matching colour passes, the others bounce off; wells glow in their filter's colour. |
| l06 | Half of them are green, because your eyes care most about green. | Green tiles lift and glow; 1 RED · 2 GREEN · 1 BLUE, 50% GREEN. |
| l07 | So every pixel knows one color, and is missing two. | One red pixel; its readout: RED seen, GREEN ?, BLUE ? |
| l08 | The phone guesses those two by peeking at its neighbors. | Beams from the green and blue neighbours flow in; GREEN and BLUE fill in gold (GUESSED); the colour spreads across the grid. |
| l09 | A twelve megapixel photo has thirty-six million color numbers. | Pull back: the full-colour apple. 12 MILLION PIXELS × 3 = 36 MILLION NUMBERS. |
| l10 | Twenty-four million of them are guesses. Two out of every three. | 24 MILLION GUESSED; each pixel's three bars: one white, two gold. |

## Fact table (fresh agent, 2026-12-04)
- l01 was "It guesses every color." -> "most of every color" (each pixel measures one value, estimates two).
- l03 was "Bright, or dark. No color at all." -> "How much, not what color." (photosites give a graded count).
- Bayer CFA (US 3,971,065, 1976): 50% green, 25% red, 25% blue; green doubled because the eye is most sensitive to
  it. Demosaicing estimates each pixel's two missing values from neighbours. 12 MP x 3 = 36 M values, 24 M estimated.
  Quad-Bayer (binned 12 MP) still one colour per output pixel; RYYB (some Huawei) ignored for a general audience.
