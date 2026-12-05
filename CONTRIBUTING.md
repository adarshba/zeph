# Contributing

## Check

```sh
bun install
bun run check        # what CI runs on every PR
bun run check:full   # plus the bundled script tests and a live routing smoke
```

Run `bun run check:full` before you ask for a merge. While editing, `claude --plugin-dir plugins/zeph` loads the working copy.

## Rules

- **Harness-neutral prose.** Skills say what to do, not which harness tool does it. [`harness.md`](plugins/zeph/skills/pilot/references/harness.md) is the one place that maps a step to a harness. The check fails on harness-specific names elsewhere in the plugin.
- **No employer or personal identifiers.** No company, team, system, channel or person names in the repository. List your own terms in `~/.config/zeph/deny.txt`, and `bun run check` refuses to find them.
- **Two READMEs.** `README.md` and `.github/README` (the one GitHub shows) change together. The check fails when a command, name or install line in `README.md` is missing from the other.
- **Local config stays local.** Anything that names a real system goes in `~/.config/zeph/<name>.md`, and the skill falls back to the repo's own conventions without it. The [`.github/README`](.github/README) lists the files.
- **Third-party notices.** A file adapted from another project keeps its upstream notice and names the upstream commit in its header. Add a row to [`THIRD_PARTY.md`](THIRD_PARTY.md) with the path, upstream, pinned commit, license and notice file. The check fails when any of them goes missing.

## Commits

PRs are squash-merged. The PR title becomes the commit, in `type(scope): subject` form, such as `feat(ui): build and review UIs in one skill`.
