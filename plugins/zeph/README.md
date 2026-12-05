# zeph

[![check](https://github.com/adarshba/zeph/actions/workflows/check.yml/badge.svg)](https://github.com/adarshba/zeph/actions/workflows/check.yml)

if you want to go fast, go deep first. zeph is one skill set for claude code, codex and any other agent harness. a router, [`/pilot`](./skills/pilot/SKILL.md), picks a playbook for your task, and every change gets proven before it's called done.

## start here

after [installing](#install), you need three commands:

| command | use it to |
|---|---|
| [`/zeph:pilot`](./skills/pilot/SKILL.md) | do a task |
| [`/zeph:help`](./skills/help/SKILL.md) | ask what to type |
| [`/zeph:setup`](./skills/setup/SKILL.md) | pick your models, once |

say what you want, and what done looks like:

```
/zeph:pilot the export button downloads an empty file. fix it. done means a failing test now passes.
/zeph:pilot add a --json flag to status. done means the text output is unchanged.
/zeph:pilot why is the nightly job slow? change nothing. done means you name the slow step and its time.
/zeph:pilot check on pr 123. done means ci is green and every comment has a reply.
/zeph:pilot write an rfc for moving sessions to redis. done means it has no open questions.
```

every other skill is pilot's toolbox. it picks one up when a step needs it, so you don't have to learn them.

- **you need** python 3.10+ for the hooks, `gh` for the pr playbooks and `bun` for the github pr watcher.
- **in the background**, on claude code only, [hooks](#background-hooks-tokeneconomizer) watch for stuck loops, which can cost a small model call, and propose tool deny rules.
- **other agents** drop the `zeph:` prefix.

![zeph's pilot fixing a failing test](../../docs/demo.gif)

a real run: pilot picks the bug-fix playbook, fixes an off-by-one, tests go 2/3 → 3/3.

a few skills you won't find elsewhere:

- [`/benny`](./automations/benny/README.md) triages a production alert and writes the rca.
- [`/failure-map`](./skills/failure-map/SKILL.md) maps every exit of an endpoint, with its status, severity and log line, before you write it.
- [`/ui`](./skills/ui/SKILL.md) builds, cleans up or restyles a ui, then reviews it against interface guidelines.
- [`/doc`](./skills/doc/SKILL.md) writes rfcs, design docs and runbooks with every claim traced to the code.
- [`/interrogate`](./skills/interrogate/SKILL.md) sends reviewers with different lenses to break a diff.

## install

claude code:

```bash
claude plugin marketplace add adarshba/zeph
claude plugin install zeph@zeph
```

codex and other agents, skills only:

```bash
npx skills add adarshba/zeph
```

claude code installs a cached copy, so after you change zeph, run `claude plugin update zeph@zeph` and start a new session.

skills use neutral terms, and the [harness map](./docs/harness.md) translates each one for every supported harness. a step with no equivalent in your harness is skipped with a one-line note. claude code prefixes plugin commands, so `/pilot` is `/zeph:pilot`.

**fearless parallelism.** when you can go deep on one agent and trust it to write good, verifiable code, you can parallelize with confidence. start multiple agents with `/pilot` and trust that they'll apply rigorous engineering principles to their work.

**any model.** you pick the model for each role, and review panels give each seat a different lens.

## get started

two steps:

1. run [`/setup`](./skills/setup/SKILL.md) and pick a reasoning budget. change a model only if you want to.
2. use [`/pilot`](./skills/pilot/SKILL.md) whenever you're doing anything that requires rigor.

new here? the [zeph guide](./docs/guide/README.md) walks you through a first real task, from setup and prompting through verification and overnight runs. stuck, or unsure which skill fits? ask [`/help`](./skills/help/SKILL.md).

that's it. the other skills are situational, and the mode skill uses them for you as needed. out of the box, code delegates (feature, refactoring, bug fix, perf, hillclimb), prose, and judgment go to opus at high effort, and no role runs above xhigh. fable runs only when you name it. the default panel is three opus seats with different lenses. [`/setup`](./skills/setup/SKILL.md) changes any of it.

## usage

use [`/pilot`](./skills/pilot/SKILL.md) at the start of a task. it reads your request, picks from a set of playbooks, and runs the other skills as the steps need them.

pick `/pilot` from the `/` menu before you type your task, so the harness attaches the skill to the message.

### just use [`/pilot`](./skills/pilot/SKILL.md)

this skill is the main shortcut. i use it whenever i need the agent to do rigorous engineering work. it comes with twenty-two playbooks:

```
/pilot this pr has a subtle bug where the scroll drifts every 750ms even when idle. repro
first, then fix and verify.
```

```
/pilot i'm going to bed. land the stack even if ci flakes. i want everything merged by
morning.
```

<details>
<summary>the twenty-two playbooks</summary>

| playbook | for |
|---|---|
| [investigation](./skills/pilot/playbooks/investigation.md) | a read-only question. how does x work, why was y built this way, are we sure. |
| [bug fix](./skills/pilot/playbooks/bug-fix.md) | reproduce a defect, root-cause it, and fix with runtime evidence. |
| [perf](./skills/pilot/playbooks/perf-issue.md) | trace a measured slowness and improve it against a baseline. |
| [hillclimb](./skills/pilot/playbooks/hillclimb.md) | sustained, scientific improvement of one metric against a target, looping hypotheses with before/after measurement and one commit per accepted win. |
| [runtime forensics](./skills/pilot/playbooks/runtime-forensics.md) | diagnose a live symptom (leak, idle-cpu spin, glitch) from instrumentation. |
| [trace forensics](./skills/pilot/playbooks/trace-forensics.md) | diagnose a captured profiling artifact (cpuprofile, trace, spindump, heap snapshot). |
| [feature](./skills/pilot/playbooks/feature.md) | new or changed behavior, built from a named data shape. |
| [refactoring](./skills/pilot/playbooks/refactoring.md) | a behavior-preserving change to structure or shape. |
| [prototype](./skills/pilot/playbooks/prototype.md) | a throwaway sketch to make a design or behavioral decision cheaply, or to settle an empirical fork by observing it. |
| [visual parity](./skills/pilot/playbooks/visual-parity.md) | pixel-exact ui equivalence between two implementations. |
| [authoring a skill](./skills/pilot/playbooks/authoring-a-skill.md) | writing or editing a SKILL.md. |
| [eval](./skills/pilot/playbooks/eval.md) | test how a skill or prompt change affects agent behavior, blinded. |
| [babysit](./skills/pilot/playbooks/babysit.md) | zeph's pr watcher. drive a pr or a stack to merge-ready: conflicts, review threads, ci. |
| [shipping](./skills/pilot/playbooks/shipping.md) | independently verify a green stack, then land the contiguous verified run bottom-up through github by default or origin when available. |
| [autonomous run](./skills/pilot/playbooks/autonomous-run.md) | drive a long task to completion without stopping. |
| [autopilot-full](./skills/pilot/playbooks/autopilot-full.md) | run independent prs to merged with one owner per pr. a swarm verifies each code-ready head, and every later change to the patch gets a fresh check. |
| [autopilot-stack](./skills/pilot/playbooks/autopilot-stack.md) | autopilot-full without the merge. build and verify prs for the operator to review and land, stacking a pr only on a pr it builds on. |
| [session pickup](./skills/pilot/playbooks/session-pickup.md) | resume or take over a prior agent's in-flight work. |
| [pause safely](./skills/pilot/playbooks/pause-safely.md) | suspend in-flight work cleanly so it can be resumed later. |
| [multi-phase plan](./skills/pilot/playbooks/multi-phase-plan.md) | work that spans phases or stacked PRs. |
| [worktree cleanup](./skills/pilot/playbooks/worktree-cleanup.md) | reclaim disk by pruning merged or abandoned worktrees and stale ios simulators, safety-gated. |
| [opening a pr](./skills/pilot/playbooks/opening-a-pr.md) | open a ready pr from small ordered commits with a conventional commits title, and the repo's pr template or a briefing-style body. invoked at the end of every other playbook. |

</details>



when invoked it:

1. matches your task to a [playbook](./skills/pilot/playbooks/) and opens a todo list whose first items are its steps, copied in verbatim.
2. routes to the other skills as the steps fire.
3. writes unslopped replies framed for the consumer and the maintainer.

the full rules and playbooks live in [`skills/pilot/SKILL.md`](./skills/pilot/SKILL.md).

a [`/pilot`](./skills/pilot/SKILL.md) invocation attaches it to one message, so start each new task with it.

[`/pilot`](./skills/pilot/SKILL.md) works extremely well with the loop command. you can make your harness work for many hours without sacrificing rigor.

## skills

[`/pilot`](./skills/pilot/SKILL.md) runs most of these for you when a step needs them (`why`, `architect`, `failure-map`, `arena`, `swarm`, `interrogate`, `unslop`, `no-comments`, `technical-writing`, `tdd`, and the principles). the table below is for when you want one directly:

```
/how do we cancel runs? do we have an n+1 when we look up every run to cancel?
```

```
/interrogate review this pr.
```

<details>
<summary>all skills</summary>

| skill | use it when |
|---|---|
| [`/pilot`](./skills/pilot/SKILL.md) | default entry point for any non-trivial task. |
| [`/help`](./skills/help/SKILL.md) | you're new to zeph, or unsure which skill, playbook, or principle fits. finds out what you're trying to do, answers that part, and hands you a prompt to type. runs only when you type `/help`. |
| [`/in-your-own-words`](./skills/in-your-own-words/SKILL.md) | you want the agent to play back your goal and the problem before it starts. runs only when you type `/in-your-own-words`. |
| [`/sharpen`](./skills/sharpen/SKILL.md) | you want a prompt made deeper, not bigger, before you send it: what a top professional would do that you didn't ask for, the raw material they'd start from, their methods and tools, and an outside check that the result is right. hands back the rewritten prompt, which asks the agent to prototype any choice an experiment can settle and leaves product and preference choices to you. doesn't do the task. runs only when you type `/sharpen`. |
| [`/reframe`](./skills/reframe/SKILL.md) | you can't name what you're building, so you can't ask an agent for it clearly. starts from your files and your own words. if they could describe more than one problem, it lists the two or three it could be, with the sign that tells each apart, and picks the likeliest. then it gives 8 to 12 expert terms ranked by how much they'd change what you build, each tied to the part of your description it names and to a real project whose link it checked. borrows terms from 2 or 3 neighboring fields that solved the same problem under other names, says where each analogy breaks, then rewrites your description with the new words. runs only when you type `/reframe`. |
| [`/how`](./skills/how/SKILL.md) | you want a walkthrough of how a subsystem works. |
| [`/why`](./skills/why/SKILL.md) | you want to know why something was built this way. answers from the record, not the code: the commits and pr discussions that introduced it and each later change, and other sources when that trail is thin. cites what the authors wrote, marks its own inferences, and says what the record does not answer. |
| [`/recall`](./skills/recall/SKILL.md) | you're starting or resuming work and want your recent context on a topic rebuilt from your own chat history and the shared record, handed back as a tight current-state brief. |
| [`/ketchup`](./skills/ketchup/SKILL.md) | you want what changed in this chat since your last message, in plain words and small visuals, with every item waiting on you listed and decidable from the reply alone, even when that makes the reply long. |
| [`/ketchup-video`](./skills/ketchup-video/SKILL.md) | you want the `/ketchup` catch-up as a short subtitled video of slides, with the calls waiting on you as text under it. |
| [`/benny`](./automations/benny/README.md) | a production alert fired or an incident needs its rca. triages read-only and drafts one thread verdict, or the full rca with five whys. set up with `/setup-benny`. |
| [`/blast-radius`](./skills/blast-radius/SKILL.md) | you have a small-looking change and want to know what else it could break, with the one fact it's safe because of proven by running code, not asserted. |
| [`/architect`](./skills/architect/SKILL.md) | you're about to write code that crosses a function boundary and want the caller's usage, types, and module shape settled first. |
| [`/failure-map`](./skills/failure-map/SKILL.md) | you're writing, changing, or reviewing an endpoint, webhook, or handler. maps every exit with its failure category, status, severity, and log line before code, and checks that a dev can find each failure from one id. also loads on its own when you work on or discuss one. |
| [`/arena`](./skills/arena/SKILL.md) | you want N parallel attempts at the same thing, then to grab the best parts of each. |
| [`/swarm`](./skills/swarm/SKILL.md) | you want N parallel workers across different slices or races, then one aggregated report. |
| [`/interrogate`](./skills/interrogate/SKILL.md) | you have a diff and want reviewers with different lenses to try to break it, keeping only findings a run proves. |
| [`/automate-me`](./skills/automate-me/SKILL.md) | you want your own `-mode` skill, drafted from how you've actually worked. |
| [`/setup`](./skills/setup/SKILL.md) | you want to pick which models zeph uses per role. detects your models, writes a config rule, then offers optional extras. |
| [`/reflect`](./skills/reflect/SKILL.md) | a long task landed and you want the recipe captured as a skill edit. |
| [`/correct`](./skills/correct/SKILL.md) | you keep correcting agents for the same mistakes. mines history for mistake classes, fixes each at the highest level that works (architecture, then types, lint, and ci, then tests, with docs last), and keeps a table pairing each rule with what enforces it. |
| [`/teach`](./skills/teach/SKILL.md) | you want to actually understand a change or subsystem, not just have it summarized. runs how + why and weaves one plain explanation, built up diagram by diagram. |
| [`/tdd`](./skills/tdd/SKILL.md) | you're fixing a bug and there's a cheap local test path. write the failing test first, then the fix. |
| [`/benchmark-checklist`](./skills/benchmark-checklist/SKILL.md) | you ran a benchmark or measured a speedup or regression. vets the number (limiter, tuning, errors, repeat runs, end-to-end relevance) before you report or act on it. |
| [`/no-comments`](./skills/no-comments/SKILL.md) | strip comments before review; spawns Comment Sicko, fixes accepted findings, offers encodings for claimed constraints. |
| [`/typescript-best-practices`](./skills/typescript-best-practices/SKILL.md) | you're reading or editing typescript. grounds the type-system-discipline principle in syntax. |
| [`/figure-it-out`](./skills/figure-it-out/SKILL.md) | no bundled playbook fits. designs a rigorous, auditable playbook for the task. |
| [`/show-me-your-work`](./skills/show-me-your-work/SKILL.md) | you want a reviewable decision trail. logs decisions to a tsv you can commit. |
| [`/create-verification-skill`](./skills/create-verification-skill/SKILL.md) | your project has no scripted way to prove app behavior. generates a project-local verify skill with a feature map, for any language or platform. |
| [`/maintain-verification-skill`](./skills/maintain-verification-skill/SKILL.md) | your verify skill's feature map has drifted from the app. source wave + one live pass, at most one PR of proven corrections. |
| [`/create-formal-verification-skill`](./skills/create-formal-verification-skill/SKILL.md) | tests can't reach the case that breaks a race, retry, state machine, parser, or unsafe code. verifies one property with the tool that fits and generates a project-local skill to recheck it on every change. |
| [`/maintain-formal-verification-skill`](./skills/maintain-formal-verification-skill/SKILL.md) | code your formal verification covers has changed since it was last checked. updates the model, harness, or properties to match the code, reruns, and says whether each failure is drift in the verification or a bug in the code. |
| [`/statechart`](./skills/statechart/SKILL.md) | someone who owns the behavior or proof needs to see it, not read a spec. checks a tla+ model or a lean 4 proof, draws it as mermaid, marks each rule break or unproven gap, and gives the shortest path to each one. |
| [`/unslop`](./skills/unslop/SKILL.md) | you're cleaning up writing. removes AI tells. |
| [`/bro`](./skills/bro/SKILL.md) | you want the last message restated in plain human language, no jargon. |
| [`/technical-writing`](./skills/technical-writing/SKILL.md) | layered prose standard (Diátaxis + Google developer style + STE + Global English) for docs, readmes, PR descriptions, commit messages. |
| [`/doc`](./skills/doc/SKILL.md) | you need a whole rfc, design doc, architecture write-up, or runbook. traces every claim to the code, draws one diagram, settles each open question, and has a fresh reviewer check the claims. |
| [`/ui`](./skills/ui/SKILL.md) | you're building, cleaning up or restyling a ui and want a deliberate visual direction, or want a ui or accessibility review. reports `file:line` findings against interface guidelines. |

</details>

### companion skills

[`/pilot`](./skills/pilot/SKILL.md) routes react component api design to `vercel-composition-patterns` from [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) when it's installed, and names it when it isn't. install it with the [skills cli](https://github.com/vercel-labs/skills):

```bash
npx skills add vercel-labs/agent-skills --skill vercel-composition-patterns
```



### examples

mostly i type [`/pilot`](./skills/pilot/SKILL.md) at the start of a task and let it route to a playbook. the other skills fire as the steps need them. a few i reach for directly.


<details>
<summary>all the examples</summary>

```
bug fix:           /pilot this pr has a subtle bug where the scroll drifts every 750ms even
                   when idle. repro first, then fix and verify.
perf:              /pilot a big list takes a second or two to load even though we virtualize.
                   run a cpu trace and tell me why.
feature:           /pilot build a small feature behind a feature flag. verify it really works.
prototype:         /pilot build two prototypes of the markdown renderer so we can compare.
                   spawn an agent for each.
multi-phase:       /pilot open source these skills as a plugin. nothing internal leaks, work
                   in a temp dir, show me the dependency graph first.
overnight run:     /pilot i'm going to bed. land the stack even if ci flakes. i want
                   everything merged by morning.
babysit:           /pilot check on pr 123. anything outstanding?
visual parity:     /pilot the row spacing is too tall when this flag is on. the second image
                   is correct. repro and fix until it matches.
figure it out:     /pilot i'm stepping away. migrate every caller from the synchronous store
                   to the new async one, keeping behavior identical. i want to trust it was done
                   right when i'm back.
how:               /how do we cancel runs? do we have an n+1 when we look up every run to cancel?
why:               /why is this feature flag not on yet?
architect:         design this instrumentation to be high signal with no false positives. /architect
                   this first.
arena:             /arena take my prompt to the arena verbatim. i want to compare their proposals
                   with yours.
swarm:             /swarm check every package under packages/ against its check.sh. one worker per
                   package. one report.
interrogate:       /interrogate review this pr.
tdd:               /tdd implement
unslop:            can we unslop and tighten the new changes?
reflect:           /reflect that took too long. capture what we learned so the next run doesn't
                   repeat it.
correct:           /correct
show-me-your-work: /show-me-your-work keep a decision trail i can review when i'm back.
automate-me:       /automate-me
help:              /help which skill should i use to review this branch?
```

</details>

## the `pilot-agent` and Comment Sicko subagents

[`/pilot`](./skills/pilot/SKILL.md) runs in the chat that receives it. that chat owns the playbook, the todo list, and every subagent spawn.

zeph also ships the delegate agent, [`pilot-agent`](./agents/pilot-agent.md), as the wrapper for delegates spawned during a run. it reads `pilot` in full, including its inline principles index, before doing any work. substituting a general-purpose subagent skips that read and drifts. do not spawn `pilot-agent` to run the playbook itself.

[`/pilot`](./skills/pilot/SKILL.md) and [`pilot-agent`](./agents/pilot-agent.md) route through the same wrapper.

zeph also ships [Comment Sicko](./agents/comment-sicko.md), a read-only comment reviewer available as the comment reviewer in the [harness map](./docs/harness.md). usually invoke it through [`/no-comments`](./skills/no-comments/SKILL.md), not directly.

## principles

twenty-four short skills, one principle each. `pilot` indexes them inline and reads that index at task start. the standalone files are there so other skills can reference a principle by name, and so the index can point at the full rule for each.

<details>
<summary>all twenty-four principles</summary>

| principle | group | rule |
|---|---|---|
| [laziness-protocol](./skills/principle-laziness-protocol/SKILL.md) | core | Bias toward deletion and the smallest change that solves the problem. |
| [foundational-thinking](./skills/principle-foundational-thinking/SKILL.md) | core | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data structures right so downstream code becomes obvious. |
| [redesign-from-first-principles](./skills/principle-redesign-from-first-principles/SKILL.md) | core | Redesign as if the requirement had been a foundational assumption from day one, instead of bolting it on. |
| [attack-the-premise](./skills/principle-attack-the-premise/SKILL.md) | core | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it. |
| [subtract-before-you-add](./skills/principle-subtract-before-you-add/SKILL.md) | core | Remove dead weight, redundant validators, and stub references first, then build on the simpler base. |
| [minimize-reader-load](./skills/principle-minimize-reader-load/SKILL.md) | core | Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and shrink mutable scope. |
| [outcome-oriented-execution](./skills/principle-outcome-oriented-execution/SKILL.md) | core | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth intermediate states with throwaway compatibility code. |
| [experience-first](./skills/principle-experience-first/SKILL.md) | core | Choose user delight over implementation convenience; ship fewer polished features over more rough ones. |
| [exhaust-the-design-space](./skills/principle-exhaust-the-design-space/SKILL.md) | core | Build 2-3 competing prototypes and compare side by side before committing. |
| [build-the-lever](./skills/principle-build-the-lever/SKILL.md) | core | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod, script, generator, or a skill your subagents follow) instead of working by hand. The tool is the artifact a reviewer can rerun. |
| [model-the-domain](./skills/principle-model-the-domain/SKILL.md) | architecture | Encode the domain in a structure instead of scattered conditionals. |
| [boundary-discipline](./skills/principle-boundary-discipline/SKILL.md) | architecture | Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions. |
| [type-system-discipline](./skills/principle-type-system-discipline/SKILL.md) | architecture | Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, derive from authoritative schemas. |
| [make-operations-idempotent](./skills/principle-make-operations-idempotent/SKILL.md) | architecture | Converge to the same end state regardless of partial prior runs. |
| [migrate-callers-then-delete-legacy-apis](./skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | architecture | Migrate callers and delete the old API in the same wave instead of preserving compatibility layers. |
| [separate-before-serializing-shared-state](./skills/principle-separate-before-serializing-shared-state/SKILL.md) | architecture | Eliminate the sharing first; serialize structurally only when one shared writer is a real invariant. |
| [prove-it-works](./skills/principle-prove-it-works/SKILL.md) | verification | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'. |
| [fix-root-causes](./skills/principle-fix-root-causes/SKILL.md) | verification | Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate. |
| [sequence-verifiable-units](./skills/principle-sequence-verifiable-units/SKILL.md) | verification | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a verifiable state, check each before the next, and order delivery so the sequence proves itself to a reviewer. |
| [test-behavior-not-implementation](./skills/principle-test-behavior-not-implementation/SKILL.md) | verification | Apply when you write, change, or keep a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change. |
| [explain-the-number](./skills/principle-explain-the-number/SKILL.md) | verification | Apply before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result. Find what limits it, and rule out that it measured something other than the work you think. |
| [guard-the-context-window](./skills/principle-guard-the-context-window/SKILL.md) | delegation | Route bulk to subagents; keep summaries in the main thread, not raw payloads. |
| [never-block-on-the-human](./skills/principle-never-block-on-the-human/SKILL.md) | delegation | Proceed, present the result, let the human course-correct after the fact; reserve confirmation for irreversible actions. |
| [encode-lessons-in-structure](./skills/principle-encode-lessons-in-structure/SKILL.md) | meta | Encode the rule as a lint, metadata flag, runtime check, or script instead of more text. |

</details>

## not shipped here

a few things `pilot` references but doesn't bundle:

- the cleanup pass before a commit.
- the app-driving skill, for clis, tuis, browsers, electron, and web.

the [harness map](./docs/harness.md) names where each one comes from in your harness. install those alongside zeph if you want the full set.

## why are there no planning skills?

most harnesses already have a great plan mode which works great with zeph. but personally, i don't believe in planning. the best spec is code. if you do want to make a plan, [`/pilot`](./skills/pilot/SKILL.md) covers it, but it's not a default. 

## make it yours

`pilot` is my style. you may not want exactly that.

type [`/automate-me`](./skills/automate-me/SKILL.md). it mines your recent transcripts, drafts a `<your-name>-mode` skill from how you've actually worked, and routes through zeph underneath. you keep zeph as the base and end up with your own routing skill alongside `pilot`.

models are configurable too. type [`/setup`](./skills/setup/SKILL.md). it detects the models you have access to and writes a small always-applied rule mapping each role (code, judgment, the review panels) to a model. every skill reads it and falls back to sensible defaults when the rule is absent, so you override only what you want.

when a default changes, a rule written before the change still pins the old value. delete that role's line to pick up the new default.

## background hooks: tokeneconomizer

on Claude Code, zeph also runs the hooks of [TokenEconomizer](https://github.com/microsoft/TokenEconomizer) (MIT, vendored in `lib/`, see [UPSTREAM.md](lib/UPSTREAM.md)). There is no slash command. The hooks:

- inject repo facts learned from earlier sessions, when `microskills` is on (off by default).
- redirect a turn that looks stuck in a failing loop, when `loopguard` is on (on by default). A small model call through your `claude` CLI judges the turn, and that call counts toward your usage.
- propose deny rules for tools a repo's sessions never use (`toolprune`). Its default is `propose`: nothing is written until you apply them. `toolprune=auto` writes them to `.claude/settings.local.json` by itself.

state lives in `~/.tokeneconomizer`; set `TOKENECONOMIZER_HOME` to move it. The hooks need Python 3.10 or newer. Without one they do nothing.

run the command line as `~/.tokeneconomizer/bin/te` (the launcher appears after the first session starts):

```sh
~/.tokeneconomizer/bin/te config show                          # each mechanism, on or off
~/.tokeneconomizer/bin/te toolprune                            # what it proposes for this repo
~/.tokeneconomizer/bin/te toolprune apply                      # write those deny rules
~/.tokeneconomizer/bin/te config set --global loopguard=off    # stuck-loop guard off
~/.tokeneconomizer/bin/te config set --global toolprune=off    # tool pruning off
TE_DISABLE=1                                                   # environment: every hook answers {} at once
```

without `--global`, `config set` changes only the repository you are in.

do not also install the standalone tokeneconomizer plugin. Both would run the same hooks and share one state directory.

## license

MIT

Built on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).
