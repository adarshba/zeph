# zeph

[![check](https://github.com/adarshba/zeph/actions/workflows/check.yml/badge.svg)](https://github.com/adarshba/zeph/actions/workflows/check.yml)

One skill set for Claude Code and Cursor. A router, `/zeph:pilot`, picks a playbook for your task, and every change gets proven before it's called done.

## Start here

After [installing](#install), you need three commands:

| Command | Use it to |
|---|---|
| `/zeph:pilot` | do a task |
| `/zeph:help` | ask what to type |
| `/zeph:setup` | pick your models, once |

Say what you want, and what done looks like:

```text
/zeph:pilot the export button downloads an empty file. fix it. done means a failing test now passes.
/zeph:pilot add a --json flag to status. done means the text output is unchanged.
/zeph:pilot why is the nightly job slow? change nothing. done means you name the slow step and its time.
/zeph:pilot check on pr 123. done means ci is green and every comment has a reply.
/zeph:pilot write an rfc for moving sessions to redis. done means it has no open questions.
```

Every other skill is pilot's toolbox. It picks one up when a step needs it, so you don't have to learn them.

- **You need** Python 3.10+ for the hooks, `gh` for the PR playbooks and `bun` for the GitHub PR watcher.
- **In the background**, on Claude Code only, [hooks](#background-hooks) watch for stuck loops, which can cost a small model call, and propose tool deny rules.
- **Other agents** drop the `zeph:` prefix.

![zeph's pilot fixing a failing test](docs/demo.gif)

A real run: pilot picks the bug-fix playbook, fixes an off-by-one, tests go 2/3 → 3/3.

A few skills you won't find elsewhere:

- [`benny`](plugins/zeph/automations/benny/README.md) triages a production alert and writes the RCA.
- [`failure-map`](plugins/zeph/skills/failure-map/SKILL.md) maps every exit of an endpoint, with its status, severity and log line, before you write it.
- [`ui`](plugins/zeph/skills/ui/SKILL.md) builds, cleans up or restyles a UI, then reviews it against interface guidelines.
- [`doc`](plugins/zeph/skills/doc/SKILL.md) writes RFCs, design docs and runbooks with every claim traced to the code.
- [`interrogate`](plugins/zeph/skills/interrogate/SKILL.md) sends reviewers with different lenses to break a diff.

Skills use neutral terms, and [`harness.md`](plugins/zeph/skills/pilot/references/harness.md) maps them to Claude Code and Cursor.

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

A skills-only install copies the skill folders and nothing else. It has no background hooks, no `te` command line, no `pilot-agent`, `comment-sicko` or `cold-reader` subagent, no `zeph:` prefix, no guide and no plugin README, so the guide links in `/help` don't resolve there. The harness map covers Claude Code and Cursor only; Codex and other agents get the skills with no map of their terms.

The [plugin README](plugins/zeph/README.md) lists every skill.

Claude Code installs a cached copy. After you change a skill, run `claude plugin update zeph@zeph` and start a new session. While editing, `claude --plugin-dir plugins/zeph` loads the working copy directly.

## Layout

| Path | Holds |
|---|---|
| `plugins/zeph/skills/` | Skills, `/zeph:<name>` |
| `plugins/zeph/skills/pilot/playbooks/` | The playbooks `/zeph:pilot` routes to |
| `plugins/zeph/automations/benny/` | benny: production alert triage and incident RCA |
| `plugins/zeph/agents/` | Subagents: `pilot-agent`, `comment-sicko`, `cold-reader` |
| `plugins/zeph/docs/` | The guide |
| `plugins/zeph/hooks/`, `plugins/zeph/scripts/`, `plugins/zeph/lib/` | TokenEconomizer's hooks, launchers and vendored package |
| `scripts/check.ts` | The repository check |
| `tests/statechart/` | Tests for the statechart scripts |

## Configuration

Anything that names real systems lives outside the repository, in `~/.config/zeph/`. Each file is optional; skills fall back to the repo's own conventions without it.

| File | Holds |
|---|---|
| `benny.md` | Alert channel, topology and data sources, written by `/zeph:benny setup` |
| `pr.md` | PR house format, forges and single-commit repositories |
| `docs.md` | Where each kind of doc is published |
| `api.md` | Log store, API spec and status rules for `failure-map` |
| `deny.txt` | Terms `bun run check` refuses to find in the repository |

## Background hooks

On Claude Code, zeph also runs [TokenEconomizer](https://github.com/microsoft/TokenEconomizer)'s hooks (MIT). They guard against stuck loops and propose tool deny rules that you apply yourself. A turn that looks stuck costs a small model call. Learning repo facts is off by default. State is in `~/.tokeneconomizer`. What each one does, and how to turn it off, is in the [plugin README](plugins/zeph/README.md#background-hooks-tokeneconomizer). Do not also install the standalone tokeneconomizer plugin.

## Check

```sh
bun install
bun run check        # manifests, names, frontmatter, links, harness-neutral prose, deny list, the two READMEs
bun run check:full   # plus the bundled script tests, the TokenEconomizer hook and a live routing smoke
```

Every PR passes `bun run check:full` before merge. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules.

## License

MIT. Files adapted from other projects keep their notices, listed in [THIRD_PARTY.md](THIRD_PARTY.md).

Built on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).
