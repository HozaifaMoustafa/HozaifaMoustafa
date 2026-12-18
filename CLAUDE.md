@HANDOFF.md
@brand/README.md

## Working rules
- Preview panels locally before pushing a change to `scripts/render_profile.py` (see "Preview locally" in HANDOFF.md).
- Colours and the mark must match `brand/README.md`. The mark's generator lives in `brand/source/`.
- Never commit tokens. The workflow uses the built-in `GITHUB_TOKEN`.

## This laptop: keep the load light
The laptop (Dell G3 3500) has a hardware fault and can freeze hard under heavy load. Until it is repaired:
- **Keep the Docker containers `WinApps` and `sql1` stopped** unless Hozaifa asks for them. Never start them yourself.
- **npm installs:** always `npm install --maxsockets=2 --no-audit --no-fund`. Never run an install, a build and the dev server at the same time.
- Prefer short steps over long jobs. Do not run `npm run build` locally unless asked; let Vercel or the cloud session build.
- **Save often:** commit and push after every small working step, so a freeze loses nothing. Remind Hozaifa to do the same.
- If the project sits on the **Work drive** (NTFS, /dev/sda5), remind Hozaifa to run `umount-work` before shutting down. After a freeze, `mount-work` clears the dirty flag.
- **Never** suggest NVIDIA drivers, GPU acceleration, or commands that probe the GPU (lspci -v, lshw, nvidia-smi, nvtop, sensors-detect). The GTX 1650 has failed and is switched off on purpose.

## Always commit and push
Work may continue in a different chat, session or Claude account at any time, with no memory of this one. GitHub is the only shared memory, so:
- **After every update, commit and push.** No change is left only on a local disk or in a cloud container, even small ones and doc edits.
- Update `HANDOFF.md` in the same push when anything about how the profile works or what comes next changes.
- Before starting work, `git fetch` and `git pull` first: another session may have pushed since.
