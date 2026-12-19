# Identity: Desert Night

The one reference for the mark, colors and type. The GitHub profile uses it now, and the portfolio will reuse it later.

## Story

A calm desert sky with warm lights below. Raised in KSA, living in Alexandria. *Risho* means feathers. The H is a constellation, and the feather carries it. The identity covers data, film and writing, not only tech.

## The mark

A constellation **H** (two stems, six round stars). A wind-blown eagle flight feather sits behind it. The feather's shaft **is** the crossbar: one continuous line that starts thin at the quill, holds the stems' weight between them, and tapers to a point at the tip. There's no accent star. The blue feather is the only accent.

| File | Use |
|---|---|
| `mark-night.svg` / `mark-light.svg` | Full mark, 48 px and up |
| `mark-small-night.svg` / `mark-small-light.svg` | 32 px, and avatars under 48 px |
| `mark-tiny-night.svg` / `mark-tiny-light.svg` | 16 px, H only with no feather |
| `avatar-night-1024.png` / `avatar-light-1024.png` | GitHub, LinkedIn and other profile pictures |
| `favicon-32.png`, `favicon-16.png`, `apple-touch-icon-180.png` | Portfolio site icons |
| `mark-28-night.png` / `mark-28-light.png` (+ `@2x`, `@3x`) | 28 px mark (small version) for inline use, such as footers and signatures |
| `linkedin-banner-1584x396.png` (+ `@2x`), `linkedin-banner.svg` | LinkedIn background. The real curve of 1.01^t over a year (one star per month, ending at 37.78) against 0.99^t (0.03). Content stays right of x = 640, clear of the profile photo |

**Don'ts:** don't add a star or a second accent color, don't recolor the H, don't separate the crossbar from the feather's shaft, and don't use the full mark below 48 px.

## Colors

| Name | Hex | Role |
|---|---|---|
| Desert night | `#13162e` | Night background; the H on light |
| Starlight | `#f4efe2` | The H on night; light background |
| Feather blue | `#4f86e0` at 62% (night), `#2f62b8` at 40% (light) | The feather; the only accent |
| Dune | `#d9c7a0` | Secondary lines and details |
| Dust | `#5c5f8f` (night), `#b9b4c9` (light) | Background stars, muted text |

The lantern color `#f7a989` from the first Desert Night palette is retired.

## Type

- **Fraunces** (serif, 500–700) for names and headings.
- **Inter** for body text and labels.

## Geometry

The mark is generated on a 600 × 600 grid. Stems run from (201,180) to (209,458) and from (401,168) to (409,446), 16 px wide. Stars are r = 26. The shaft follows `y = 16·sin(2π(x−295)/600)` in the feather's local space, which is placed at `translate(59,494) scale(.88) rotate(−35.2)`.
