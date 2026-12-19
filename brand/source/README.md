# Brand source

The scripts that generate the constellation-H mark in `brand/`. The finished files in `brand/` are the source of truth for use. Only come here to change the mark itself.

| File | What it does |
|---|---|
| `gen.py` | Builds the geometry: the feather vane (lopsided, two trailing-edge splits), the tapered shaft that becomes the crossbar, the quill and the crossbar path for small sizes. Writes `geo.json`. |
| `geo.json` | Generated geometry on the 600 × 600 grid (SVG path data and node positions). The portfolio's `src/lib/markGeometry.ts` is derived from it. |
| `page.py` | Reads `geo.json` and writes the mark SVGs (`mark-d/l`, `mark-small-d/l`, `mark-tiny-d/l`), plus the review page `index.html` from `tpl.html`. |
| `test.py` + `test_tpl.html` | The colour and variant test page (feather colours, star on or off). Writes `test.html`. |
| `png.js` | Avatar, favicon and apple-touch PNGs from the SVGs (Playwright). |
| `png28.js` | The 28 px PNGs at 1×, 2× and 3×. |
| `banner.py` + `banner_png.js` | The LinkedIn banner: `python3 banner.py ../linkedin-banner.svg && node banner_png.js ..` |
| `sketch.svg`, `sketch_inner.txt` | Hozaifa's original sketch that the mark was polished from. |

## Fixed geometry (don't change without a reason)
- Stems: (201,180)→(209,458) and (401,168)→(409,446), 16 wide, round caps. Stars r = 26.
- Feather local space: `translate(59,494) scale(.88) rotate(-35.2)`. Shaft centreline `y = 16·sin(2π(x−295)/600)`.
- Shaft: 7 px at the quill, 16 px between the stems, tapering to a point at the tip.
- Feather blue `#4f86e0` at 62 % on night, `#2f62b8` at 40 % on light. No star.

## Regenerate
```bash
cd brand/source
python3 gen.py geo.json
python3 page.py                      # writes mark-*-d/l.svg + index.html here
# rename d → night, l → light and copy into brand/:
for s in "" -small -tiny; do cp mark$s-d.svg ../mark$s-night.svg; cp mark$s-l.svg ../mark$s-light.svg; done
node png.js ..                       # needs: npm i playwright && npx playwright install chromium
node png28.js ..
```
Then copy the SVGs into the portfolio's `public/brand/`, and regenerate `markGeometry.ts` if the geometry changed.
