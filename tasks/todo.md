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
- [x] Make the repo public (public since 2026-12-02, scrubbed history)
- [x] Parity with the local setup: benny gains the production rules and the rest of the old RCA method; secrets
      and background-command rules in `worker.md`; CI currency checks in Opening a PR; Babysit `review` mode and
      `scripts/watch-bitbucket.sh`; author-round rules in `references/review-comments.md`

## Later
- [ ] Svelte rules (autofixer MCP, no `:global`): a single-stack skill, like typescript-best-practices; add only if
      a second user wants it. The stack-neutral CSS rules went into `ui`
- [ ] Hooks (comment guard, API failure guard): not portable as skills; decide on a hooks folder per harness
- [ ] Shell and review rules still local: secret-safe piping, endpoint-security tradecraft, zsh traps, Playwright
      reporter; the pre-push adversarial review, caller-side pass and Decisions note
- [ ] Codex as a third harness column, if wanted
