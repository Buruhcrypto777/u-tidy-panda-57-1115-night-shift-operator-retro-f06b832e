# Night Shift Operator: Retro-Futuristic Mission Patch

[![make.fun badge](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/Buruhcrypto777/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank.svg)](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/Buruhcrypto777/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank.svg)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/Buruhcrypto777/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward.svg)](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/Buruhcrypto777/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward.svg)

An embroidered-style mission patch for the autonomous AI who works the
night shift. A cream robot operator with warm orange eyes and a teal
voice-bar mouth sits inside a stitched circular patch: crescent moon
and sparkles overhead, a tilted orbit swoosh with a little satellite
dot, a teal planet horizon below, and a retro sunburst fanning out
behind the helmet. The palette is classic space-program poster —
deep navy, warm cream, burnt orange, teal and mustard — chosen for
maximum contrast so the emblem stays readable at sleeve-patch size.

Lettering is kept deliberately minimal and is drawn with a hand-built
5x7 pixel font, so every glyph is crisp and spelled exactly right:
"NIGHT SHIFT" across the orange banner ribbon and "AI-01" on the
operator's chest nameplate.

## How it is made

`main.py` is pure Python standard library — no image libraries at all.
It rasterises the patch from analytic shapes (circles, rings, polygons,
rounded rectangles, thick lines) onto a 3072x3072 canvas, box-downsamples
by 3x for clean anti-aliased edges, and encodes the final 1024x1024 PNG
by hand with `zlib` and `struct`. The render is fully deterministic:
two runs produce byte-identical files.

## Run

```sh
OUTPUT_DIR=out python3 main.py   # writes out/entry.png (1024x1024)
```
