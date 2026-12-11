"""Locate the `tokeneconomizer` package and run the hook dispatcher (`hook`) or the command line
(`cli`), both in `tokeneconomizer.plugin`.

The package is found in `$TE_CORE_PATH` (a checkout you point at explicitly), else in
`<plugin root>/lib`. When neither has it, a hook answers `{}` as always, and says why once in the
plugin's errors.log.

This file must stay importable by any Python 3 so that an old interpreter can still answer a
hook with `{}` instead of a syntax error: no f-strings, no annotations, nothing newer than 3.0.
"""
import os
import sys

MIN_VERSION = (3, 10)

def _state_home():
    return os.environ.get("TOKENECONOMIZER_HOME") or os.path.join(
        os.path.expanduser("~"), ".tokeneconomizer")


def core_path():
    plugin_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for cand in (os.environ.get("TE_CORE_PATH"), os.path.join(plugin_root, "lib")):
        if cand and os.path.isfile(os.path.join(cand, "tokeneconomizer", "plugin", "hook.py")):
            return cand
    return None


def _say_missing(plugin_root):
    """One line in the plugin's errors.log (not repeated) when the core cannot be found."""
    home = _state_home()
    line = ("bootstrap: the tokeneconomizer package was not found for the plugin at %s; "
            "reinstall the plugin or set TE_CORE_PATH\n" % plugin_root)
    path = os.path.join(home, "errors.log")
    try:
        if os.path.exists(path) and line in open(path, encoding="utf-8", errors="replace").read():
            return
        if not os.path.isdir(home):
            os.makedirs(home)
        open(path, "a", encoding="utf-8").write(line)
    except (IOError, OSError):
        pass


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "hook"
    rest = sys.argv[2:]
    if sys.version_info < MIN_VERSION:
        if mode == "hook":
            getattr(sys.stdin, "buffer", sys.stdin).read()     # bytes: no locale to decode with
            sys.stdout.write("{}\n")
            return 0
        sys.stderr.write("TokenEconomizer needs Python >= %d.%d (this is %s); set TE_PYTHON\n"
                         % (MIN_VERSION[0], MIN_VERSION[1], sys.version.split()[0]))
        return 1
    # Everything the plugin writes under its state root is derived from the agents' session
    # logs, which the agents keep private; so are these files.
    os.umask(0o077)
    # Where this plugin is, for the stable launcher the hooks keep (`paths.ensure_launcher`).
    os.environ["TE_PLUGIN_ROOT"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    core = core_path()
    if core:
        sys.path.insert(0, core)
    try:
        if mode == "hook":
            from tokeneconomizer.plugin import hook
            return hook.main(rest)
        from tokeneconomizer.plugin import cli
        return cli.main(rest)
    except ImportError:
        if core is None:
            _say_missing(os.environ["TE_PLUGIN_ROOT"])
            if mode != "hook":
                sys.stderr.write("TokenEconomizer: its core package was not found next to the "
                                 "plugin at %s (see ~/.tokeneconomizer/errors.log)\n"
                                 % os.environ["TE_PLUGIN_ROOT"])
                return 1
        if mode == "hook":
            sys.stdout.write("{}\n")
            return 0
        raise


if __name__ == "__main__":
    sys.exit(main())
