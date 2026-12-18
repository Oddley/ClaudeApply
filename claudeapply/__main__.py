"""Entry point: python -m claudeapply <command> (ClaudeApply ADR-0003)."""

import argparse
import os
import sys


def main(argv=None) -> int:
    # The version gate runs before anything that needs 3.11 (tomllib) is imported, so an old
    # Python gets a check-env style report instead of a traceback.
    from claudeapply.core.envcheck import old_python_report
    report = old_python_report(sys.version_info[:2])
    if report:
        print(report, file=sys.stderr)
        return 1

    from claudeapply.core.errors import plain_message
    from claudeapply.shell import cmd_build, cmd_fetch, cmd_lint, cmd_misc

    # Windows consoles default to a legacy code page; findings include characters like the em dash.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="python -m claudeapply",
                                     description="Tailored resumes and cover letters from a growing profile.")
    parser.add_argument("--debug", action="store_true",
                        help="Show the full traceback on an unexpected error (or set CLAUDEAPPLY_DEBUG=1).")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd_build.add_parser(sub)
    cmd_fetch.add_parser(sub)
    cmd_lint.add_parser(sub)
    cmd_misc.add_parsers(sub)
    args = parser.parse_args(argv)
    debug = args.debug or os.environ.get("CLAUDEAPPLY_DEBUG") == "1"
    try:
        return args.run(args) or 0
    except Exception as err:  # SystemExit (fail) and Ctrl-C pass through; anything else is reported plainly
        if debug:
            raise
        print(f"ERROR: {plain_message(err)}\n(Re-run with --debug for the full traceback.)", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
