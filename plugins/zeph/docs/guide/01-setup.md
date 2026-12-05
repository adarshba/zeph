# Set up zeph

In this page you install the plugin, pick which models zeph uses, and run your first task. Setup is one command plus a short conversation.

## Install the plugin

In Claude Code, run:

```text
/plugin marketplace add adarshba/zeph
/plugin install zeph@zeph
```

Claude Code prefixes plugin commands, so each command in this guide takes a `zeph:` prefix there, such as `/zeph:setup`. The [harness map](../../skills/pilot/references/harness.md) lists the other differences for the harnesses it has a column for.

## Pick your models

Run:

```text
/setup
```

[`/setup`](../../skills/setup/SKILL.md) detects the models you have access to and asks one thing, your reasoning budget. It writes the models rule, a small rule every zeph skill reads, with the default model for each role (code delegates, judgment, the review panels). Then it shows you the roles. To change one, say which, as in `use haiku for swarm workers`.

The defaults are the same as the `large` budget. Every role runs on Opus at `high` reasoning, and no role runs above `xhigh`. Fable runs only when you name it for a task. `medium` lowers each role one level and `small` lowers it two, and both spend fewer tokens.

You only override what you care about. A role with no line in the rule keeps the skill's default. To restore a default, delete that role's line. A rerun of `/setup` keeps any role whose model differs from the default. When a default changes, a rule written before the change still pins the old value. Delete that role's line to pick up the new default.

You might be wondering what happens if you use Auto. Set a role to `inherit-parent` or `auto` and its subagent runs on your parent chat model. The [harness map](../../skills/pilot/references/harness.md) says how. Both values mean the same thing, and neither is a model slug. For a panel role the value is a list, and one subagent runs per entry, so the list length sets the panel size. Setup also configures `swarm workers`, the default model for every `/swarm` worker unless a race names a model for each arm.

## Pick the optional extras, or don't

After the roles, setup on Claude Code tells you what [runs in the background](../../README.md#background-hooks-tokeneconomizer) and how to turn it off. Then it asks one question, "want the optional extras?" Pick any, or none. An extra you don't pick changes nothing.

| Extra | What you get |
|---|---|
| Verification skill | agents drive your app and prove changes work |
| Formal verification skill | agents prove one key property of your code |
| Automation scan | a read-only list of hooks, skills, subagents and MCP servers worth adding |
| Advisor setup | a cheaper main model with a stronger advisor, where your harness has one |

Setup lists the verification skills only when your project doesn't have one yet.

The verification skill comes from [`/verification-skill create`](../../skills/verification-skill/SKILL.md). It writes `verify-<app>/` in the project skills folder, a project-local skill that teaches agents to drive your app the way a user does. It proves the skill works once before handing it over. You can run `/verification-skill create` yourself any time. [Verify and ship](./06-verify-and-ship.md#create-a-project-verification-skill) covers it in depth.

If you're new to zeph, pick it. An agent that can check its own work keeps going until the check passes. An agent that can't hands every result back to you to check by hand. Of everything in this guide, the verification skill pays off the most.

The formal verification skill comes from [`/formal-verification-skill create`](../../skills/formal-verification-skill/SKILL.md). Tests check the cases someone thought to write. A formal verification skill checks one key property of your code, such as "a job never runs twice at once", in every case within a stated scope. Pick it when your code has concurrency, retries, a state machine, or a parser, where a bug is costly and tests rarely reach the case that breaks. Otherwise skip it, and run it later if that changes. [Verify and ship](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill) covers it.

After setup, start a new chat. The model rule applies to new sessions.

## Keep the cost in check

zeph spends extra tokens on subagents and review panels. That's the price of the rigor. To spend fewer:

- Rerun `/setup` and pick a smaller reasoning budget or cheaper models. A strong model in the main chat with cheaper, faster models in the code roles is a good split.
- Set a role to `auto` or `inherit-parent` so it runs on the chat's own model.
- Shorten a panel list. Each entry runs one subagent.
- Save `/pilot` for work that needs rigor. A small, obvious edit doesn't.

## Run your first task

Pick something real but small, and describe it the way you'd describe it to a colleague:

```text
/pilot add a --json flag to this command. text output stays byte-identical. verify both.
```

Watch the todo list. Its first items are the matched playbook's steps copied in, the Feature playbook for this prompt.

From here you can type normal follow-ups. `/pilot` attaches the skill to one message, and it fades as the chat moves on, so start each new task with it.

Next: [Route work through `/pilot`](./02-pilot.md).
