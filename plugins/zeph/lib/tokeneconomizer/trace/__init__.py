"""Reading Claude Code session logs: the one place that knows the file format.

  * `calls`   -- `load_trajectory`: a log as ordered `(name, args, result, ok)` calls;
                 `call_cwds`, `tool_usage`, `strip_rtk_prefix`;
  * `catalog` -- the tool list a session loaded;
  * `claude`  -- the session file: usage, metadata and prompt-turns.

Stdlib only.
"""
from .calls import (RTK_PREFIX_RE, RTK_WORDS, SHELL_TOOLS, TOOL_ROLES, call_cwds,
                    load_trajectory, parse_tool_role, set_tool_roles, strip_rtk_prefix,
                    tool_kind, tool_usage)
from .catalog import catalog_sources, parse_catalog, parse_catalog_with_source, parse_tool_catalog_claude
from .claude import (claude_calls, claude_deferred_tools, claude_history_logs,
                     claude_log_head, claude_project_folder, claude_projects_dir,
                     claude_prompt_count, claude_prompt_turns, claude_safe_session_id,
                     claude_session_usage, claude_subagent_files, claude_tool_usage,
                     claude_turn_answered, claude_turn_interrupted)

__all__ = [
    "RTK_PREFIX_RE", "RTK_WORDS", "SHELL_TOOLS", "TOOL_ROLES", "call_cwds", "load_trajectory",
    "parse_tool_role", "set_tool_roles", "strip_rtk_prefix", "tool_kind", "tool_usage",
    "catalog_sources", "parse_catalog", "parse_catalog_with_source", "parse_tool_catalog_claude",
    "claude_calls", "claude_deferred_tools", "claude_history_logs", "claude_log_head",
    "claude_project_folder", "claude_projects_dir", "claude_prompt_count", "claude_prompt_turns",
    "claude_safe_session_id", "claude_session_usage", "claude_subagent_files",
    "claude_tool_usage", "claude_turn_answered", "claude_turn_interrupted",
]
