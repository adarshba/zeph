# zeph

## Done
- [x] Import the upstream plugin (0.15.50) into `plugins/zeph`; rename to `/zeph:pilot`, `/zeph:help`, `zeph:pilot-agent`
- [x] `scripts/check.ts`: `bun run check` and `bun run check:full`
- [x] benny: same pack layout, RCA core; environment in `~/.config/zeph/benny.md` (PR #2)
- [x] Harness map `docs/harness.md` (Claude Code + Cursor); skill preambles point at it
- [x] `pilot-agent`: no Cursor model id; skill lookup pinned to the zeph manifest
- [x] Cursor manifest `.cursor-plugin/plugin.json` lists benny's skills
- [x] Root README and LICENSE
- [x] Model defaults: opus high everywhere; fable only when named
- [x] Interrogate rounds 1 and 2 fixed
- [x] Drop single-harness features: make-bot-ui, persistent mode, project workers, routine tools,
      skill-authoring guide, other-vendor seats (arena judge now runs in Claude Code)

## Ship
- [x] Squash-merge in order: `refactor/harness-neutral` (PR #3) → `fix/review-round-1` (PR #4) →
      `refactor/drop-single-harness` (PR #5) → `feat/doc`
- [x] `bun run check` green before each merge; `bun run check:full` green before `feat/doc`

## Next
- [x] `/zeph:doc`: RFC, architecture, runbook; publishing per `~/.config/zeph/docs.md`
- [x] PR style: repo template first, house format and forges in `~/.config/zeph/pr.md`;
      review comments and replies in `skills/pilot/references/review-comments.md`
- [x] `/zeph:failure-map` (PR #8); log store, spec and status rules in `~/.config/zeph/api.md`
- [x] Working rules into pilot Autonomy, `worker.md`, prove-it-works, boundary-discipline,
      model-the-domain, typescript-best-practices and how (PR #9, stacked on #8)
- [x] `worktree-audit.sh` scans Claude Code transcripts as well as Cursor's (PR #10)
- [x] Publish-ready: employer deny list in `~/.config/zeph/deny.txt`, install docs, manifest
      homepage and repository, 0.16.0, `skills.sh.json` for benny
- [ ] Make the repo public (pending the user's history decision)

## Later
- [ ] Merge the remaining `~/.claude` rules (shell, review, svelte) and hooks; drop what overlaps
- [ ] Codex as a third harness column, if wanted
- [ ] Bitbucket support in watch-pr; reviewer-mode re-review on each push
