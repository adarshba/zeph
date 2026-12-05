# Harness map

zeph skills name things in neutral terms, and this map covers Claude Code and Cursor. Read this file once per session, find your harness's column, and use its value wherever a skill uses the term on the left. `<zeph>` is the plugin folder that holds `skills/`, `automations/` and `docs/`. A term with no value in your column has no equivalent: put one line in your reply, `Skipped in <harness>: <step>. <reason>.`, then go on to the next step. When a later step needs what the skipped step made, leave a placeholder and name it in that line. Never pass a field or value the tool schema rejects.

A skills-only install (`npx skills add`) has no `<zeph>`: every skill folder, benny's included, sits beside `pilot/`, so read a `<zeph>` skill path as that sibling folder. It installs no agents or hooks either, and its commands take no `zeph:` prefix. For the delegate agent, spawn a general-purpose subagent whose brief starts by reading pilot's `SKILL.md`. For the cold-read subagent, spawn a general-purpose subagent with only the doc path. The comment reviewer has no equivalent.

## Tools

| Term in skills | Claude Code | Cursor |
| --- | --- | --- |
| spawn a subagent | `Agent` | `Task` |
| ask a multiple-choice question | `AskUserQuestion`. In `-p` mode it is absent, so ask in plain text. | `AskQuestion` |
| the todo list | `TodoWrite` if the session offers it. Otherwise keep the list in your reply and update it at each phase. | the todolist tool |
| run the **name** skill | `Read` `<zeph>/skills/<name>/SKILL.md` (benny: `<zeph>/automations/benny/skills/benny/SKILL.md`) and follow it. The `Skill` tool refuses most zeph skills. Tell the user to type `/zeph:<name>`. | `/<name>` |
| the **name** principle | `Read` `<zeph>/skills/pilot/principles/<name>.md`. | `Read` the same file |
| search files | `Grep`, `Glob`, or `Bash` with `rg` when the session has neither. | `Grep`, `Glob` |
| open a PR | The forge command the step gives, such as `gh pr create`. | the built-in PR tool, or the forge command |

## Subagents

| Term in skills | Claude Code | Cursor |
| --- | --- | --- |
| a general-purpose subagent | `subagent_type: "general-purpose"`. It keeps the session's MCP servers. | `subagent_type: generalPurpose` |
| the delegate agent | `subagent_type: "zeph:pilot-agent"` | `subagent_type: pilot-agent` |
| the comment reviewer | `subagent_type: "zeph:comment-sicko"` | `subagent_type: comment-sicko` |
| the cold-read subagent | `subagent_type: "zeph:cold-reader"`, `model` from the models rule's `judgment and prose` line. It starts without the `CLAUDE.md` files and rules that load at launch. | a read-only subagent given only the doc path |
| a read-only subagent | `subagent_type: "Explore"`. It keeps `Bash`, so the brief also says "do not edit files", and you check `git status` afterward. | `readonly: true` |
| an isolated subagent (own checkout) | `isolation: "worktree"`. Name the branch or commit it checks out. | `environment: "cloud"`, with `cloud_base_branch` for the branch |
| in the background | Omit. Subagents run in the background and notify you when they finish. | `run_in_background: true` |
| resume a subagent | `SendMessage` to the agent's id or name; its context is intact. | `resume` |
| attach files | List the paths in the brief. | `file_attachments` |

## Models

Skills write a model as `<model> <effort>`, such as `opus high`.

