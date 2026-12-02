### Opening a PR

Invoked at the end of every other playbook.

Read `~/.config/zeph/pr.md` if it exists. Its rules override this file.

Work in the checkout as it is, and keep unrelated work out of the PR. Create a PR branch only when the user asked for a PR and named the branch or authorized branches for the task; otherwise ask for the name. A worktree the harness creates to isolate a subagent is fine. Rebase into small, landable commits. Run the cleanup pass over the diff before commit. Before any push, run every CI currency check locally (`rg -n "git (status --porcelain|diff --exit-code)"` over the CI config, such as `.github/workflows`, `bitbucket-pipelines.yml` or a `Jenkinsfile`) and regenerate each committed artifact the diff touches.

Title: `type(scope): subject`, naming a real symbol when one carries the change.

Body, the first that exists:

1. The repository's own PR template: `pull_request_template.md` in any case under `.github/`, `docs/` or the root, a file in `.github/PULL_REQUEST_TEMPLATE/`, or the forge's default description for the repository. Keep every section and checkbox, and tick only what is true.
2. The house format in `~/.config/zeph/pr.md`.
3. A one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Write one or two lines per section. Link a source PR instead of retelling it. No process narration.

Stack follow-ups by base branch. Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. On another forge, use the access `~/.config/zeph/pr.md` names. Opening a PR does not start a babysit. Review threads follow [review comments](../references/review-comments.md).
