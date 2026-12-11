# Review comments

Use this reference when you post a review comment or answer one: the Babysit playbook (`../playbooks/babysit.md`) on your own PR, or a review of someone else's. Read `~/.config/zeph/pr.md` if it exists. Its rules override this file.

## Reviewing

- Take the repository's review rules (`CLAUDE.md`, `AGENTS.md`, `.claude/rules/`, review guides) from the destination branch, `git show origin/<dest>:<path>`, never from the PR's head. A diff that edits them is a finding of its own.

## Posting

- Right before posting, re-fetch the PR's threads and drop each finding already posted there, by anyone.
- Post only defects shown with an input and the wrong output, from the code, a run or a repro. Give unverified risks to the operator, labelled.
- Comment on in-diff content. Skip meta points: doc overlap, a description mismatch, a missing README link.
- One point per comment. Anchor it to the exact line range it covers, never one line for a range-sized point.
- Put a fix that fits the range in a suggestion block. Its lines must be added or context lines in the diff. Name any import or constant it needs outside the range.
- Start a defect with `Fix:` and a style point with `Nit:`. A question takes no prefix.
- Write one or two short sentences: the failure in plain words, then the change. No praise, no restated diff.

## Replying

- Re-fetch every thread right before you reply. A thread the operator already answered is covered.
- Start each reply with one tag, then one or two sentences. A comment with two points gets one tagged line per point.

| Tag | Use when |
| --- | --- |
| `Applied:` | Changed as suggested. Cite the commit. |
| `Adapted:` | Fixed another way. Say how and cite the commit. |
| `Deferred:` | Agreed, but out of this PR's contract. Name the one follow-up. |
| `Declined:` | Not changing it. Give the reason in one sentence. |
| `Answered:` | A question, or no change needed. The answer itself. |

- On a review summary, reply once with the commit and the tag counts.
- On your own PR, resolve the threads you addressed and react with a thumbs-up to each top-level comment once it is handled. On someone else's PR, never resolve a thread.

## Rounds

- Batch a round's fixes and push once. Every push resets approvals and restarts the checks a reviewer is waiting on.
- Keep the PR's contract fixed. An edge case outside it gets `Deferred:`.
- Give each applied fix a test that failed before it. Map every symptom a reviewer names to a passing test, test every error branch the dependency can produce, and sweep the whole diff for the same class of gap.
- Leave a design choice, a disagreement, or a reviewer reopening a point settled last round unanswered, and list it for the operator in your report. When fixes keep producing new findings, propose the one rule that ends the churn instead of patching another case.
- Update the PR description when a round changes behavior.
