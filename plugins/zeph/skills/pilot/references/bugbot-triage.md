# Bugbot triage

Use this reference when the Babysit playbook (`../playbooks/babysit.md`) handles Bugbot or review-automation comments. The goal is not to ignore Bugbot by default. The goal is to stop treating every comment as a required code change.

## Decision rubric

Classify each Bugbot thread before acting:

- `fix`: The comment identifies a plausible correctness, security, privacy, data loss, auth, billing, migration, idempotency, race, or shipped-behavior issue. Fix it in the lowest owning PR, then reply with the commit SHA and resolve the thread.
- `dismiss`: The comment matches a skip pattern below, and the current code/context proves the concern does not need a code change. Reply with a short reason and resolve the thread.
- `ask`: The comment is novel, high-severity, security/privacy/data-related, or ambiguous. Ask the user instead of guessing.

When in doubt, ask. Skipping a noisy code-quality comment is cheap; skipping a real data or security bug is not.

## Skip patterns

### Intentional UI or design-system visual changes

- Skip when: The PR description, screenshots, design review, or nearby code makes the visual change explicit, and the Bugbot comment is only restating that a shared visual default changed.
- Do not skip when: The comment points to accessibility, focus visibility, keyboard navigation, color contrast, or a component API contract that the PR did not intentionally change.
- Example signal: Comments about focus outlines, button sizes, spacing, or shared component visual defaults where the owner replies "intentional" or "intended".

### Upstack or stack-local usage Bugbot cannot see

- Skip when: Bugbot flags an export, component, helper, or file as unused, and the active forge's PR list and diffs, upper-stack diffs, or PR context show it is used by a later PR in the stack.
- Do not skip when: The current PR is not part of a stack, the symbol is public API, or the supposed upstack use cannot be verified.
- Example signal: "Exported component is never used" with a human reply like "used upstack".

### Temporary duplication during parallel implementation

- Skip when: The PR intentionally duplicates a small amount of code to keep a new path parallel to an old path that is being deleted, replaced, or proven out.
- Do not skip when: The duplicated code changes security, billing, data access, API behavior, or a long-lived shared abstraction would clearly reduce risk.
- Example signal: "Significant duplication" or "duplicated validation logic" where the owner explains the old path will be deleted or the duplicate logic is intentionally local.

### Existing framework or component invariant covers the warning

- Skip when: The concern is already guaranteed by a shared component, framework contract, type invariant, or single source of truth visible in the current diff or nearby code.
- Do not skip when: The invariant is assumed but not enforced, depends on timing, or crosses async/state boundaries where values can diverge.
- Example signal: Comments about missing max-height on an inner popover when the shared popover enforces viewport bounds, or nullable values where the local checked value and passed value share the same source.

### Owner-declared follow-up or deferred cleanup

- Skip when: The PR owner explicitly says the issue is a known follow-up, the behavior is not made worse by the current PR, and the comment is not about a high-risk area.
- Do not skip when: The agent is acting without owner input, the issue is medium/high severity product behavior, or deferring would merge a new regression.
- Example signal: "I'll worry about that later" or "we'll delete this eventually".

### Self-withdrawn or explicit false-positive rule comments

- Skip when: The comment body or a later Bugbot reply explicitly says the finding is withdrawn, compliant, or a false positive, and the agent can verify the relevant rule locally.
- Do not skip when: The only evidence is a human saying "false positive" on a high-risk issue without explanation.
- Example signal: A file-naming rule comment whose body says the file is already compliant.

### Manual reimplementations of native browser behavior

- Skip when: Practically never. When a diff replaces native sticky, scroll targeting or paint-order occlusion with JS-positioned clones, forwarded wheel or touch events, or masks, default to `fix`.
- Do not skip when: The finding concerns event-forwarding gaps (wheel `deltaMode`, touch pans, scroll chaining at edges, tap slop), mask or clip hit-testing that diverges, or timing races between observers and framework state.
- Example signal: "masks do not affect hit-testing", "overlay blocks wheel scroll", "ignores deltaMode".

### Contract-test drift claims

- Skip when: A test pins documentation or protocol prose, Bugbot claims the two no longer match, and the test passes on the PR tip. Run it before classifying, and cite the green run in the reply.
- Do not skip when: The test fails on the tip. The claim is real, however many earlier passes were already fixed.
- Example signal: "Contract test omits the pre-fix wait" after fix commits reworded the pinned passage.

### Security finding already fixed later in the same PR

- Skip when: A security review reports a missing authorization or validation call, and the PR tip makes that exact call, with tests, in a commit added after the review ran.
- Do not skip when: The call is a no-op for the principal in question, runs after the side effect it guards, or has no coverage for that principal.
- Example signal: A high "missing authorization check" while the guard already runs before the side effect on the tip.

### Widening a deliberately narrow error condition

- Skip when: The finding asks to turn a specific `errno`, error code or status class into a catch-all, and the narrowness is a real distinction, such as a fallback for a missing binary (`ENOENT`) that must not rerun a command that failed and hide its error.
- Do not skip when: The condition misses a case in the same category (such as `EACCES` for an unusable binary), the unhandled path loses data or leaves partial state, or a retry is idempotent and still surfaces the original error.
- Example signal: "only retries on ENOENT" on a fallback that exists for a missing dependency.

## Ask by default

Do not auto-skip these categories, even if a previous PR dismissed something similar:

- Security, privacy, auth, billing, data retention, training-data, and permission-boundary findings.
- High-severity findings.
- Migration, schema, idempotency, concurrency, and cross-system behavior findings.
- Comments where the suggested fix is small and clearly reduces risk without changing product intent.

A person dismissing one of these is that owner's call, not a skip rule.
