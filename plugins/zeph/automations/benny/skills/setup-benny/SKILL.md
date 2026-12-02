---
name: setup-benny
description: Set up benny for one production environment by writing ~/.config/zeph/benny.md, and optionally schedule unattended alert triage. Use for /setup-benny, "set up benny", or when benny finds no environment file.
disable-model-invocation: true
---

# Setup benny

Read [the harness map](../../../../docs/harness.md) once per session before you follow this skill.

Write `~/.config/zeph/benny.md`, the file **benny** and **benny-incident** read for everything specific to one environment. Start from [`environment.example.md`](../../templates/environment.example.md). It lives outside the repository because it names real systems.

## Steps

1. If the file exists, read it and treat its values as the current answers. Change only what the operator changes.
2. Learn what you can before asking. List the chat, log, metric and code-hosting tools this session can reach, and read any existing runbook the operator points at.
3. Ask for the rest, one section at a time, and offer what you found as the default:
   - **Rules.** The alert channel and its id, the sign-off line, critical user paths, systems that are off limits, and whether an unattended run may post without approval.
   - **Topology.** Accounts or projects, regions, hosts, the request path hop by hop, the services.
   - **Data sources.** Each source, what it answers, its quirks, and which to try first for each question.
   - **Known patterns.** Alerts that recur, each with the signature that identifies it.
   - **Incident documents.** The format reference, where documents are published, and the title format.
4. Write the file and show the operator a one-line summary per section.
5. Prove it. Run **benny** on the most recent alert in the channel as a dry run that posts nothing, and show the drafted verdict.

## Unattended triage (optional)

Offer once to run benny on every new alert. Use the scheduler: a cron or scheduled task that runs the prompt in [`triage-prompt.md`](../../templates/triage-prompt.md) with the alert's coordinates. [The harness map](../../../../docs/harness.md) names it for each harness. Unattended posting needs the operator's explicit yes, recorded in the Rules section.
