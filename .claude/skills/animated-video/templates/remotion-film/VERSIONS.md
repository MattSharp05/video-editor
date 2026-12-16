# Pinned versions and upgrades

Every film made from this template runs the exact versions in `versions.json` (Explainer Playbook ch 8: pin every
version; mixed Remotion packages or a drifting zod break renders silently). `package.json` declares them with no `^`
or `~`; `npm run versions` (and `npm run render`, which runs it first) fails a film whose declared or installed
versions differ, whose `remotion` and `@remotion/*` packages are not one version, or whose zod is not the one
`@remotion/zod-types` wants. A film found inside this repo is checked against the skill's `versions.json`, so a pin
change reaches every film's next render.

## Upgrade procedure

Upgrade on purpose, never as a side effect (`npm i x@latest` in a film is a mistake: revert it).

1. Read the Remotion changelog between the pinned and the new version; note breaking changes for `@remotion/three`,
   the renderer and zod.
2. In a copy of the template: set every `remotion` / `@remotion/*` package to the same new version, zod to what
   `@remotion/zod-types` wants, React and three only if needed; `npm install`, then `npx remotion versions` must show
   one version.
3. Run `npm run build`, `npm test`, `npm run typecheck`, `npm run determinism`, `npm run stills -- --masks` in a 2D and a 3D pack,
   `python3 visual_check.py`, and a short low-res render; compare the stills with the previous version's.
4. Update `versions.json` and `package.json` together, add a row below (date, from → to, why, what was checked,
   anything that changed), and commit in one change. Films in progress move with their next render; a shipped film
   is not re-rendered just for an upgrade.

## Log

| Date | Change | Why | Checked |
| --- | --- | --- | --- |
| 2026-12-14 | Added oxlint 1.97.0 (dev) | the code lint (`scripts/lint.mts`: clock / unseeded random, `react/no-unstable-nested-components`); ESLint's typescript-eslint needs TypeScript < 6.1 and eslint-plugin-react ESLint ≤ 9.7, both behind our pins | lint fires on every planted error (`test:checks`), build, test, typecheck, determinism, a full render |
| 2026-12-13 | Pinned remotion + @remotion/* 4.0.544, zod 4.6.7, react 19.3.1, three 0.187.0, @react-three/fiber 9.8.2, typescript 7.0.2 | the versions the s2–s4 films rendered with; first pin | build, test:spec, typecheck, stills in motion-graphics, editorial-collage, handmade-2d and luminous-3d, visual checks, a half-scale render |
