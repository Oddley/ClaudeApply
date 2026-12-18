"""lint: flag AI-tell writing in a cover letter draft. Claude rewrites; this only detects."""

import time
from pathlib import Path

from claudeapply.core.lint import closer_clashes, closing_sentence, lint_text
from claudeapply.core.text import html_to_text
from claudeapply.shell.workspace import drafts_dir, fail, load_config

_RECENT_SECONDS = 24 * 3600


def add_parser(sub):
    p = sub.add_parser("lint", help="Check a cover letter draft against me/config.toml [writing].")
    p.add_argument("letter", help="Cover letter draft HTML.")
    p.add_argument("--others", nargs="*",
                   help="Other letters whose closers must differ. Default: cover letter drafts changed in the last 24h.")
    p.set_defaults(run=run)


def run(args):
    rules = load_config().writing
    letter = Path(args.letter)
    if not letter.exists():
        fail(f"Letter not found: {letter}")
    for other in args.others or ():
        if not Path(other).exists():
            fail(f"--others file not found: {other}")
    text = html_to_text(letter.read_text(encoding="utf-8"))
    problems = 0

    for f in lint_text(text, rules):
        problems += 1
        print(f"line {f.line}: {f.rule} '{f.match}'" + (f" -> {f.hint}" if f.hint else ""))

    if rules.distinct_closers:
        closer = closing_sentence(text)
        others = [closing_sentence(html_to_text(p.read_text(encoding="utf-8"))) for p in _others(args, letter)]
        for clash in closer_clashes(closer, others):
            problems += 1
            print(f"closer: '{closer}' opens the same way as another letter's '{clash}'")

    print(f"{problems} flag(s)." if problems else "Clean: no flags.")
    return 1 if problems else 0


def _others(args, letter):
    if args.others is not None:
        return [Path(p) for p in args.others if Path(p).resolve() != letter.resolve()]
    cutoff = time.time() - _RECENT_SECONDS
    return [p for p in drafts_dir().glob("Cover_Letter_*.html")
            if p.resolve() != letter.resolve() and p.stat().st_mtime >= cutoff]
