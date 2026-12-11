---
name: setup
description: Set up zeph. Pick a reasoning budget, write the rule that sets zeph's model per role, then offer optional extras. Use for /setup, "set up zeph", "configure zeph models", "zeph budget", or changing zeph's model choices.
---

# Setup

A **name** skill is `../<name>/SKILL.md` from this folder: read it and follow it, since the `Skill` tool refuses most zeph skills.

Write the models rule, `~/.claude/rules/zeph-models.md`, which every new session loads and which sets zeph's model per role. It is the one file zeph writes outside its own folder.

## Steps

### 1. Detect available models

The models are the `model` values the `Agent` tool schema lists, each with an effort from its `effort` values. If you cannot detect any, ask the user to paste the models they have access to. Write each as `<model> <effort>`, such as `opus high`. Never write a real model you have not confirmed is available. The aliases `inherit-parent` and `auto` are always valid even though they are not detected models.

### 2. Load current state

The default role-to-model mapping is the rule shape shown in step 4 below. If the models rule already exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from those defaults. A line whose role is not in step 4, such as `hardest tasks`, `architect runners`, `reflect tooling`, or `why investigators`, is from a retired role. Drop it.

### 3. Ask for the budget

Ask one question with `AskUserQuestion`, or in plain text when it is absent, as in `-p` mode, unless the request already names a budget. Offer these three options with these exact labels, and name the current budget when the rule records one. With no rule, say that `large` matches the skill defaults.

- `large — high reasoning`
- `medium — medium reasoning`
- `small — low reasoning`

Build the working table from the skill defaults, and on a re-run keep any role you changed by family, list, or alias (`inherit-parent`, `auto`). Families are the ones Phase A of the **arena** skill defines, so Fable is its own family. Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Every default is at `high`, and each budget label names where it lands. Set the effort of every real model in the role, panel entries included, to the role's target. The effort is the last word. If the result is not a detected model, use the same family's detected model with the highest effort at or below the target, else mark the role as needing a choice. `inherit-parent` and `auto` do not change. So `medium` turns `opus high` into `opus medium`, and `small` turns it into `opus low`.

Take every role from that table. Don't ask the user to confirm roles one by one. Apply the changes they asked for, and ask only about a role marked as needing a choice. For a change, offer the detected models at `xhigh` or below plus `inherit-parent` and `auto` (both mean: this role runs on the parent chat model). For panel roles (arena runners, interrogate reviewers) the value is a list, and one subagent runs per entry, alias entries included, so the list length sets the count. `arena cross-judge pool` is also a list, but Arena runs one judge. It tries the values in list order, so order it by preference. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

Every real model written must be in the detected set and at `xhigh` or below. `inherit-parent` and `auto` always pass. If a chosen real model is not available, stop and ask again.

### 4. Write the rule

Write the models rule with no frontmatter, the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels pilot uses. Overwrite the whole file so re-runs stay idempotent. Never put the role lines in `CLAUDE.md` or `AGENTS.md`. Shape:

```
# zeph model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model, in a general-purpose subagent with `model` omitted, or the parent's alias when `CLAUDE_CODE_SUBAGENT_MODEL` is set. Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (high)
feature, refactoring: opus high
bug-fix: opus high
perf-issue: opus high
hillclimb: opus high
judgment and prose: opus high
arena runners: opus high, opus high, opus high
arena cross-judge pool: opus high
swarm workers: opus high
verification: opus high
cold read: opus high
comment review: opus high
interrogate reviewers: opus high, opus high, opus high
```

### 5. Show the result

Show every role with its model, and each line step 2 dropped. Say the rule applies to new sessions, and that they can name any role to change. Don't wait for an answer. If they name one later, rewrite the rule.

### 6. State what runs in the background

Say this once. It is a statement, not a question.

> zeph's hooks run from your first session. A stuck-loop guard may spend a small model call, and tool pruning proposes deny rules but writes none until you apply them. Turn them off for every repository with `~/.tokeneconomizer/bin/te config set --global loopguard=off` and `~/.tokeneconomizer/bin/te config set --global toolprune=off`.

### 7. Offer the optional extras

Ask one multiple-choice question that allows several picks: "want the optional extras?" List only the extras that apply, each with its one line, and a "none" option. Run what the user picks, in this order. An extra they didn't pick changes nothing, and nothing here changes without a yes.

| Extra | List it when | One line for the user |
| --- | --- | --- |
| Verification skill | the project has no `verify-*` skill or other harness that drives the real app | agents drive your app the way a user does and prove changes work |
| Formal verification | no project skill runs a model checker, a proof or another verifier | agents prove one key property in every case in scope, not only the tested ones |
| Automation scan | always | a read-only list of hooks, skills, subagents and MCP servers that would pay off here |
| Advisor setup | the three advisor settings differ from the ones below | a cheaper main model with a stronger advisor |

The advisor setup is three keys in `~/.claude/settings.json`: `"model": "sonnet"`, `"advisorModel": "opus"` and `"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku"}`. A `model` passed on a spawn wins over that variable. Before you ask about it, read the three current values and show them beside these, and say that the advisor is experimental, spends tokens at its own model's rate and is not offered by every provider. Read only those keys, because settings files can hold secrets.

- **Verification skill.** Run the **verification-skill** skill in create mode.
- **Formal verification.** Run the **formal-verification-skill** skill in create mode.
- **Automation scan.** Read the repo's scripts, CI, docs and repeated manual steps. Report at most two suggestions per category, for hooks, skills, subagents and MCP servers. Tie each one to something you found, with its path. Skip a category with no signal. Write no file, setting or config.
- **Advisor setup.** Change only those three keys, and rewrite the models rule with `sonnet high` for every role except `swarm workers`, which is `haiku high`.
