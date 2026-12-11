"""The tool catalog a session loaded: `{tool_name: description}`.

Tool pruning needs the full list a session was offered, not only the tools it called. Claude
Code's `system` init event of `stream-json` names the loaded tools; their descriptions are a
static property of the CLI build, joined from a snapshot (`claude_tool_catalog.json`).
"""
import json
import os


# Claude Code writes no debug log of tool schemas. Its `stream-json` init event carries the
# loaded tool NAMES; the descriptions are a static property of the CLI build, snapshotted once
# into claude_tool_catalog.json and joined against the live names.
_CLAUDE_CATALOG_SNAPSHOT = os.path.join(os.path.dirname(__file__),
                                        "claude_tool_catalog.json")


def _load_claude_catalog_snapshot(path=None):
    p = path or _CLAUDE_CATALOG_SNAPSHOT
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def parse_tool_catalog_claude(transcript_text, max_desc=200, snapshot=None):
    """Extract {tool_name: short_description} for a Claude Code run. Reads the loaded
    tool NAMES from the transcript's `system` init event and joins them to the
    description snapshot (claude_tool_catalog.json). Names present in the transcript
    but missing from the snapshot get an empty description (the classifier still sees
    the name); snapshot entries whose tool was NOT loaded this run are skipped, so the
    catalog reflects what the agent was actually sent. Returns {} if no system event."""
    if not transcript_text:
        return {}
    snap = snapshot if snapshot is not None else _load_claude_catalog_snapshot()
    names = []
    for line in transcript_text.splitlines():
        line = line.strip()
        if not line or '"type"' not in line or '"system"' not in line:
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if isinstance(ev, dict) and ev.get("type") == "system" and isinstance(
                ev.get("tools"), list):
            names = ev["tools"]
            break
    return {n: (snap.get(n, "") or "")[:max_desc] for n in names}


def _read(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def catalog_sources(run_dir_path, agent):
    """[(source_name, {tool: desc}), ...] for every catalog source that yielded tools."""
    cat = parse_tool_catalog_claude(_read(os.path.join(run_dir_path, "transcript.jsonl")))
    return [("claude_transcript", cat)] if cat else []


def _catalog_rank(item):
    """Richest-first: prefer a source with descriptions, then one with more tools."""
    _, cat = item
    return (sum(1 for v in cat.values() if v), len(cat))


def parse_catalog_with_source(run_dir_path, agent):
    """({tool: desc}, source_name) -- the richest catalog available for this run dir.

    source_name is None when NO source produced anything. Callers should treat that as a
    defect signal, not as an empty catalog: an empty catalog makes tool pruning a no-op.
    """
    srcs = catalog_sources(run_dir_path, agent)
    if not srcs:
        return {}, None
    name, cat = max(srcs, key=_catalog_rank)
    return cat, name


def parse_catalog(run_dir_path, agent):
    """The loaded tool catalog ({name: desc}) from a task's run dir; {} if unavailable."""
    return parse_catalog_with_source(run_dir_path, agent)[0]
