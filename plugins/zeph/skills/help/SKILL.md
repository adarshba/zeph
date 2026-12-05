---
name: help
description: Guides users through zeph setup, /pilot, and picking the skill, playbook, or principle for a task. Type /help with a question.
disable-model-invocation: true
---

# Help

Read [the harness map](../pilot/references/harness.md) once per session before you follow this skill.

Answer the user's question about zeph, hand them a prompt they can send, and link the file the answer came from. For a help question, don't start the work. The user asked how, and a zeph run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use zeph to fix this bug", is not a help question. Read [`pilot`](../pilot/SKILL.md), do the work under it, and mention once that `/pilot` covers one task, so they start the next one with it.

This file maps questions to the skills and guide pages that hold the answers. Those files own the details. Read the file you route to before you quote it, and trust it when it disagrees with this map. The links here point into the installed plugin, so give the user the file's absolute path. A skills-only install has no plugin README and no guide, so read and link those at https://github.com/adarshba/zeph/tree/main/plugins/zeph instead.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with these options, then answer only the section they pick:

- Get set up
- Start a task with `/pilot`
- Pick a skill for a situation
- Fix a run that went wrong
- Make zeph my own

Check the state that changes the answer, and mention it only when it does:

- No models rule means `/setup` hasn't run for this user, so every role uses its default model.
- No `verify-*` skill or other app harness in the project means agents have no scripted way to drive the app. Mention `/verification-skill create` when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention `/formal-verification-skill create` when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention `/formal-verification-skill maintain` if the question touches that code.

When the model rule is missing and it matters, ask whether the user wants to pick a model for each role and a reasoning budget now. It matters when the user is new, the question is about setup or cost, or the answer depends on which models run. Ask at most once per chat. If the need is also unclear, ask both questions together. Offer two choices:

- Now: give them `/setup` to type, and answer their question too.
- Later: answer their question, and add one line saying every role keeps its default model until they run `/setup`.

## Get set up

1. Install with `/plugin marketplace add adarshba/zeph`, then `/plugin install zeph@zeph`.
2. Run [`/setup`](../setup/SKILL.md). It asks for a reasoning budget and writes the models rule, with the default model for each role unless the user asks for changes. The rule applies to new chats. Then it asks once about the optional extras: a verification skill, a formal verification skill, an automation scan and the advisor setup. An extra changes nothing without a yes.
3. Start a real task with `/pilot`, a goal, and a check that can pass or fail.

On a Claude Code plugin install, hooks run from the first session: a stuck-loop guard that may spend a small model call, and tool pruning that proposes deny rules and writes none until the user applies them.
Turn them off for every repository with `~/.tokeneconomizer/bin/te config set --global loopguard=off` and `~/.tokeneconomizer/bin/te config set --global toolprune=off`.

Skills wait for the user to type them. Only `/setup` and `/failure-map` also load from the user's words. The [README](../../README.md) and [guide page 1](../../docs/guide/01-setup.md) have the details. Offer to word their first prompt with them, per [`references/prompting.md`](references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. zeph spends extra tokens on subagents and review panels. Rerun `/setup` and pick a smaller budget or cheaper models. A role set to `auto` or `inherit-parent` runs on the chat's model, which saves tokens when the chat runs on Auto or a cheaper model. A shorter panel list runs fewer subagents, one for each entry. Save `/pilot` for work that needs rigor.

Skills use neutral terms, and the [harness map](../pilot/references/harness.md) translates each one for the harnesses it has a column for. A step with no equivalent there is skipped with a one-line note. Claude Code prefixes commands, such as `/zeph:pilot`.

## Start a task with `/pilot`

`/pilot` matches the task to a playbook, copies the playbook's steps into the todo list, and runs the other skills as the steps need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the playbook would keep. Read [`references/prompting.md`](references/prompting.md) before you help word one. [Guide page 2](../../docs/guide/02-pilot.md) has examples.

`/pilot` stays on for one task:

- `/pilot` attaches the skill to one message. It fades as the chat moves on.
- Start each new task with `/pilot` to keep it on.

Mid-chat, "new task" makes the mode match a fresh playbook. `/pilot` already uses the delegate agent for the subagents its playbook steps spawn. To get the same style from a subagent of your own, spawn it as the delegate agent.

## Pick a skill

