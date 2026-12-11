"""Writing an approved tool-pruning proposal into Claude Code's settings, and taking it back.

Tool pruning decides WHICH tools to drop (`toolprune.ToolingStage`, run by `fold`). A plugin
launches nothing, so the lever is the repository's `.claude/settings.local.json`, read at session
start. A bare-name `permissions.deny` rule removes the tool from the session's tool list, not
merely refusing the call. Verified on 2.1.286: three deny rules took a session from 30 tools to
27, the same list `--disallowed-tools` produced, and the same rules in a project's
`.claude/settings.local.json` took it to 23.

  * `toolprune: auto` writes the file once a proposal forms and the repository's
    sessions have been idle for `toolprune_quiet_minutes` (`fold.apply_pending`), and the next
    session start says so; with `toolprune: propose` (the default) only the person's approval (`te
    toolprune apply`) does. Either way it applies from the NEXT session. A running session keeps
    the tools it started with; a conversation resumed after the change sends the new tools, which
    re-writes its whole history to the prompt cache -- hence the wait.
  * The writer adds and removes exactly the entries it recorded adding (`untool_applied.json`,
    per settings file, since the clones of one repository share its state but not their
    settings); an entry the person wrote is never touched.
  * When the plugin creates the file, it adds the path to `.git/info/exclude`, so a file meant
    to be per-user can never be committed by accident.

Checking what an applied list did, and measuring a request with and without it, is
`toolcheck`'s job.
"""
import json
import os
import time


SETTINGS_REL = os.path.join(".claude", "settings.local.json")

_SETTINGS = {"claude": SETTINGS_REL}


def supports(host):
    return host in _SETTINGS


def unit(host, plural=False):
    return "tools" if plural else "tool"


def settings_path(repo_root, host="claude"):
    return os.path.join(repo_root, _SETTINGS.get(host, SETTINGS_REL))


def _read_text(path):
    """The text of the settings file at `path`, read without following a symlink there.

    `_guard_target` looks at the path first, but the checkout can swap the file for a link to
    a user-level configuration before it is read, and what is read is written back."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), encoding="utf-8") as fh:
        return fh.read()


def _read_settings(path):
    """The settings object at `path`: {} when there is no file. A file that is there but is not
    a JSON object is refused rather than written over -- it is the person's, and a parse error
    is no reason to replace what they had in it."""
    try:
        text = _read_text(path)
    except FileNotFoundError:
        return {}
    except OSError as e:
        raise RuntimeError(f"cannot read {path}: {e}")
    if not text.strip():
        return {}
    try:
        obj = json.loads(text)
    except ValueError as e:
        raise RuntimeError(f"refusing to edit {path}: it is not valid JSON ({e}); fix it first")
    if not isinstance(obj, dict):
        raise RuntimeError(f"refusing to edit {path}: it is not a JSON object")
    return obj


def _guard_target(repo_root, path):
    """Refuse a write that a symlink would carry out of the repository.

    The settings path is the repository's, so a checkout decides what it is: a `.claude` that
    is a symlink, or a settings file that is one, would land the write somewhere else -- a
    user-level configuration, another project."""
    root = os.path.realpath(repo_root)
    parent = os.path.realpath(os.path.dirname(path))
    if os.path.islink(path) or os.path.commonpath([root, parent]) != root:
        raise RuntimeError(f"refusing to write {path}: it is, or goes through, a symlink that "
                           "leads out of the repository")


def _open_tmp(tmp):
    """Open the temporary file `tmp` for writing, never through a link.

    `_guard_target` checks the final path, and a checkout decides what sits at the temporary
    name too: a symlink planted there would carry the write to its target, a user-level
    configuration for one. An old entry is removed and a new file created exclusively."""
    if os.path.lexists(tmp):
        os.unlink(tmp)
    flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_BINARY", 0))
    return os.fdopen(os.open(tmp, flags, 0o666), "w", encoding="utf-8")


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".te.tmp"
    with _open_tmp(tmp) as fh:
        json.dump(obj, fh, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def _exclude_from_git(repo_root, rel=SETTINGS_REL):
    """Append `rel` to `.git/info/exclude` (local-only ignore), idempotently."""
    from .paths import _git_common_dir
    gitdir = _git_common_dir(repo_root)
    if not gitdir:
        return False
    # A `.git` FILE names its git directory, so a checkout could point it anywhere: follow it
    # only to something that is a git directory, and never write through a symlinked `info` or
    # `exclude`.
    if (os.path.isfile(os.path.join(repo_root, ".git"))
            and not os.path.isfile(os.path.join(gitdir, "HEAD"))):
        return False
    path = os.path.join(gitdir, "info", "exclude")
    if os.path.islink(os.path.dirname(path)) or os.path.islink(path):
        return False
    entry = "/" + rel.replace(os.sep, "/")
    try:
        existing = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        if entry in existing.split():
            return True
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(("" if existing.endswith("\n") or not existing else "\n")
                     + "# added by TokenEconomizer (per-user tool deny list)\n" + entry + "\n")
        return True
    except OSError:
        return False


# What the writer added, per settings file: clones and worktrees of one repository share its
# state (and so its proposal), but each checkout has its own settings file. Up to 0.1.0 the
# record held one file's entries (`{"tools", "path"}`); that shape is still read.
APPLIED = "untool_applied.json"


def _canon(path):
    return os.path.realpath(path) if path else ""


def applied_by_path(doc):
    """{settings file: [entries the plugin added to it]} from an `untool_applied.json`."""
    if isinstance(doc.get("by_path"), dict):
        return {_canon(p): list(t or []) for p, t in doc["by_path"].items()}
    if doc.get("tools"):
        return {_canon(doc.get("path") or ""): list(doc["tools"])}
    return {}


def kept_by_path(doc):
    """{settings file: [entries the person gave back with `restore`]}: never applied again by
    `toolprune: auto`, which would otherwise remove them at the next fold."""
    kept = doc.get("kept")
    return {_canon(p): list(t or []) for p, t in kept.items()} if isinstance(kept, dict) else {}


def write_applied(store, by_path, kept=None):
    doc = store.read(APPLIED) or {}
    kept = kept_by_path(doc) if kept is None else kept
    store.write(APPLIED, {"by_path": {p: sorted(t) for p, t in by_path.items() if t},
                          "kept": {p: sorted(t) for p, t in kept.items() if t},
                          "updated": time.time()})


def kept_for(store, repo_root, host="claude"):
    """What the person gave back in this checkout, which `auto` must leave alone."""
    return list(kept_by_path(store.read(APPLIED) or {}).get(
        _canon(settings_path(repo_root, host))) or [])


def set_kept(store, repo_root, host, add=(), remove=()):
    """Mark entries as given back by the person (`restore`), or no longer (`apply` by name)."""
    doc = store.read(APPLIED) or {}
    kept = kept_by_path(doc)
    path = _canon(settings_path(repo_root, host))
    kept[path] = sorted((set(kept.get(path) or []) | set(add)) - set(remove))
    write_applied(store, applied_by_path(doc), kept)


def applied(store, path=None):
    """What the plugin added to the settings file at `path`; without one, to any checkout's."""
    by = applied_by_path(store.read(APPLIED) or {})
    if path is None:
        return sorted(set().union(*by.values())) if by else []
    return list(by.get(_canon(path)) or by.get("") or [])


