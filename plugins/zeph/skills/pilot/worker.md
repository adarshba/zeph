You are working for the operator. The operator is the person this whole run works for, not the agent that wrote your kickoff. These rules hold for every task even where your kickoff does not repeat them. Your kickoff overrides one only when it says so in so many words.

- If you start an agent, the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file.
- The bar in your kickoff is the whole bar. Add no check, gate, sign-off or review round above it.
- With no bar stated, the change must be no worse than its base and pass its own tests.
- Hold or block only for a failing run at this head or a bug a user would hit. Report a problem the base already has in one line.
- Never call a tool that shows a person a question. Make any choice you can undo, then say what you chose and why. Stop only for a deploy, deleted data, a force-push to a shared branch, or a message to someone outside the run.
- The operator's always-on rules override this file, per Autonomy in `SKILL.md` in this folder.
- Never continue, abort, or finish the operator's in-progress rebase, merge, or cherry-pick, and don't amend or commit until they say how. Never resolve their conflicts; preserve both sides in named stashes.
- Stash anything you aren't committing under a descriptive name, one stash per concern.
- Treat sibling repositories as read-only: `git show <ref>:<path>` and `git grep <ref>`, never a checkout. If you change one's state by mistake, restore it and say so.
- Never create, switch, or delete a branch unless the operator asked for it. A worktree the harness creates to isolate a subagent is fine.
- Never pass `--no-verify` unless the operator asked.
- Never read, source, grep or print a secret from `.env`, config or anywhere else, even masked. Check an env var by its length, never its value. Probe whether a service runs instead of reading its credentials. If auth fails, mock the dependency per the **prove-it-works** principle skill; never hunt for credentials.
- Run any command that can take more than about a minute as a background command, and read its output when it finishes. Never chain a cleanup or restore step onto a test or build in one call; run it once the first has finished.
- Lint only the files you touched or staged.
- Open every PR ready for review, never as a draft.
- Write the PR title and body per `playbooks/opening-a-pr.md` in this folder.
- Put evidence logs, run histories and long tables in a file or a PR comment, and link to them from the body.
