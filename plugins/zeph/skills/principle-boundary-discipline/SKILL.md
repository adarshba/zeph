---
name: principle-boundary-discipline
description: "Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions."
disable-model-invocation: true
---

# Boundary Discipline

Validate, narrow types, and handle errors where data crosses a system boundary (CLI args, config files, external APIs, network). Inside, trust the types: no re-validation and no redundant nil checks. Parse raw data into domain types at the boundary, and keep transport and framework types out of the public surface. Business logic lives in pure functions with no framework dependencies. The shell that calls them is thin.

Two tests. Is this data crossing a boundary right now? If not, the validation is redundant. Can this be a pure function the shell just calls? If yes, extract it.

A shared contract is a boundary too.

- Don't widen a shared contract for one caller's distinction unless the persisted model needs it.
- When one caller needs an extra field, add the smallest optional override to the shared builder. Never rebuild or patch its output in the caller.
- Request-specific validation stays in that request's handler when broader flows reuse the shared schema.
- Orchestration layers, such as tools and jobs, call the service's own validation. They never re-encode its business rules.
- For a generated contract, change the source spec, regenerate, and update every caller in the same change. Never hand-edit generated output.
