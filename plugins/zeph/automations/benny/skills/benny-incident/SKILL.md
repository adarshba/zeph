---
name: benny-incident
description: Write a full incident RCA with a timeline, five whys by system, and a corrections table, from a benny investigation or a fresh one. Use for /benny-incident, "write the RCA", "RCA and CoE", or a post-incident write-up.
disable-model-invocation: true
---

# Benny incident

Read [the harness map](../../../../docs/harness.md) once per session before you follow this skill.

Write the incident RCA. The investigation is **benny**'s: run its Environment, Hard rules and Investigation sections first unless this chat already holds that evidence.

## Document

1. **Issue brief.** One or two sentences: what broke, for whom, the window.
2. **Timeline.** Bullets of `event - time`, in UTC.
3. **Five whys**, grouped by system: `A) <service>`, `B) <service>`, `C) Alerts & Monitoring`. Each is a bold "Why …?" with a short answer that carries its proof (a code line, a log event, a query result).
4. **Correction of errors.** A table of `Category (Reactive/Preventive) | Fix | Timeline (Immediate/Short term) | Owner | Status`.

Only root causes and the fixes that matter. No executive summary, appendix, learnings or "not verified" sections. A follow-up correction keeps the format the operator already posted, so it pastes straight in.

## Publish

Draft in chat first. Publish only where `~/.config/zeph/benny.md` says, under its title format, after the operator approves.
