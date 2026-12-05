# benny

benny triages production alerts. it investigates each alert read-only, finds the layer and the cause behind the number, and posts one verdict in the alert's thread. when an incident needs a write-up, it drafts the full rca with five whys and corrections.

| command | use it when |
|---|---|
| [`/benny`](./skills/benny/SKILL.md) | an alert fired. one thread-only verdict tagged `[noise]`, `[abuse]`, `[app bug]` or `[infra]`. |
| [`/benny incident`](./skills/benny/references/incident.md) | an incident needs its rca document. |
| [`/benny setup`](./skills/benny/references/setup.md) | first run, or your environment changed. writes `~/.config/zeph/benny.md` and can schedule unattended triage. |

## set it up

1. run `/benny setup`. it asks about your alert channel, topology, data sources and known patterns, and writes `~/.config/zeph/benny.md` from [`environment.example.md`](./skills/benny/templates/environment.example.md).
2. it dry-runs `/benny` on your latest alert, posting nothing, so you can check the verdict.
3. optionally, let it schedule unattended triage with [`triage-prompt.md`](./skills/benny/templates/triage-prompt.md).

the environment file names real systems, so it stays outside every repository.
