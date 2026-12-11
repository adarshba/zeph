"""Side calls -- the proposer, the stuck judge, the nudge writer -- through the `claude` CLI.

The mechanisms call an optimizer as `runner(prompt, model) -> (text, effective_tokens)`
(`runner.AgentRunner.optimizer_call`). Here it goes through the CLI the user is already signed in
to, so no extra API key is needed and the call is billed where the session is:
`claude -p --output-format json --tools "" --max-turns 1`, with none of the person's MCP servers
(`--strict-mcp-config` and an empty `--mcp-config`, where the CLI has them), on `paid_model`
(default `haiku`). This is a deliberate departure from the experiments, which ran every optimizer
call on the agent's own model so overhead could not look cheaper than the arm it was charged to;
in a user's session the cheapest capable model is the right default, and the ledger records the
real cost either way.

Every side call runs with `TE_SIDECALL=1`, which the plugin's hook entry point treats as "do
nothing": without it the nested agent would run this plugin's hooks and recurse. A call that
returns no reply -- a CLI that is not signed in, say -- leaves one line in the plugin's
errors.log, which `te doctor` shows. One that answered it is not signed in also pauses side
calls (`paused`): every later call would fail the same way. Nothing here runs unless
micro-skills is on (the proposer) or the loop guard is (the judge and the nudge writer).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from . import accounting


TIMEOUT_S = 180


def _env():
    return dict(os.environ, TE_SIDECALL="1")


# What a CLI says when it is not signed in, such as Claude Code's "Please run /login".
_SIGNED_OUT_RE = re.compile(r"To authenticate|/login\b|\b[Nn]ot (?:logged|signed) in")


def _log(text):
    """One entry in the plugin's errors.log, which `te doctor` shows."""
    import time
    from .paths import state_root
    try:
        root = state_root()
        os.makedirs(root, exist_ok=True)
        with open(os.path.join(root, "errors.log"), "a", encoding="utf-8") as fh:
            fh.write(f"--- {time.strftime('%Y-%m-%dT%H:%M:%S')} {text}")
    except OSError:
        pass


def _noted(host, call):
    """`call`, with a side call that raises noted in errors.log before it propagates. Both
    callers catch it -- the judge records a short `runner-error`, the proposer skips its tick --
    so without this note a CLI that keeps failing would leave no trace of why. One line, and
    never the command: most hosts take the prompt on argv, a `TimeoutExpired` names its whole
    command, and `te doctor` prints this file's tail."""
    def run(prompt, model="agent"):
        try:
            return call(prompt, model)
        except subprocess.TimeoutExpired as e:
            _log(f"sidecall {host}: no reply (timed out after {e.timeout:g}s)\n")
            raise
        except subprocess.CalledProcessError as e:
            _log(f"sidecall {host}: no reply (exit {e.returncode})\n")
            raise
        except Exception as e:
            what = " ".join(str(e).split())[:200]
            _log(f"sidecall {host}: failed ({type(e).__name__}: {what})\n")
            raise
    run.__wrapped__ = call
    return run


def _no_reply(host, out):
    """Note a side call that came back empty, which nothing else would show.
    A CLI that said it is not signed in pauses the host's side calls."""
    import time
    from .paths import state_root
    stderr = getattr(out, "stderr", "") or ""
    tail = " ".join((stderr + " " + (getattr(out, "stdout", "") or "")).split())[-300:]
    _log(f"sidecall {host}: no reply (exit {getattr(out, 'returncode', '?')}) {tail}\n")
    try:
        root = state_root()
        if _SIGNED_OUT_RE.search(stderr + (getattr(out, "stdout", "") or "")):
            path = _pause_path(host, root)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"at": time.time(), "reason": tail[-200:]}, fh)
    except OSError:
        pass


def _pause_path(host, root=None):
    from .paths import state_root
    return os.path.join(root or state_root(), "hosts", host, "sidecall.json")


