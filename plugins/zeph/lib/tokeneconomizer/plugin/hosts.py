"""The Claude Code adapter: hook payloads in, hook outputs out.

JSON on stdin with `session_id`, `transcript_path`, `cwd`, `hook_event_name`, and `tool_name` /
`tool_input` / `tool_response` per tool call; JSON on stdout with
`hookSpecificOutput.additionalContext` and `systemMessage`. Claude Code stamps every event of a
prompt-turn with `prompt_id`. The plugin never stops a turn: the guard's last rung is a notice
telling the person how to (`stop_hint`). A Bash `tool_response` is `{stdout, stderr,
interrupted, ...}` with no exit code, and a non-zero exit comes as `PostToolUseFailure` instead,
so a success is read as 0 where that status covers the command (`claude_success_code`).
"""
import os
import re

from .. import trace

_RESPONSE_KEYS = ("stdout", "stderr", "output", "aggregated_output", "formatted_output",
                  "content", "result", "error", "message")
_EXIT_RE = re.compile(r"(?im)^\s*(?:exit code|process exited with code)[:\s]+(-?\d+)")
RESULT_CAP = 20000      # characters of a tool result the guard folds (errors live early)


def response_text(resp, cap=RESULT_CAP):
    """Best-effort text of a hook's `tool_response`, whatever shape the tool returned."""
    if resp is None:
        return ""
    if isinstance(resp, str):
        return resp[:cap]
    if isinstance(resp, list):
        return "\n".join(x.get("text", "") if isinstance(x, dict) else str(x)
                         for x in resp)[:cap]
    if isinstance(resp, dict):
        if "structuredPatch" in resp:
            return ""
        parts = []
        for k in _RESPONSE_KEYS:
            v = resp.get(k)
            if isinstance(v, str) and v:
                parts.append(v)
            elif isinstance(v, list):
                parts.append("\n".join(x.get("text", "") for x in v if isinstance(x, dict)))
        return "\n".join(parts)[:cap]
    return str(resp)[:cap]


def merge_outputs(*outputs):
    """Combine hook outputs: contexts and notices concatenate, the last stop decision wins."""
    out = {}
    for o in outputs:
        if not o:
            continue
        for k, v in o.items():
            if k == "systemMessage" and out.get(k):
                out[k] = out[k] + "\n" + v
            elif k == "additionalContext" and out.get(k):
                out[k] = out[k] + "\n\n" + v
            elif k == "hookSpecificOutput" and out.get(k):
                a = out[k].get("additionalContext") or ""
                b = v.get("additionalContext") or ""
                out[k] = dict(out[k], **v)
                if a and b:
                    out[k]["additionalContext"] = a + "\n\n" + b
            else:
                out[k] = v
    return out


