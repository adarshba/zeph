---
name: doc
description: "Write an RFC, design doc, architecture write-up or runbook grounded in the code, with one diagram, decision and risk tables, and no open questions. Use for /doc, \"write an RFC\", \"design doc\", \"explain the architecture\", \"write a runbook\", or \"document this\"."
disable-model-invocation: true
---

# Doc

A **name** skill is `../<name>/SKILL.md` from this folder: read it and follow it, since the `Skill` tool refuses most zeph skills.

Write for a reader who skims a fifth of the page. Every claim comes from the code or a primary source you read in this task.

## Environment

Read `~/.config/zeph/docs.md` if it exists. It names where each kind of doc is published, the house header, and renderer quirks. Its rules override this file. Without it, write the doc as a markdown file beside the work and say where.

## Pick the kind

| Ask | Kind | Shape |
| --- | --- | --- |
| a change to make, a choice to settle | RFC or design doc | below |
| how a system works | architecture | below |
| steps someone repeats | runbook | the How-to mode of the **technical-writing** skill: one task, the common case first, a check after each step |
| an incident | RCA | run the **benny** skill in incident mode instead |
| reference, a README, a tutorial | other | the mode the **technical-writing** skill picks |

## RFC or design doc

About one screen, in this order:

1. **Summary.** One minute of reading: the problem, the change, and what it costs.
2. **Flow.** One flowchart that covers every case: success, each failure, and each case you accept as is.
3. **Decisions.** A table: decision, choice, why, the option you rejected.
4. **What can go wrong.** A table: case, effect, status. Status is `handled` (name the code path), `accepted` (say why it's fine) or `fix before merge`.
5. **Proof.** Tests, runs, or queries that show the change works, as links or commands.
6. **Rollback.** The exact steps and what they leave behind.

## Architecture

1. One compact flowchart first: the clients, the services grouped by area, the data stores and the external systems, with numbered labels on the edges of the main journeys and a short legend. Aim for 30 to 40 nodes.
2. Each main journey from its entry point to its outcome, in a few lines or a sequence diagram.
3. Endpoint and table lists go in an appendix.

Stop after step 1 and show it unless the ask names more.

## Ground every claim

- Trace each claim from the entry point through the definitions, types and call sites, then the tests. Read docs and comments last, as claims to check.
- When a doc, comment or README disagrees with the code, the code wins. Say so in the doc and name the stale text.
- No open questions. Search the draft for "open", "TBD", "?", "unclear" and "assume". Settle each one from the code or a source, and record it as a decision, an accepted risk or a fix before merge. Only an item that needs a live system you can't reach stays, named as such with the query that would settle it.
- Every diagram must parse. Render Mermaid with the tool at hand before you hand it over.

## Edit

1. Run the **technical-writing** skill on the draft.
2. Run the **unslop** skill.
3. Spawn a fresh `Explore` subagent with the doc and the repo path, not your notes, and tell it not to edit files. It checks each claim against the code and returns the ones it can't confirm. For a design, it also says whether existing code or a simpler change would solve the problem, and names the file. Fix or cut each unconfirmed claim. Take the simpler way, or record it as a rejected option under Decisions.
4. Run a cold read. Spawn `zeph:cold-reader`, on the `cold read` line of the models rule (`opus high` without one), with only the doc path: no repo path, notes or intent. It restates what the doc proposes and how things work today, then lists each decision an implementer would still have to make. A wrong restatement or open decision is a defect: settle it from the code and fix the doc. A subagent that fails or returns nothing is "not run", never a pass. Run a second round only when the first one found a defect you fixed. Stop after two.
5. You may reject a finding from step 3 or 4 only with evidence that reader could have seen: a line in the doc, or for step 3 a file and symbol. "I meant that" is not evidence. If your evidence is something only you or the user know, tell the user.
6. Compare the doc with what the user asked for and decided in this chat. List each contradiction in your reply for the user to settle. Do not change the doc to match on your own, since the code may have shown the doc is right.

## Publish

Publish where `~/.config/zeph/docs.md` says, and keep the local copy in step with it. Without that file, leave the markdown file. Reply with its path or link and a two-line summary.
