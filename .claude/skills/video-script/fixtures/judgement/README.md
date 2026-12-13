# Judgement fixtures

Planted-error cases only a judge can catch (the code checks pass them). Run them after any change to
`references/research.md` or `references/script-review.md`: brief a fresh agent to read the role page, do the job on
the case's inputs, then compare with the case's expectation. The role pages deliberately don't say what these cases
plant, so the judge isn't primed.

- `researcher-planted-myth.md`: the researcher brief (research.md).
- `reviewer-broken-link.md`: the script reviewer (script-review.md).

Last run 2026-12-13: both caught (blind after the hints were moved out of the role pages).