class Host:
    name = "?"
    # How a person stops a turn, for the loop guard's notice: in the agent's own UI, and in a
    # headless run (one prompt, so stopping the turn ends the run).
    interrupt = "Interrupt the agent to stop it."
    end_run = "Press Ctrl+C to end the run."

    def session_id(self, p):
        return str(p.get("session_id") or "")

    def transcript(self, p):
        return p.get("transcript_path") or ""

    def cwd(self, p, env):
        return p.get("cwd") or env.get("CLAUDE_PROJECT_DIR") or os.getcwd()

    def env_session_id(self, env):
        """The session a `te` command runs inside, from its shell's environment ("" if none is
        named)."""
        return str(env.get("TE_SESSION_ID") or "")

    def turn_key(self, p):
        return ""

    def is_subagent(self, p):
        return bool(p.get("agent_id"))

    def context(self, event, text):
        return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}

    def notice(self, text):
        return {"systemMessage": text}

    def stop_hint(self, headless):
        return self.end_run if headless else self.interrupt


    def relay(self, text):
        """What the model is asked, so that it passes `text` on to the person, word for word.
        The notice is the person's to act on: it does not change the model's task."""
        return ("TokenEconomizer, a plugin the user runs, has a notice for them, and their main "
                "view does not show plugin messages. Put this line, word for word, in your next "
                f"message to the user, and again in your final reply:\n\n{text}\n\nIt is for "
                "the user to act on; it does not change your task.")

    def headless(self, env, transcript=None):
        return False

    def tool_call(self, p):
        """(tool_name, args, result_text, exit_code_or_None) for a PostToolUse payload, or for
        a PostToolUseFailure one: Claude Code reports a call that failed -- a non-zero exit, a
        refused command, a file that is not there -- only there, with an `error` string
        ("Exit code 2\nls: cannot access ...") and no `tool_response` (2.1.299)."""
        args = p.get("tool_input") if isinstance(p.get("tool_input"), dict) else {}
        resp = _failure_response(p) or p.get("tool_response")
        return str(p.get("tool_name") or ""), args, response_text(resp), _exit_code(resp)

    # -- the finished session, in the shapes the mechanisms read --------------------------
    def mechanism_trace(self, transcript_path, workdir):
        """Path of a trace `trace.load_trajectory` reads, for the finished session."""
        return transcript_path if transcript_path and os.path.exists(transcript_path) else None

    def session_usage(self, transcript_path):
        raise NotImplementedError

    def prompt_count(self, transcript_path):
        """How many prompts the finished session ran; None where the log does not say."""
        return None


    def last_active(self, transcript_path, session):
        """When a session that never said it ended last did anything (`session`: its state)."""
        return os.path.getmtime(transcript_path)


    def tool_usage(self, trace_path):
        return trace.tool_usage(trace_path)

    def history(self, env, extra_dirs=()):
        """The agent's own session logs, for importing a repository's earlier sessions:
        [{"session_id", "folder", "path", "mtime", "size"}]. Nothing, where the agent keeps none
        the plugin reads."""
        return []

    # -- the session-log details the history import reads ---------------------------------
    def log_head(self, path):
        """`{cwd, started, entrypoint?}` for a session log: the header the import filters on."""
        return trace.claude_log_head(path)

    def safe_session_id(self, sid):
        return trace.claude_safe_session_id(sid)

    def prompt_turns(self, path):
        return trace.claude_prompt_turns(path)

    def turn_calls(self, turn_lines):
        return trace.claude_calls(turn_lines)

    def turn_interrupted(self, turn_lines):
        return trace.claude_turn_interrupted(turn_lines)

    def turn_answered(self, turn_lines):
        return trace.claude_turn_answered(turn_lines)

    def folder_matches(self, root, folder):
        """Does a log's folder name this repository's root, when the log's cwd is gone?"""
        return folder in {trace.claude_project_folder(root),
                          trace.claude_project_folder(os.path.realpath(root))}


def _failure_response(p):
    """A PostToolUseFailure payload's `error` as a response; None for any other payload. A
    shell failure names its exit code ("Exit code 2"); other failures carry none."""
    if p.get("tool_response") is not None or p.get("tool_result") is not None or \
            p.get("error") is None:
        return None
    text = str(p.get("error"))
    m = _EXIT_RE.search(text[:400])
    return dict({"error": text, "result_type": "failure"},
                **({"exit_code": int(m.group(1))} if m else {}))


def _exit_code(resp):
    if isinstance(resp, dict):
        for k in ("exit_code", "exitCode", "returncode", "status_code"):
            v = resp.get(k)
            if isinstance(v, int) and not isinstance(v, bool):
                return v
        meta = resp.get("metadata")
        if isinstance(meta, dict) and isinstance(meta.get("exit_code"), int):
            return meta["exit_code"]
    text = resp if isinstance(resp, str) else next(
        (resp.get(k) for k in ("output",)
         if isinstance(resp, dict) and isinstance(resp.get(k), str)), None)
    if text:
        m = _EXIT_RE.search(text[:400])
        if m:
            return int(m.group(1))
    return None


