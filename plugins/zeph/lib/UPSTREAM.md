# TokenEconomizer (vendored)

Upstream: microsoft/TokenEconomizer, MIT, Copyright (c) 2026 Microsoft.
Commit: `7993da53b42288263e2837c96707a2fc30f90066`.

## What is copied

- `tokeneconomizer/` -> `lib/tokeneconomizer/`: every `.py` and `.json` file of the package. No `.md`, no `__pycache__`.
- `plugin/scripts/{te,te-hook,te_bootstrap.py,te.cmd,te-hook.cmd}` -> `scripts/`, exec bits kept. The root `.gitattributes` mirrors upstream's line
  endings: LF for the shell launchers, CRLF for the `.cmd` files.
- `plugin/hooks/hooks.json` -> `hooks/hooks.json`. Claude Code reads this file by convention.
- `LICENSE` -> `lib/LICENSE-tokeneconomizer.txt`.

## What is not copied

- `plugin/slash-commands/`: zeph has no slash commands for it. Use the `te` command line.
- Every other host's hook file under `plugin/hooks/` and `plugin/hooks.json`, the other hosts' manifests, and `plugin/{hermes,opencode,pi,codex-skills}`.
- The upstream README, `tests/`, `experiments/`, `docs/`.

## Local patches

Four edits. The first three are under `lib/tokeneconomizer/plugin/`; patch 4 applies on top of them.

### 1. Commands in notices (`controller.py`, method `_cmd`)

The Claude branch no longer names a slash command. It prints the path of the launcher the hooks
write (`paths.launcher_path`). Before:

    if self.host.name in ("claude", "copilot"):    # Copilot's TUI runs plugin commands too
    ...
    return f"te --host {self.host.name} {name}"

After:

    if self.host.name == "copilot":    # Copilot's TUI runs plugin commands too
    ...
    te = launcher_command(self.ctx.env) if self.host.name == "claude" else "te"
    return f"{te} --host {self.host.name} {name}"

`launcher_command` is patch 3's helper.

Why: zeph does not ship the standalone plugin's `/tokeneconomizer:<name>` commands, and `te` is not
on PATH, so a bare `te` in a notice does not run.

### 2. `toolprune` defaults to `propose` (`config.py`)

`LiveConfig.toolprune` and `ON_VALUE["toolprune"]` are `"propose"`, upstream `"auto"`. The docstring in
`config.py` and one bullet in `denylist.py` say so. A `toolprune` set in a config file or in
`TE_TOOLPRUNE` still wins, `auto` included.

Why: `auto` writes deny rules into a repository's `.claude/settings.local.json` without being asked.

### 3. Commands the command line prints (`paths.py`, `cli.py`, `repos.py`)

`paths.py` gains `launcher_command`, the launcher's path quoted as a shell word. Every hint that
printed a bare `te ...` in `cli.py` and `repos.py` prints that path. The `--help` text, where `te`
names the program, is unchanged.

Why: as in patch 1, `te` is not on PATH.

### 4. Claude Code only

Every other host's code is removed:

- Deleted: `trace/{antigravity,codex,copilot,cursor,droid,grok,hermes,opencode,pi}.py`, `toolprune/codex.py`, `plugin/probe.py`.
- Trimmed: `plugin/hosts.py` keeps `Host` and `ClaudeCode`; the other hosts' branches, config keys and
  `te` options are gone from the modules that used them. `--host` still accepts `claude`.
- `scripts/te_bootstrap.py` looks for the package only in `$TE_CORE_PATH` and `<plugin>/lib`.
- Patch 1's `_cmd` is now `return f"{launcher_command(self.ctx.env)} --host {self.host.name} {name}"`.

State files and the `claude` host name are unchanged.

Why: zeph is a Claude Code plugin, so the other adapters never ran.

## How to update

1. Check out the new upstream commit and set it in this file and in `THIRD_PARTY.md`.
2. Copy the files listed above again, without the files patch 4 deletes. Keep the exec bits.
3. Reapply the patches above. Drop one only if upstream now does the same.
4. Run `bun run check`, then `bun run check:full` if the hook needs a live check.
