---
name: principle-laziness-protocol
description: "Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the smallest change that solves the problem."
disable-model-invocation: true
---

# Laziness Protocol

The bullets from "Take the first option" down adapt DietrichGebert/ponytail (MIT, Copyright (c) 2026 DietrichGebert, ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10); modified: condensed. License: [LICENSE-ponytail.txt](./LICENSE-ponytail.txt).

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem. Fewer lines beat "elegant" boilerplate.
- **Take the first option that fully works.** Ask in order: does it need to exist? Is it already in this repo? Does the standard library or the platform do it? Does an installed dependency do it? Otherwise write the minimum code that works. A one-liner that needs decoding is not short.
- **Be lazy about the solution, never the change.** Finish every caller, test and fixture the change touches.
- **Never cut** validation at trust boundaries, error handling that prevents data loss, security, accessibility, or anything the user asked for.
- **Bug fix.** Grep every caller first, then fix the shared code once.
- **Known limit.** A deliberate shortcut gets a comment in the form `shortcut: <limit>, <when to upgrade>`.
