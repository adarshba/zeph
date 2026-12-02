# Set up zeph

In this page you install the plugin, pick which models zeph uses, and run your first task. Setup is one command plus a short conversation.

## Install the plugin

In Claude Code, run:

```text
/plugin marketplace add <path to the zeph repository>
/plugin install zeph@zeph
```

Claude Code prefixes plugin commands, so each command in this guide takes a `zeph:` prefix there, such as `/zeph:setup-zeph`. The [harness map](../harness.md) covers the other differences between harnesses.

## Pick your models

Run:

```text
/setup-zeph
```

[`/setup-zeph`](../../skills/setup-zeph/SKILL.md) detects the models you have access to, asks for a reasoning budget, shows you each role (code delegates, judgment, the review panels), and asks what you want. Answer the questions. It writes the models rule, a small rule every zeph skill reads.

The defaults are the same as the `large` budget. Every role runs on Opus at `high` reasoning, and no role runs above `xhigh`. Fable runs only when you name it for a task. `medium` lowers each role one level and `small` lowers it two, and both spend fewer tokens.

You only override what you care about. A role with no line in the rule keeps the skill's default. To restore a default, delete that role's line. A rerun of `/setup-zeph` keeps any role whose model differs from the default. When a default changes, a rule written before the change still pins the old value. Delete that role's line to pick up the new default.

You might be wondering what happens if you use Auto. Set a role to `inherit-parent` or `auto` and zeph omits the subagent `model` field, so the subagent inherits your parent chat model. Both values mean the same thing, and neither is a model slug. For a panel role the value is a list, and one subagent runs per entry, so the list length sets the panel size. Setup also configures `swarm workers`, the default model for every `/swarm` worker unless a race names a model for each arm.

## Accept the verification offers, or don't

At the end of setup, `/setup-zeph` looks for a way to prove app behavior in your project, either a `verify-*` skill or an existing harness. If it finds neither, it offers once to generate one with [`/create-verification-skill`](../../skills/create-verification-skill/SKILL.md).

Say yes and it writes `verify-<app>/` in the project skills folder, a project-local skill that teaches agents to drive your app the way a user does. It proves the skill works once before handing it over. Say no and setup moves on. You can run `/create-verification-skill` yourself any time. [Verify and ship](./06-verify-and-ship.md#create-a-project-verification-skill) covers it in depth.

If you're new to zeph, say yes. An agent that can check its own work keeps going until the check passes. An agent that can't hands every result back to you to check by hand. Of everything in this guide, the verification skill pays off the most.

Then setup offers once to generate a formal verification skill with [`/create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), unless the project already has one. Tests check the cases someone thought to write. A formal verification skill checks one key property of your code, such as "a job never runs twice at once", in every case within a stated scope. Say yes when your code has concurrency, retries, a state machine, or a parser, where a bug is costly and tests rarely reach the case that breaks. Otherwise say no, and run it later if that changes. [Verify and ship](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill) covers it.

After setup, start a new chat. The model rule applies to new sessions.

## Keep the cost in check

zeph spends extra tokens on subagents and review panels. That's the price of the rigor. To spend fewer:

- Rerun `/setup-zeph` and pick a smaller reasoning budget or cheaper models. A strong model in the main chat with cheaper, faster models in the code roles is a good split.
- Set a role to `auto` or `inherit-parent` so it runs on the chat's own model.
- Shorten a panel list. Each entry runs one subagent.
- Save `/pilot` for work that needs rigor. A small, obvious edit doesn't.

## Run your first task

Pick something real but small, and describe it the way you'd describe it to a colleague:

```text
/pilot add a --json flag to this command. text output stays byte-identical. verify both.
```

Watch the todo list. Its first items are the matched playbook's steps copied in, the Feature playbook for this prompt.

From here you can type normal follow-ups. To keep `/pilot` on for the whole chat, start it as a persistent mode where your harness has one. A persistent mode stays in context on every turn until you exit it. A plain invocation attaches the skill to one message, and it fades as the chat moves on.

Next: [Route work through `/pilot`](./02-pilot.md).