def claude_success_code(name, args, resp=None):
    """The exit status of a Claude Code shell call that came back as a success. Claude Code
    reports a non-zero exit only as a failure (`PostToolUseFailure`, and `is_error` in its log)
    and gives a success no status, so the loop guard read the output's markers instead: a
    passing Playwright run whose exit prints libuv's "Assertion failed", or source read with
    `cat` that mentions an `Error`, counted as failing (#128). 0 when that status covers the work
    the command ran (`loopguard.exit_status_covers`); else None, and the markers decide."""
    from ..loopguard.state import canon_tool
    from ..loopguard.turn import exit_status_covers
    if canon_tool(name) != "bash" or (isinstance(resp, dict) and resp.get("interrupted")):
        return None
    cmd = args.get("command") if isinstance(args, dict) else None
    return 0 if exit_status_covers(cmd) else None


class ClaudeCode(Host):
    name = "claude"
    interrupt = "Press Esc to interrupt it."       # 2.1.306: the running command is killed too
    # 2.1.306 shows a hook's `systemMessage` only in the detailed transcript (Ctrl+O), and
    # `claude -p` prints it not at all; Claude's own reply is in the main view and in the output.

    def turn_key(self, p):
        return str(p.get("prompt_id") or "")

    def tool_call(self, p):
        name, args, text, code = super().tool_call(p)
        if code is None and _failure_response(p) is None:
            code = claude_success_code(name, args, p.get("tool_response"))
        return name, args, text, code

    def env_session_id(self, env):
        # Claude Code exports its session id to the Bash tool's shell (seen on 2.1.304).
        return str(env.get("TE_SESSION_ID") or env.get("CLAUDE_CODE_SESSION_ID") or "")

    def headless(self, env, transcript=None):
        # Observed in a `claude -p` session's hook environment (2.1.285):
        # CLAUDE_CODE_SESSION_ATTENDED=0 and CLAUDE_CODE_ENTRYPOINT=sdk-cli. The attended flag
        # says what matters directly -- is a person watching -- so it wins when present.
        attended = str(env.get("CLAUDE_CODE_SESSION_ATTENDED", "")).strip()
        if attended in ("0", "1"):
            return attended == "0"
        return str(env.get("CLAUDE_CODE_ENTRYPOINT", "")).startswith("sdk")

    def mechanism_trace(self, transcript_path, workdir):
        """The session's log, followed by each of its subagents' (`<session>/subagents/`): the
        calls a subagent made are only there, and belong to the session that spawned it, as its
        tokens and tools do."""
        main = super().mechanism_trace(transcript_path, workdir)
        subs = trace.claude_subagent_files(main) if main else []
        if not subs:
            return main
        out = os.path.join(workdir, "claude_trace.jsonl")
        with open(out, "wb") as dst:
            for path in [main] + subs:
                try:
                    with open(path, "rb") as src:
                        data = src.read()
                except OSError:
                    continue
                dst.write(data if not data or data.endswith(b"\n") else data + b"\n")
        return out

    def session_usage(self, transcript_path):
        return trace.claude_session_usage(transcript_path)

    def prompt_count(self, transcript_path):
        return trace.claude_prompt_count(transcript_path)

    def tool_usage(self, trace_path):
        return trace.claude_tool_usage(os.path.realpath(trace_path))

    keeps_history = True

    def history(self, env, extra_dirs=()):
        """Every top-level log under `$CLAUDE_CONFIG_DIR/projects` (else `~/.claude/projects`)
        and the `extra_dirs` (each a `projects` folder, or a config folder holding one); a
        session filed in two of them is listed once, from the first."""
        dirs = [trace.claude_projects_dir(env)]
        for d in extra_dirs or ():
            d = os.path.expanduser(str(d))
            dirs.append(os.path.join(d, "projects") if os.path.isdir(os.path.join(d, "projects"))
                        else d)
        out, seen, seen_dirs = [], set(), set()
        for d in dirs:
            real = os.path.realpath(d)
            if real in seen_dirs:
                continue
            seen_dirs.add(real)
            for folder, path, mtime, size in trace.claude_history_logs(d):
                sid = os.path.basename(path)[:-len(".jsonl")]
                if sid in seen:
                    continue
                seen.add(sid)
                out.append({"session_id": sid, "folder": folder, "path": path, "mtime": mtime,
                            "size": size})
        return out


HOSTS = {"claude": ClaudeCode}