The default answer is `/pilot`, which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`/pilot`](../pilot/SKILL.md) |
| Triage a production alert and draft the verdict for its thread | `/benny` |
| Write the RCA for an incident | `/benny incident` |
| Set benny up, or change its environment file | `/benny setup` |
| Check that the agent understood their goal and the problem before it starts | [`/in-your-own-words`](../in-your-own-words/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`/sharpen`](../sharpen/SKILL.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`/sharpen reframe`](../sharpen/SKILL.md) |
| Know how code works now, or where new code should live | [`/how`](../how/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`/why`](../why/SKILL.md) |
| Understand a change or subsystem, explained plainly | [`/teach`](../teach/SKILL.md) |
| Catch up on their own recent work on a topic | [`/recall`](../recall/SKILL.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`/ketchup`](../ketchup/SKILL.md) |
| Catch up like `/ketchup`, in a short subtitled video of slides, with the waiting calls as text under it | [`/ketchup video`](../ketchup/SKILL.md) |
| Know what a small diff could break outside itself | [`/blast-radius`](../blast-radius/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`/architect`](../architect/SKILL.md) |
| Map every exit of an endpoint, webhook, or handler, with the status, severity, and log line each emits, before writing or reviewing it | [`/failure-map`](../failure-map/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`/arena`](../arena/SKILL.md) |
| Run parallel checks over slices, or race workers, as isolated subagents | [`/swarm`](../swarm/SKILL.md) |
| Have reviewers with different lenses try to break a diff | [`/interrogate`](../interrogate/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`/tdd`](../tdd/SKILL.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`/typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/no-comments`](../no-comments/SKILL.md) |
| Clean AI tells out of prose | [`/unslop`](../unslop/SKILL.md) |
| Write a whole RFC, design doc, architecture write-up, or runbook, grounded in the code, with no open questions | [`/doc`](../doc/SKILL.md) |
| Hold prose to a standard: docs, a README, a PR description, or a commit message | [`/technical-writing`](../technical-writing/SKILL.md) |
| Hear the last reply again in plain words | [`/bro`](../bro/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/verification-skill create`](../verification-skill/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`/verification-skill maintain`](../verification-skill/SKILL.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`/formal-verification-skill create`](../formal-verification-skill/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`/formal-verification-skill maintain`](../formal-verification-skill/SKILL.md) |
| Show a TLA+ model or a Lean 4 proof as Mermaid charts, with the shortest path to each rule break or unproven gap | [`/statechart`](../statechart/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`/benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/pilot`](../pilot/SKILL.md), which takes the [Figure it out playbook](../pilot/playbooks/figure-it-out.md) |
| Keep a decision log during a run, and review it afterward | [`/show-me-your-work`](../show-me-your-work/SKILL.md) |
| Pick a model for each role and a reasoning budget | [`/setup`](../setup/SKILL.md) |
| Turn their own working habits into a personal mode skill | [`/automate-me`](../automate-me/SKILL.md) |
| Turn what a finished task taught into skill edits | [`/reflect`](../reflect/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`/correct`](../correct/SKILL.md) |
| Find their way around zeph | `/help` |
| Build or restyle a UI with a deliberate visual direction, or review one for UI or accessibility issues | [`/ui`](../ui/SKILL.md) |
| Shape a React component's API | `vercel-composition-patterns`. It ships outside zeph: `npx skills add vercel-labs/agent-skills --skill vercel-composition-patterns` |

benny is the one skill the plugin keeps outside this folder. The [harness map](../pilot/references/harness.md) gives its path.

If a skill directory next to this one is missing from the table, read its frontmatter and route by its description.

Close calls:

- `/how` explains what the code does. `/why` explains the reasons. `/teach` runs one or both and explains the result plainly.
- `/arena` gives every worker the same brief and merges the best parts. `/swarm` splits work into slices or a race and returns one report.
- `/interrogate` reviews the diff. `/blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/recall` rebuilds context across recent chats. `/ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- The Figure it out playbook designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.

Not in zeph:

- The cleanup pass before a commit and the app-driving skill ship outside zeph. The harness map names them.
- The loop command comes from the harness. The harness map names it.
- zeph has no `/orchestrate` skill. If the slash menu shows `/orchestrate`, another plugin provides it.

## Playbooks and principles

Playbooks are step lists inside `/pilot`, not skills, so they have no slash command. Inside `/pilot`, describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs Babysit. It drives the PR to merge-ready and stops there. It doesn't merge unless the user asks to merge, land, or ship.
- "land the stack" runs Shipping.
- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "full autopilot on this queue" runs Autopilot-full. "autopilot, don't merge" runs Autopilot-stack.
- "run the eval playbook" runs Eval.
- "figure it out" runs Figure it out.

Without `/pilot`, a phrase such as "babysit this pr" can start the harness's own skill for the same job instead. The Playbooks section of [`pilot`](../pilot/SKILL.md) lists every playbook. [Guide page 6](../../docs/guide/06-verify-and-ship.md) covers opening, babysitting, and landing a PR.

zeph has no planning skill. The harness's plan mode works alongside it. For work that spans phases or stacked PRs, asking `/pilot` for a plan runs the [Multi-phase plan playbook](../pilot/playbooks/multi-phase-plan.md), which writes the plan and doesn't implement it. For a design question, the Prototype playbook or `/architect` settles it in code first.

Principles are one-rule files in [pilot's `principles/` folder](../pilot/principles/) that `/pilot` reads and cites in its replies. The user rarely invokes one. They steer with the names instead, as in "apply prove it works. show me the real output." They have no slash command. [Guide page 8](../../docs/guide/08-principles.md) lists them.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The mode stopped applying after a few turns | Start each task with `/pilot`. |
| A question got treated as the next step of the last task | Say "new task", or say the turn doesn't need the mode. |
| A new model choice had no effect | The rule from `/setup` applies to new chats. Start one. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| A skill didn't load on its own | Only `/setup` and `/failure-map` load from the user's words. The others load when the user types them or when `/pilot` runs them, and it doesn't run every skill. |
| Parallel agents overwrote each other | Give each agent its own worktree, or run them as isolated subagents, which each get their own checkout. |
| An overnight run moved but finished nothing | `/loop` needs a check that can pass or fail, not a duration. See [guide page 7](../../docs/guide/07-overnight.md). |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-it-works principle. |

For a run that drifts, [`references/prompting.md`](references/prompting.md) has one-line steers. [Guide page 10](../../docs/guide/10-recipes-and-pitfalls.md) has more pitfalls and the recipes worth copying.

## Make zeph my own

- [`/automate-me`](../automate-me/SKILL.md) drafts a personal mode skill from the user's own history, to use alongside `/pilot`.
- [`/reflect`](../reflect/SKILL.md) after a session turns its lessons into skill edits the user approves.
- `/pilot write a skill for <workflow>` runs the authoring playbook. The eval playbook tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

[Guide page 9](../../docs/guide/09-make-it-yours.md) covers each of these.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`references/recipes.md`](references/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
