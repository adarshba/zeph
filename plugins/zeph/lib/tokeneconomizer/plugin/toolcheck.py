"""Asking the `claude` CLI what tools a session really loads.

  * `refresh_catalog` -- the tool list a fresh session loads, recorded so pruning sees the
                         always-loaded tools, not only the ones a session used;
  * `measure`         -- one request with and without a proposal: two small `claude -p`
                         requests on the cheapest model.
"""
import json
import os
import signal
import subprocess
import tempfile
import threading
import time

from . import adapter as live_adapter
from .denylist import write_json as _write_json
from .sidecall import claude_cli, claude_flags, claude_json


def _init_tools(extra_args, cli=None, timeout=60):
    """Tool list from a `claude -p` session's init event; the process is killed right after it,
    before the model is asked anything."""
    cli = cli or claude_cli()
    env = dict(os.environ, TE_SIDECALL="1")
    cmd = [cli, "-p", "Reply with OK", "--output-format", "stream-json", "--verbose",
           "--model", "haiku", "--max-turns", "1"] + claude_flags(cli) + list(extra_args)
    with tempfile.TemporaryDirectory(prefix="te-probe-", ignore_cleanup_errors=True) as cwd:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace", env=env,
                             cwd=cwd, start_new_session=os.name != "nt")
        tools, version = None, None
        # A probe that prints nothing never ends the loop below, so a deadline checked per line
        # would never be reached: the timer kills the probe, its pipe closes, and the loop ends.
        timer = threading.Timer(timeout, _kill_tree, [p])
        timer.daemon = True
        timer.start()
        try:
            for line in p.stdout:
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(ev, dict):
                    continue
                if ev.get("type") == "system" and ev.get("subtype") == "init":
                    tools, version = ev.get("tools"), ev.get("claude_code_version")
                    break
        finally:
            timer.cancel()
            _kill_tree(p)
    return tools, version


def _kill_tree(p):
    """Kill the probe and what it started. The MCP servers a session launches outlive a plain
    `kill()`, and on Windows they keep the probe's temporary directory, their cwd, in use."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    else:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
    p.kill()
    p.wait()


def refresh_catalog(state_root, cli=None):
    """Record the tool list a fresh session loads on this machine."""
    tools, version = _init_tools([], cli=cli)
    if not tools:
        raise RuntimeError("could not read the tool list from a `claude -p` init event")
    path = live_adapter.catalog_path(state_root, "claude")
    _write_json(path, {"tools": sorted(tools), "claude_code_version": version,
                       "probed_at": time.time()})
    return path, sorted(tools)


def _prompt_tokens(extra_args, cli=None, timeout=180):
    cli = cli or claude_cli()
    env = dict(os.environ, TE_SIDECALL="1")
    cmd = [cli, "-p", "Reply with exactly: OK", "--output-format", "json", "--model", "haiku",
           "--max-turns", "1"] + claude_flags(cli) + list(extra_args)
    # ignore_cleanup_errors: on Windows an MCP server the session started can still hold the cwd
    # when `claude` exits (WinError 32), as in `_init_tools`.
    with tempfile.TemporaryDirectory(prefix="te-measure-", ignore_cleanup_errors=True) as cwd:
        out = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", env=env,
                             cwd=cwd, timeout=timeout)
    data = claude_json(out.stdout)
    u = data.get("usage") or {}
    total = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens",
                                             "cache_creation_input_tokens"))
    if out.returncode or data.get("is_error") or not total:
        # A failed probe would otherwise count as 0 tokens, and the whole request as saved.
        what = f"exited {out.returncode}" if out.returncode else "reported no usage"
        raise RuntimeError(f"`claude -p` {what}: "
                           + ((out.stderr or out.stdout or "").strip()[:300] or "no output"))
    return total, data.get("total_cost_usd")


def measure(tools, cli=None):
    """Prompt tokens of two small requests, with and without `tools` removed."""
    if not tools:
        return None
    cli = cli or claude_cli()
    full, c1 = _prompt_tokens([], cli=cli)
    # The deny list as a settings file, not `--disallowed-tools` on argv: hundreds of names
    # overflow cmd.exe's 8191-character line when `claude` is the npm `claude.cmd` shim. Bare-name
    # deny rules remove the same tools (see `denylist`), and are what `toolprune apply` writes.
    with tempfile.TemporaryDirectory(prefix="te-deny-", ignore_cleanup_errors=True) as d:
        settings = os.path.join(d, "settings.json")
        _write_json(settings, {"permissions": {"deny": list(tools)}})
        lean, c2 = _prompt_tokens(["--settings", settings], cli=cli)
    return {"tools": list(tools), "prompt_tokens_full": full, "prompt_tokens_lean": lean,
            "saved_per_request": full - lean,
            "probe_cost_usd": round((c1 or 0) + (c2 or 0), 4)}
