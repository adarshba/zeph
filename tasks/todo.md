# zeph

## Done
- [x] Import the upstream plugin (0.15.50) into `plugins/zeph`; rename to `/zeph:pilot`, `/zeph:help`, `zeph:pilot-agent`
- [x] `scripts/check.ts`: `bun run check` and `bun run check:full`
- [x] benny: same pack layout, RCA core; environment in `~/.config/zeph/benny.md`
- [x] Harness map `docs/harness.md` (Claude Code + Cursor); skill preambles point at it
- [x] `pilot-agent`: no Cursor model id; skill lookup pinned to the zeph manifest
- [x] Root README and LICENSE

## In progress
- [ ] Neutral prose in 33 files (gate: "harness-neutral prose")
- [ ] Model defaults: opus high everywhere, no fable or other-vendor defaults
- [ ] Adversarial review of the whole diff, then fixes

## Ship
Blocked: the GitGuardian pre-push hook needs the VPN.
- [ ] Push `main`; one PR per branch, squash-merge in order:
      `chore/check-script` → `feat/benny` → `refactor/harness-neutral` → `chore/model-defaults`
- [ ] `bun run check:full` green before each merge

## Later
- [ ] Merge `~/.claude` rules, skills and hooks in; drop what overlaps
- [ ] Cursor manifest (`plugins/zeph/plugin.json`) has no benny skills path; confirm Cursor's schema first