| Term in skills | Claude Code | Cursor |
| --- | --- | --- |
| `<model> <effort>`, such as `opus high` | `model: "opus"`, `effort: "high"`. `model` takes `opus`, `sonnet`, `haiku`, `fable`. | `claude-<model>-<version>-<effort>`, with `-fast` on Opus 5.5: `opus high` is `claude-opus-5-5-high-fast` |
| `inherit-parent`, `auto` | Run on the parent chat's model. A subagent takes the first of: the call's `model`, the agent definition's `model`, `CLAUDE_CODE_SUBAGENT_MODEL`, the parent's model. So omit `model` only when that variable is unset. When it is set, pass the parent's alias. | Omit `model` and spawn a general-purpose subagent. |
| the models rule | `~/.claude/rules/zeph-models.md`. Every new session loads it, so its role lines are already in context. If not, read it. A missing file or line means the skill's default. | `~/.cursor/rules/zeph-models.mdc`, with `alwaysApply: true` frontmatter |

## Paths

| Term in skills | Claude Code | Cursor |
| --- | --- | --- |
| the project skills folder | `.claude/skills/` | `.cursor/skills/` |
| the user skills folder | `~/.claude/skills/` | `~/.cursor/skills/` |
| the plugins folder, the plugin manifest | `~/.claude/plugins/`, `.claude-plugin/plugin.json` | `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` |
| always-on project rules | `CLAUDE.md`, or `AGENTS.md` when there is no `CLAUDE.md` | `.cursor/rules/*.mdc` with `alwaysApply: true` |
| always-on user rules | `~/.claude/CLAUDE.md`, and `~/.claude/rules/*.md` without `paths` frontmatter; both load at launch. A rule with `paths` loads only when the agent works with matching files. | User Rules in **Customize → Rules** |
| session transcripts | `~/.claude/projects/<slug>/<session>.jsonl`. The slug is the workspace path with each `/` and `.` changed to `-`. The newest `.jsonl` is the current session; `<session>/subagents/` holds its subagents. Read only this workspace's folder. | `~/.cursor/projects/<slug>/agent-transcripts/` |
| a worktree folder | `.claude/worktrees/` | `.cursor/worktrees/` |

## Features

| Term in skills | Claude Code | Cursor |
| --- | --- | --- |
| the loop command (re-check on a timer or event) | `/loop` | `/loop` |
| a background command (a shell command that keeps running while you work) | `Bash` with `run_in_background: true`; you are notified when it exits | a background terminal command |
| an event stream (a background command that wakes you on each line it prints) | `Monitor` with a long timeout; when it expires, re-arm the same command | a background terminal command; read its new output each turn |
| the scheduler (unattended, recurring runs) | `/schedule`. It runs in the cloud and cannot read local files. | Cursor Automations |
| a local poll (recurring runs on this machine) | `/loop <interval>` in a session left open | Cursor Automations, or `/loop` |
| plan mode | plan mode | Plan Mode |
| remote agents | `isolation: "remote"`, where the session offers it | cloud agents |
| the cleanup pass before a commit | `/simplify` | `/deslop` from the `cursor-team-kit` plugin |
| the app-driving skill | `/run` | `control-ui` or `control-cli` from `cursor-team-kit` |
| review bots | Bot comments on a PR, such as Bugbot's, are ordinary review threads. Skip a step that starts or configures a bot that the PR doesn't have. | Bugbot |

## setup

The models rule is the one rule zeph writes outside its own folder.

- **Claude Code.** The detected models are the `model` values the `Agent` tool schema lists, each with an effort from its `effort` values. Write each as `<model> <effort>`, such as `opus high`. Write `~/.claude/rules/zeph-models.md` with no frontmatter. Never put the role lines in `CLAUDE.md` or `AGENTS.md`.
- **Claude Code advisor setup.** `~/.claude/settings.json` holds `"model": "sonnet"`, `"advisorModel": "opus"` and `"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku"}`. A `model` passed on a spawn wins over that variable. The advisor is experimental, spends tokens at its own model's rate and is not offered by every provider. Models rule on a yes: `sonnet high` for every role except `swarm workers`, which is `haiku high`. Cursor has no equivalent.
- **Cursor.** The detected models are the slugs the `Task` tool accepts. Write `~/.cursor/rules/zeph-models.mdc` with `alwaysApply: true` frontmatter.
