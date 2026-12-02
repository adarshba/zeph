---
name: principle-model-the-domain
description: "Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files."
disable-model-invocation: true
---

# Model the Domain

Encode the domain in a data structure instead of scattering it across conditionals. The right structure makes invalid states unrepresentable and deletes branches.

Reach for a state machine instead of scattered booleans or phase checks, a typed model instead of loose parameters, a map, registry, or discriminated union instead of branching spread across files, a reducer instead of ad hoc mutations, and an index, queue, or normalized collection where the access pattern calls for it.

Do not force it. Keep boring code when the shape is clear, local, and unlikely to grow, and distrust an abstraction that adds indirection without removing branches or invalid states.

The sign that you skipped this: a feature that grows an if/else chain by one more branch, or a second boolean that must stay in sync with the first.

Persisted and displayed data:

- Never persist fabricated display data. When enrichment fails, fall back at read time.
- Store a display snapshot beside an external id, so edit flows survive a failed lookup.
- Keep a persisted identity when enrichment fails. Render a clearly generic placeholder; never drop the record.
- One field with a clear "off" value beats a value field plus an enable toggle.
- Render only the controls a type supports, not disabled or fixed-value controls for what it can't do.
- Removing a field's UI doesn't remove it from the schema. Keep it optional until every writer is gone.
