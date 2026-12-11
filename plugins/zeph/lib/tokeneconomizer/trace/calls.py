"""A session's tool calls as one ordered list of `(name, args, result_text, success)`.

`load_trajectory` reads a Claude Code transcript or `stream-json` and returns those tuples.
"""
import fnmatch
import os
import re

from .claude import claude_calls

# rtk can change the COMMAND LINE rather than hook it: the agent is told to
# type `rtk pytest`, `rtk git status`, `rtk proxy <cmd>`. Every classifier that reads a
# command's first token -- the micro-skill vocabulary, a test-run detector -- would otherwise
# stop seeing a test run, a fetch or a repository query. One definition, so the classifiers
# cannot disagree about what counts as the wrapper. `rtk proxy` is rtk's own passthrough (run
# unfiltered, still tracked); a bare `rtk` with no command is left alone. `RTK_WORDS` is the
# wrapper alone, for a classifier that passes over it among other prefixes (`loopguard.turn`).
RTK_WORDS = r"rtk(?:\s+proxy)?"
RTK_PREFIX_RE = re.compile(r"^" + RTK_WORDS + r"\s+(?=\S)")

# The tools whose `command` argument is shell text, lower-cased: Claude Code's Bash, and its
# PowerShell tool on Windows.
SHELL_TOOLS = frozenset({"bash", "powershell"})

# Roles a person can give a tool the mechanisms do not know by name (the `tool_roles`
# setting), such as an MCP server's shell or edit tool, and the built-in tool each role reads
# as. The plugin sets them once per process from its configuration (`set_tool_roles`).
TOOL_ROLES = {"shell": "bash", "edit": "edit", "read": "read"}
_tool_roles = ()


def parse_tool_role(entry):
    """`"mcp__serena__replace_content=edit"` -> `("mcp__serena__replace_content", "edit")`;
    None when the entry names no tool or no known role. A tool may be a glob (`mcp__x__*`)."""
    pattern, sep, role = str(entry).rpartition("=")
    pattern, role = pattern.strip().lower(), role.strip().lower()
    return (pattern, role) if sep and pattern and role in TOOL_ROLES else None


def set_tool_roles(entries):
    """Use these `tool_roles` entries from now on in this process; malformed ones are skipped."""
    global _tool_roles
    _tool_roles = tuple(r for r in map(parse_tool_role, entries or ()) if r)


def tool_kind(name):
    """A tool's name as the mechanisms read it: lower-cased, or, for a tool the person gave a
    role, the built-in tool of that role (`bash`, `edit`, `read`). The first matching entry
    wins."""
    low = (name or "").lower()
    for pattern, role in _tool_roles:
        if fnmatch.fnmatchcase(low, pattern):
            return TOOL_ROLES[role]
    return low


def strip_rtk_prefix(command):
    """`rtk pytest -q` -> `pytest -q`; anything else unchanged."""
    return RTK_PREFIX_RE.sub("", (command or "").lstrip(), count=1)


def load_trajectory(path):
    """Ordered [(tool_name, args, result_text, success)] over a saved session log."""
    if not os.path.exists(path):
        return []
    lines = [l.strip() for l in open(path, encoding="utf-8", errors="replace") if l.strip()]
    return [c[:4] for c in claude_calls(lines)]


def call_cwds(path):
    """The directory each call of `load_trajectory(path)` ran in, aligned with it; None where
    the log does not say. Claude Code's shell keeps its directory between calls, and its
    transcript records it on every entry: after `cd tests && ...`, a bare `python runtests.py`
    runs in `tests/`."""
    if not os.path.exists(path):
        return []
    lines = [l.strip() for l in open(path, encoding="utf-8", errors="replace") if l.strip()]
    return [c[4] for c in claude_calls(lines)]


def tool_usage(path):
    """{tool_name: calls} over a saved session log."""
    counts = {}
    for name, _args, _res, _ok in load_trajectory(path):
        if name:
            counts[name] = counts.get(name, 0) + 1
    return counts
