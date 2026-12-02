# zeph

A personal agent toolkit: skills, playbooks and subagents for rigorous engineering work, packaged as a plugin. Skills use neutral terms, and [`docs/harness.md`](plugins/zeph/docs/harness.md) maps them to Claude Code and Cursor.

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

Every PR passes `bun run check:full` before merge.
