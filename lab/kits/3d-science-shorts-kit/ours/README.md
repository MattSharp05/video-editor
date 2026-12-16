# Our additions to the 3D science shorts kit

The kit in `../3d-science-shorts` stays as vendored. Our blocks live here and are copied into a working
copy by `install.sh DEST`, which also registers them in the kit's `renderer/blocks/stage.js`.

## Blocks (`blocks/giraffe.js`, 2026-12-16)

Written in code the same way as the kit's turtle (`renderer/blocks/clinic.js`): lofted tubes through
cross-sections (`spline` + `sheet`), colour computed per vertex, a cellular coat like the turtle's
scutes, layered eyes, stacked contact shadows. Coat colours are fixed at the rest pose, so the pattern
stays on the skin while the rig bends.

| Type | Views | State (number, or `[start,end]` eased over the shot) |
|---|---|---|
| giraffe | free, portrait, profile, low, face | `splay` front legs 0–1, `drop` head to water 0–1, `xray` neck 0–1, `pulse` "up" / "back", `sip` ripples, `cam` [tx,ty,tz,width,yaw,pitch,fov] or [from,to] for the free view, `follow` "head" / "muzzle" |
| heart | cut, wall | Beats on its own. Schematic section: thick left ventricle, thin right ventricle, aorta and pulmonary trunk |
| vein | section, valve | `shut` 0–1: two venous valves close and the blood cells pool on them. Heart end at the top of frame |

The giraffe block also owns the savanna: ground, waterhole, 26,000 grass blades, acacias and hills.

## Quick stills without the voice

`node shoot.mjs RENDERER_DIR STORY_JSON OUT_DIR PREFIX` renders one frame per shot (55% in) with Playwright.
It loads Playwright through `createRequire("/tmp/x/")`, which works in the cloud container; elsewhere point it
at your Playwright install.

## Known gaps

The heart reads as plastic; the giraffe has no fur, no walk and no people around it. See the style's
issues on Broadcast's Styles tab (3D science shorts).
