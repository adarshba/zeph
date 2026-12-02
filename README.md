# zeph

[![check](https://github.com/adarshba/zeph/actions/workflows/check.yml/badge.svg)](https://github.com/adarshba/zeph/actions/workflows/check.yml)

One skill set for Claude Code, Codex and Cursor. A router, `/zeph:pilot`, picks a playbook for your task, and every change gets proven before it's called done.

![zeph's pilot fixing a failing test](docs/demo.gif)

A real run: pilot picks the bug-fix playbook, fixes an off-by-one, tests go 2/3 → 3/3.

A few skills you won't find elsewhere:

- [`benny`](plugins/zeph/automations/benny/README.md) triages a production alert and writes the RCA.
- [`failure-map`](plugins/zeph/skills/failure-map/SKILL.md) maps every exit of an endpoint, with its status, severity and log line, before you write it.
- [`ui`](plugins/zeph/skills/ui/SKILL.md) builds or restyles a UI, then reviews it against interface guidelines.
- [`doc`](plugins/zeph/skills/doc/SKILL.md) writes RFCs, design docs and runbooks with every claim traced to the code.
- [`interrogate`](plugins/zeph/skills/interrogate/SKILL.md) sends reviewers with different lenses to break a diff.

Skills use neutral terms, and [`docs/harness.md`](plugins/zeph/docs/harness.md) maps them to each harness.

## Install

Claude Code:

```sh
claude plugin marketplace add adarshba/zeph
claude plugin install zeph@zeph
```

Inside a session, `/plugin marketplace add adarshba/zeph` and `/plugin install zeph@zeph` do the same.

Codex, Cursor and other agents, skills only:

```sh
npx skills add adarshba/zeph
```

Then run `/zeph:setup-zeph` to pick models, and start real work with `/zeph:pilot`. Unsure which skill fits? Ask `/zeph:help`. The [plugin README](plugins/zeph/README.md) lists every skill.

Claude Code installs a cached copy. After you change a skill, run `claude plugin update zeph@zeph` and start a new session. While editing, `claude --plugin-dir plugins/zeph` loads the working copy directly.

## Layout

| Path | Holds |
|---|---|
| `plugins/zeph/skills/` | Skills, `/zeph:<name>` |
| `plugins/zeph/skills/pilot/playbooks/` | The playbooks `/zeph:pilot` routes to |
| `plugins/zeph/automations/benny/` | benny: production alert triage and incident RCA |
| `plugins/zeph/agents/` | Subagents: `pilot-agent`, `comment-sicko` |
| `plugins/zeph/docs/` | The guide and the harness map |
| `scripts/check.ts` | The repository check |

## Check

```sh
bun install
bun run check        # manifests, names, frontmatter, links, harness-neutral prose
bun run check:full   # plus the bundled script tests and a live routing smoke
```

Every PR passes `bun run check:full` before merge. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules.

## License

MIT. Files adapted from other projects keep their notices, listed in [THIRD_PARTY.md](THIRD_PARTY.md).

Built on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).
