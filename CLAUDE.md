@HANDOFF.md
@brand/README.md

## Working rules
- Preview panels locally before pushing a change to `scripts/render_profile.py` (see "Preview locally" in HANDOFF.md).
- Colours and the mark must match `brand/README.md`. The mark's generator lives in `brand/source/`.
- Never commit tokens. The workflow uses the built-in `GITHUB_TOKEN`.

## Always commit and push
Work may continue in a different chat, session or Claude account at any time, with no memory of this one. GitHub is the only shared memory, so:
- **After every update, commit and push.** No change is left only on a local disk or in a cloud container, even small ones and doc edits.
- Update `HANDOFF.md` in the same push when anything about how the profile works or what comes next changes.
- Before starting work, `git fetch` and `git pull` first: another session may have pushed since.
