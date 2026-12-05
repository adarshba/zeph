---
name: formal-verification-skill
description: "Create or maintain a project-local skill that formally verifies the code where a bug costs the most and tests reach the least, in any language, with whichever tool fits. Use for /formal-verification-skill, \"model-check this race\", \"prove this invariant\", \"is the model still true to the code\", when concurrency, retries, state machines, parsers, or unsafe code need more than tests, or after merges and refactors that touched verified code without rechecking it."
disable-model-invocation: true
---

# Formal verification skill

Read [the harness map](../pilot/references/harness.md) once per session before you follow this skill.

Pick one mode from the request, then read its file in full and follow it. When the request names neither, create if the project has no formal verification skill, and ask which if it has one.

| Mode | Use it to | File |
|---|---|---|
| create | verify one property and generate a project-local skill that rechecks it | [references/create.md](references/create.md) |
| maintain | bring an existing check back in line after the code it covers changed | [references/maintain.md](references/maintain.md) |

This skill checks a property of the code. To drive the running app the way a user does, use [verification-skill](../verification-skill/SKILL.md).