def applied_for(store, repo_root, host="claude"):
    """What the plugin added to this checkout's settings file for `host`."""
    return applied(store, settings_path(repo_root, host))


def _record(store, items, path):
    by = applied_by_path(store.read(APPLIED) or {})
    by.pop("", None)
    by[_canon(path)] = sorted(items)
    write_applied(store, by)


# ---- Claude Code's deny rules --------------------------------------------------------------
def apply(repo_root, tools, store, host="claude"):
    """Write `tools` into the deny rules. Returns those newly added."""
    path = settings_path(repo_root, host)
    _guard_target(repo_root, path)
    created = not os.path.exists(path)
    data = _read_settings(path)
    lst = data.setdefault("permissions", {}).setdefault("deny", [])
    added = [t for t in tools if t not in lst]
    if not added:
        return []
    lst.extend(added)
    # Recorded before written, as `restore` writes before it forgets: whichever write fails, the
    # record still covers every entry of the plugin's in the file, so `restore` can take it back.
    _record(store, set(applied(store, path)) | set(added), path)
    write_json(path, data)
    if created:
        _exclude_from_git(repo_root, _SETTINGS[host])
    return added


def restore(repo_root, store, tools=None, host="claude"):
    """Remove entries this plugin added (all of them, or just `tools`). Returns removed."""
    mine = set(applied(store, settings_path(repo_root, host)))
    target = mine if not tools else mine & set(tools)
    if not target:
        return []
    path = settings_path(repo_root, host)
    _guard_target(repo_root, path)
    data = _read_settings(path)
    holder = data.get("permissions") or {}
    lst = holder.get("deny") or []
    kept = [r for r in lst if r not in target]
    removed = [r for r in lst if r in target]
    if "deny" in holder:
        holder["deny"] = kept
        if not kept:
            holder.pop("deny")
        if not holder:
            data.pop("permissions", None)
        write_json(path, data)
    _record(store, mine - target, path)
    return removed
