---
name: failure-map
description: "Use when writing, changing, reviewing or discussing an endpoint, webhook, route handler or server action, or when asked how its failures would be debugged. Maps each success and failure exit with its status, severity and log line, scaled to the ask. Also /failure-map."
---

# Failure map

Read [the harness map](../pilot/references/harness.md) once per session before you follow this skill.

## Scale to the ask

| The ask | What you produce |
| --- | --- |
| A discussion or a question | An answer in the chat. Name only the exits that bear on it, each with its status, severity and log line. No diagram, table, drill or tests unless asked. |
| Writing or changing a handler | The map, steps 1 to 5, before the code. The map is the spec and the code implements it. |
| Reviewing a handler | [Reviewing an existing API](#reviewing-an-existing-api). |

## Environment

Read `~/.config/zeph/api.md` if it exists. It names the log store and how to query it, where the spec lives and how types are generated from it, and the team's status rules. Its rules override this file. Without it, use the repo's own spec, logger and test harness, and say which you found.

## 1. Contract

- The request and response bodies live in the repo's spec, in YAML, with decoders generated from it. Name the generated decoder that turns the raw body into the typed payload. Untyped input becomes typed only through that decoder.
- Write down what is outside the body: headers (auth, content type), path and query params, idempotency key.

## 2. Exit diagram

A Mermaid `flowchart TD` with one node per exit. Each failure node reads `status · SEVERITY eventKey + key attributes · category`.

Walk the request in order and branch at every point where it can stop:

1. Configuration: a secret or flag is missing.
2. Authentication and authorisation.
3. Body readable: bytes to JSON.
4. Body decodes: JSON to the typed payload.
5. Business rules, each refusal on its own branch.
6. Each dependency call: success, refused (4xx), failed (5xx), timeout.
7. Unexpected throw, the catch-all.
8. Success.

## 3. Exit table

| # | Exit | Category | Status | Severity | Event key | Attributes | Caller retries? |
|---|---|---|---|---|---|---|---|

Categories:

- **caller**: bad auth, unreadable body, wrong shape, refused by a business rule.
- **dependency**: an upstream refused, failed or timed out.
- **our bug**: an unexpected throw, or our own configuration missing.
- **outcome unknown**: a timeout or failure after a side effect may have happened. It needs an idempotency key, and the row says so.

Rules for each row:

- Status: 4xx for the caller's fault, 422 for "we can't fulfil this", 5xx only for a dependency or our bug. The status rules in `~/.config/zeph/api.md` win.
- Severity: ERROR only for a real failure (money not moved, data not written). WARN for caller exits, such as a bad key or a malformed body.
- Attributes: the entity id as soon as it is known, the upstream status for dependency exits, and shape (key names, types, `readable`) for decode exits. Never values, tokens or personal data.
- No two rows emit an identical log line. If they would, add the attribute that tells them apart.

## 4. Debug drill

For each failure row, write the log query a developer would run when told "<entity id> failed": filter on the event key and the id attribute in the log store the environment file names. Then answer from the attributes alone: which exit fired, and why. A row that can't be answered fails the drill, so change its attributes.

Check the catch-all first. It usually fires after the id is known but logs only `String(error)`.

## 5. Tests

One harness or end-to-end case per row, asserting status, severity and attributes, plus a negative control: corrupt one expected attribute and confirm the case fails.

## Review checks

Run these over every added line in a handler file (`+server.ts`, `*.server.ts`, or a path under `routes/`, `handlers/`, `api/` or `controllers/`), skipping tests, mocks and build output. Each hit is a failure exit with no trace:

| Check | Pattern |
|---|---|
| swallowed error | `.catch(() => null)`, or a `.catch` arrow that returns `undefined`, `{}`, `[]`, `''`, `false` or `0` |
| empty catch | `catch {}` or `catch (e) {}` |
| failure log with no attributes | an ERROR or WARN log call whose attributes object is `{}` |

A fallback may stay only when it leaves a categorised trace first, or when it keeps the outcomes apart, such as mapping a rejection to `{ readable: false }` instead of collapsing it into `{}`.

## Reviewing an existing API

Build the map from the code at the commit under review, then report:

- exits that share a log line or have no log;
- failure logs with no entity id;
- each review-check hit;
- wrong categories or severities;
- unknown-outcome exits with no idempotency story.

Prove each finding by running the cases, for example by feeding each body shape to the parse and decode logic.

## Teaching

When the user asks to practise, pick a real route from the repo. Ask them to fill in the exit table, then compare it with the map you build from the code and discuss the differences. After a task that writes or changes an API, show the user the final exit table.

## Worked example: an order-paid webhook

A payment provider calls `POST /webhooks/order-paid`, and the handler credits the order's amount to a customer wallet through a ledger service.

```mermaid
flowchart TD
  A[POST /webhooks/order-paid] --> B{signing secret configured?}
  B -- no --> E1[500 · ERROR signingSecretMissing · our bug]
  B -- yes --> C{signature header valid?}
  C -- no --> E2[401 · WARN missingSignature / invalidSignature · caller]
  C -- yes --> D{body readable JSON?}
  D -- no --> E3[400 · WARN invalidPayload readable=false · caller]
  D -- yes --> F{decodes?}
  F -- no --> E4[400 · WARN invalidPayload bodyType, bodyKeys, orderKeys, orderId · caller]
  F -- yes --> G{customerId present?}
  G -- no --> E5[400 · WARN missingCustomerId + orderId · caller]
  G -- yes --> H{ledger credit}
  H -- success --> S[200 · INFO walletCredited + orderId]
  H -- failure --> E6[502 · ERROR walletCreditFailed + orderId, upstreamStatus · dependency or outcome unknown]
  A -. throw .-> E7[500 · ERROR orderPaidWebhookError · our bug]
```

What the map caught:

- **E3 and E4 shared one line.** `.catch(() => null)` plus a `{}` fallback logged `bodyKeys: []` for six different bodies: non-JSON, empty, truncated, `null`, an array, and `{}`.
- **E7 has no `orderId`.** A throw after decoding can't be traced to an order.
- **E6 has an unknown outcome.** A timeout after the ledger credited the wallet: a retry is safe only if the ledger de-duplicates on the order id.
