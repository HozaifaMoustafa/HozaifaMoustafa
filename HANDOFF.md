# Profile README handoff

How the GitHub profile at https://github.com/HozaifaMoustafa is built, how it updates, and how to change it.

## What it is

The profile README is a stack of SVG panels in the **Desert Night** identity (see `brand/README.md`): navy and starlight, with feather blue as the only accent and Fraunces headings. A script draws them from live GitHub data. Every panel is rendered twice, `<name>.svg` for night and `<name>-light.svg` for light, and the README picks one with `<picture>` based on the viewer's GitHub theme.

| Panel | File on `identity` branch | Data |
|---|---|---|
| Hero (brand mark, name, tagline, facts column) | `hero.svg` | Public repo count, total stars, account creation year |
| Link chips | `chip-portfolio.svg`, `chip-linkedin.svg`, `chip-email.svg`, `chip-resume.svg` | Static |
| Stack (two scrolling rows) | `stack.svg` | Static list in the script |
| Contributions (one star per day + streaks) | `contributions.svg` | Contribution calendar, last 12 months |
| GitHub ranks | `ranks.svg` | The public GitRanks badge, read daily (see Gotchas) |
| Languages | `languages.svg` | Bytes per language across public repos, notebooks excluded |
| Recently pushed | `recent.svg` | Last 4 pushed public repos, without the profile repo |
| Selected work | `section-work.svg`, `project-1..3.svg` | Live star counts, text from the script |
| Footer | `footer.svg` | Render date |

## How it works

```
scripts/render_profile.py  ──►  dist/*.svg  ──►  identity branch  ──►  README.md <img> tags
        ▲
.github/workflows/identity.yml  (daily 03:00 UTC, on push to the script/workflow, or manual)
```

- **`scripts/render_profile.py`** uses only the Python standard library. It makes one GraphQL query for the user's contribution calendar and up to 100 **public, non-fork, owned** repos. Private repos are never queried, so their names can't leak into the images.
- **`.github/workflows/identity.yml`** runs the script with the built-in `GITHUB_TOKEN`. It then force-publishes `dist/` to the `identity` branch with `crazy-max/ghaction-github-pages` (no history kept).
- **`README.md`** only references `https://raw.githubusercontent.com/HozaifaMoustafa/HozaifaMoustafa/identity/<file>.svg`. Chips and project cards are wrapped in links, because links inside an SVG don't work when GitHub shows it as an `<img>`.

The Portfolio chip links to https://hozaifamoustafa.vercel.app and Email to hozaifa.dev@gmail.com (since 2026-12-27).

## Changing things

All the wording lives at the top of `scripts/render_profile.py`:

| Change | Edit |
|---|---|
| Name, tagline, pitch, location, status, focus | `NAME`, `TAGLINE`, `PITCH`, `LOCATION`, `STATUS`, `FOCUS` |
| Stack chips | `STACK_ROWS` (two rows that scroll in opposite directions) |
| Featured projects | `FEATURED` (repo, category, title, tech line) and `FEATURED_DESC` (two short lines each) |
| Colors | `THEMES` (one dict for night, one for light); keep them in line with `brand/README.md` |
| The mark | `brand/mark-*.svg` (the hero and footer read them directly) |
| Languages left out of the bar | `LANG_SKIP` |
| Links on chips or cards | `README.md` (the `<a href>` around each image) |

Pushing a change to the script triggers a re-render. Changes that only touch `README.md` don't need a render.

**Preview locally before pushing** (or set `PROFILE_FIXTURE=data.json` instead of a token to render from saved data):

```bash
GITHUB_TOKEN=$(gh auth token) python3 scripts/render_profile.py /tmp/preview
# open /tmp/preview/*.svg in a browser
```

Your local `gh` token can read private data. The script still only asks for public repos, so the preview matches production.

**Re-render on demand:** `gh workflow run identity.yml`

## Gotchas

- **The raw file cache.** `raw.githubusercontent.com` caches responses, 404s included, for about 5 minutes. A fresh render can look stale or missing for a few minutes.
- **GitRanks panel.** GitRanks only publishes a badge image with its text drawn as outlines, so `parse_ranks()` lifts those outlines and sets them in our panel. The avatar is left out on purpose (no photo). If the badge can't be read or its layout changes, the run logs a warning and keeps the last published panel with its old date. Preview with `RANKS_FIXTURE=badge.svg`. The portfolio site has its own copy of this logic in `src/lib/gitranks.ts`.
- **Fonts.** SVGs shown as `<img>` can't load web fonts, so Fraunces (headings) is embedded as a small Latin-only subset from `scripts/fonts/` (SIL OFL, license alongside). Body text and mono use system font stacks, so they vary slightly by OS. Characters outside basic Latin fall back to Georgia in headings.
- **Text width.** Chip and label widths assume monospace characters are 0.6 em wide. Very long chip labels or project titles can overflow; check a local preview.
- **Language bar.** Jupyter Notebook is left out because saved outputs made it about 90% of all bytes.
- **Current streak.** If today has no contributions yet, it's skipped rather than breaking the streak.

## History

1. A widget-based README (typing SVG, shields badges, third-party stats cards). The shared `github-readme-stats` instance hit its rate limit, and `github-readme-activity-graph` started returning HTTP 402.
2. A self-hosted header plus `profile-summary-cards`, generated by a workflow.
3. Monochrome identity panels drawn by our own script (commit `3cb1adf`), with no third-party image services.
4. **Now:** the same script, restyled in the Desert Night identity with the constellation-H feather mark and light/dark variants.

## Leftovers

- The remote branches **`output`** (old snake animation) and **`profile-cards`** (old summary cards) are no longer used. You can delete them:
  `git push origin --delete output profile-cards`

## Continue on your own computer

`main` is up to date with all the Desert Night work, including the LinkedIn banner (merged 2026-12-21). On your computer:

```bash
cd path/to/HozaifaMoustafa
git status          # if it lists changes: git stash
git checkout main
git pull
```

Work on `main` from then on: `git add -A && git commit -m "..." && git push`. A push that touches the script, fonts or brand SVGs re-renders the panels automatically.