def paused(host, root=None):
    """The pause on this host's side calls ({"at", "reason"}) since its CLI said it is not
    signed in, or None. `te config set` of `microskills` or `loopguard` lifts it (`resume`)."""
    try:
        with open(_pause_path(host, root), encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("at") else None


def resume(host, root=None):
    """Lift the pause; True if there was one."""
    try:
        os.remove(_pause_path(host, root))
        return True
    except OSError:
        return False


def claude_cli():
    """The Claude Code executable to start: `claude` on PATH (with PATHEXT on Windows, so a
    `claude.cmd` shim too), else the native installer's `~/.local/bin/claude` -- which is often
    not on PATH, a shell reaching it through an alias or a profile function that a subprocess
    does not see. Falls back to the bare name, so the error stays the CLI-not-found one."""
    found = shutil.which("claude")
    if found:
        return found
    exe = os.path.expanduser(os.path.join("~", ".local", "bin",
                                          "claude.exe" if os.name == "nt" else "claude"))
    return exe if os.path.isfile(exe) else "claude"


_HELP = {}


def _claude_help(cli):
    """`claude --help`, read once per executable: which flags this Claude Code has."""
    if cli not in _HELP:
        try:
            _HELP[cli] = subprocess.run([cli, "--help"], capture_output=True,
                                        encoding="utf-8", errors="replace", timeout=30,
                                        stdin=subprocess.DEVNULL).stdout or ""
        except (OSError, subprocess.SubprocessError):
            _HELP[cli] = ""
    return _HELP[cli]


def claude_flags(cli=None):
    """`--no-session-persistence` when this Claude Code has it: a side call or a measurement is
    not a session of the person's, and should not appear in their history (`claude --resume`)."""
    cli = cli or claude_cli()
    return ["--no-session-persistence"] if "--no-session-persistence" in _claude_help(cli) else []


def claude_no_mcp(cli, cwd):
    """`--strict-mcp-config` with an empty `--mcp-config`, when this Claude Code has them: a side
    call needs none of the person's MCP servers. `--tools ""` removes only the built-in tools,
    ToolSearch with them, so every MCP server stayed attached and its tools were sent in full:
    with 503 of them (31 servers, Claude Code 2.1.301) a one-line Haiku call came to ~570k
    effective tokens, ~14k without. The empty config is a file in the call's own directory, so no
    `claude.cmd` shim re-quotes it on Windows. Not for the catalog probes, which need the tools."""
    if "--strict-mcp-config" not in _claude_help(cli):
        return []
    path = os.path.join(cwd, "mcp.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"mcpServers": {}}, fh)
    return ["--strict-mcp-config", "--mcp-config", path]


def claude_safe_mode(cli):
    """`--safe-mode` when this Claude Code has it: a side call starts without the person's
    customizations -- CLAUDE.md, installed plugins and their hooks, skills, output styles --
    which it would otherwise load, pay for on every judge and proposer call, and run its hooks
    inside (#162). Auth, model selection and the settings file's `env` still apply (verified on
    2.1.329), so a provider set there is still the one called. Not for the catalog probes, which
    measure the person's real session."""
    return ["--safe-mode"] if "--safe-mode" in _claude_help(cli) else []


def claude_json(stdout):
    """The result object of a `claude -p --output-format json` run, {} when there is none. With
    `"verbose": true` in the person's settings (or `--verbose`), Claude Code prints the whole
    event list instead -- `system`, `assistant`, ..., `result` -- and its `result` event carries
    the fields the object would (#131). Taking the event, rather than passing
    `--settings '{"verbose":false}'`, needs no probe of which flags this Claude Code has."""
    try:
        data = json.loads(stdout or "{}")
    except ValueError:
        return {}
    if isinstance(data, list):
        data = next((ev for ev in reversed(data)
                     if isinstance(ev, dict) and ev.get("type") == "result"), {})
    return data if isinstance(data, dict) else {}


def claude_call(prompt, model="haiku", cli=None, timeout=TIMEOUT_S, effort=""):
    cli = cli or claude_cli()
    with tempfile.TemporaryDirectory(prefix="te-side-", ignore_cleanup_errors=True) as cwd:
        # `--mcp-config` takes several values, so an option follows it, never a bare argument.
        cmd = ([cli, "-p", "--output-format", "json", "--max-turns", "1", "--tools", ""]
               + claude_no_mcp(cli, cwd) + ["--model", model or "haiku"] + claude_flags(cli)
               + claude_safe_mode(cli)
               + (["--effort", effort] if effort and "--effort" in _claude_help(cli) else []))
        out = subprocess.run(cmd, input=prompt, capture_output=True,
                             encoding="utf-8", errors="replace", timeout=timeout, env=_env(),
                             cwd=cwd)
    data = claude_json(out.stdout)
    # An error result carries its message as `result` ("... Please run /login"): not a reply,
    # and a signed-out one pauses the host's side calls.
    failed = data.get("is_error") or not data.get("result")
    if failed:
        _no_reply("claude", out)
    usage = dict(data.get("usage") or {})
    usage["model"] = next(iter(data.get("modelUsage") or {}), None) or (model or "claude")
    eff, _ = accounting.effective(usage)
    return "" if failed else data["result"], eff


# ---- an on-device model for some side calls (`local_model`, `local_roles`) -------------------
# Apple's Foundation Models CLI, `/usr/bin/fm` on macOS 27 with Apple Intelligence on. It runs a
# ~3B model on the Neural Engine and GPU with a 4,096-token window, needs no login or key, and
# takes the prompt on stdin. `--schema` constrains its decoding to a JSON schema, which is what
# makes the judge usable: in free text it often wraps or contradicts its verdict, under a schema
# it returns the object every time. A call it cannot make returns None, and the caller falls back
# to the agent's own CLI, so turning this on never costs a verdict.

# Apple's Foundation Models CLI: macOS 27 ships it here, so it is run by this path, never looked
# up on PATH, and only on macOS.
FM_CLI = "/usr/bin/fm"
FM_TIMEOUT_S = 60
# The judge's verdict, as `loopguard.judge.llm_stuck_judge` parses it.
JUDGE_SCHEMA = {
    "title": "Verdict", "type": "object", "additionalProperties": False,
    "x-order": ["stuck", "confidence", "reason"], "required": ["stuck", "confidence", "reason"],
    "properties": {
        "stuck": {"type": "boolean"},
        "confidence": {"type": "number", "description": "0.0 to 1.0"},
        "reason": {"type": "string", "description": "short leakage-safe justification"}}}
ROLE_SCHEMAS = {"judge": JUDGE_SCHEMA}
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
# `fm models`' line for the on-device model: its mark (a symbol, `✓` or `✗`), then `system`.
_FM_SYSTEM_RE = re.compile(r"^[ \t]*([^\w\s]+)[ \t]+system\b.*$", re.M)
_fm_ok = {}


def _macos():
    return sys.platform == "darwin"


def local_routes(role, config):
    """Whether `local_model` sends `role`'s side call on-device: the settings and the platform
    alone, no subprocess, so a hook can ask on every tool call. Whether the model answers is
    `fm_available`'s to say, in the judge's own job."""
    return (_macos() and getattr(config, "local_model", "off") == "fm"
            and role in (getattr(config, "local_roles", None) or ()))


def _fm_system_ready(cli):
    """(ready, why not) for the on-device model `fm_call` uses, `system`. `fm models` (the new
    name of `fm available` by macOS 27.2.1, which still takes the old one) prints a line per
    provider, `✓ system (...)` or `✗ pcc (...)`, and exits 1 when ANY provider is unavailable --
    Private Cloud Compute is whenever the caller is not the Terminal app, as a hook's job never
    is -- so the `system` line decides, not the exit status (#360). An `fm` that prints no such
    line is asked `fm available`, and its exit status and wording ("System model unavailable:
    ...") are its answer."""
    for sub in ("models", "available"):
        try:
            out = subprocess.run([cli, sub], capture_output=True, encoding="utf-8",
                                 errors="replace", timeout=30, env=_env(),
                                 stdin=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError) as e:
            return False, f"fm {sub}: {type(e).__name__}"
        text = _ANSI_RE.sub("", out.stdout or "")
        line = _FM_SYSTEM_RE.search(text)
        if line:
            return line.group(1) in ("✓", "✔"), f"fm {sub}: {' '.join(line.group(0).split())}"
    if out.returncode == 0 and "unavailable" not in text.lower():
        return True, ""
    first = (text.strip() or _ANSI_RE.sub("", out.stderr or "").strip()).splitlines()
    return False, f"fm available: exit {out.returncode}" + (f": {first[0][:160]}" if first else "")


def fm_available(cli=FM_CLI):
    """Whether `fm` is installed (macOS only) and reports its on-device model ready (once per
    process). Only `local_runner` asks, once `local_model` routes a call on-device, so a model it
    cannot use leaves a line in errors.log rather than a silent fallback."""
    if cli not in _fm_ok:
        ok = False
        if _macos():
            ok, why = _fm_system_ready(cli) if os.access(cli, os.X_OK) else (False, "not installed")
            if not ok:
                _log(f"sidecall fm: {cli} not used ({why}); local_model's side calls go to the "
                     f"agent's CLI\n")
        _fm_ok[cli] = ok
    return _fm_ok[cli]


def fm_call(prompt, schema=None, cli=FM_CLI, timeout=FM_TIMEOUT_S):
    """(text, 0) from the on-device model, or (None, 0) when it gave no usable reply. Greedy
    decoding, so the same digest gets the same verdict; `schema` (a JSON schema dict) constrains
    the output. A prompt over the model's window fails here and falls back."""
    with tempfile.TemporaryDirectory(prefix="te-fm-", ignore_cleanup_errors=True) as tmp:
        cmd = [cli, "respond", "--no-stream", "--greedy"]
        if schema:
            path = os.path.join(tmp, "schema.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(schema, fh)
            cmd += ["--schema", path]
        try:
            out = subprocess.run(cmd, input=prompt, capture_output=True, encoding="utf-8",
                                 errors="replace", timeout=timeout, env=_env(), cwd=tmp)
        except (OSError, subprocess.SubprocessError) as e:
            _log(f"sidecall fm: no reply ({type(e).__name__})\n")
            return None, 0
    text = _ANSI_RE.sub("", out.stdout or "").strip()
    if out.returncode != 0 or not text or text.startswith("Error:"):
        err = _ANSI_RE.sub("", (out.stderr or out.stdout or "").strip())[:200]
        _log(f"sidecall fm: no reply (exit {out.returncode}): {err}\n")
        return None, 0
    return text, 0


def local_runner(role, config, fallback=None):
    """The side-call runner for `role` when `local_model` routes it on-device, else None. On a
    failed local call the runner tries `fallback` (the agent's own runner), so a turned-on local
    model never loses a verdict; with no fallback it returns ''."""
    if not local_routes(role, config) or not fm_available():
        return None
    schema = ROLE_SCHEMAS.get(role)

    def run(prompt, model="agent"):
        text, eff = fm_call(prompt, schema=schema)
        run.answered_locally = text is not None
        if text is not None:
            return text, eff
        return fallback(prompt, model) if fallback is not None else ("", 0)
    run.local = "fm"
    run.answered_locally = False
    return run


def call_name(host_name):
    """How a notice names the side-call command."""
    return f"{host_name} -p"


def runner_for(host_name, config, role=None):
    """The optimizer callable. The caller decides whether a call is allowed: micro-skills'
    proposer when micro-skills is on, the loop guard's judge when the guard is. A call that
    raises is noted in errors.log (`_noted`).

    `role` (`judge`, `nudge`, `proposer`) lets `local_model` run that call on-device instead
    (`local_runner`), falling back to the `claude` CLI when the local call fails."""
    model = config.claude_paid_model or config.paid_model
    effort = config.claude_paid_effort
    kw = {"effort": effort} if effort else {}
    host = _noted(host_name, lambda prompt, _m="agent": claude_call(prompt, model=model or "haiku",
                                                                    **kw))
    if role is not None:
        local = local_runner(role, config, fallback=host)
        if local is not None:
            return local
    return host
