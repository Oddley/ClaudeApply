"""Entry point: python -m claudeapply <command> (ClaudeApply ADR-0003)."""

import argparse
import sys

from claudeapply.shell import cmd_build, cmd_fetch, cmd_lint, cmd_misc


def main(argv=None) -> int:
    # Windows consoles default to a legacy code page; findings include characters like the em dash.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="python -m claudeapply",
                                     description="Tailored resumes and cover letters from a growing profile.")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd_build.add_parser(sub)
    cmd_fetch.add_parser(sub)
    cmd_lint.add_parser(sub)
    cmd_misc.add_parsers(sub)
    args = parser.parse_args(argv)
    return args.run(args) or 0


if __name__ == "__main__":
    sys.exit(main())
