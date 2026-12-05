---
name: verification-skill
description: "Create or maintain a project-local verification skill that drives your app the way a user does, in any language, framework, or platform. Use for /verification-skill, \"make a control skill for this repo\", \"audit the verify skill\", a periodic pass that keeps its feature map honest, or when a project has no scripted way to prove UI/CLI/service behavior."
disable-model-invocation: true
---

# Verification skill

Read [the harness map](../pilot/references/harness.md) once per session before you follow this skill.

Pick one mode from the request, then read its file in full and follow it. When the request names neither, create if the project has no verification skill, and ask which if it has one.

| Mode | Use it to | File |
|---|---|---|
| create | generate a verification skill and its feature map for this project | [references/create.md](references/create.md) |
| maintain | keep an existing verification skill and its feature map true to the app | [references/maintain.md](references/maintain.md) |

This skill drives the running app. To check a property with a model checker, proof, or verifier, use [formal-verification-skill](../formal-verification-skill/SKILL.md).
