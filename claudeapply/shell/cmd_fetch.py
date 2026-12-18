"""fetch: climb the JD fetch ladder (ClaudeApply ADR-0004) and write an intake file.

Exit codes: 0 fetched and intake written; 3 script rungs exhausted, the
printed NEXT line names the manual rung Claude should try; 1 error.
"""

import datetime
from pathlib import Path

from claudeapply.core.ats import (detect, find_greenhouse_token, parse_api_payload, parse_jsonld_posting,
                                   with_greenhouse_board)
from claudeapply.core.fetch_ladder import plan_ladder, record_outcome
from claudeapply.core.intake import intake_filename, intake_markdown
from claudeapply.core.urls import clean_url, host_of
from claudeapply.shell.http import get_text
from claudeapply.shell.workspace import drafts_dir, fail, load_config, load_registry, save_registry

NEXT_STEP = 3
_MANUAL_INSTRUCTIONS = {
    "browser": "read the page in a browser you can drive, then run new-intake with the text",
    "paste": "ask the user to paste the job description, then run new-intake with the text",
}


def add_parser(sub):
    p = sub.add_parser("fetch", help="Fetch a job description by URL and write its intake file.")
    p.add_argument("url")
    p.add_argument("--record", choices=("browser", "paste"),
                   help="Record the outcome of a manual rung for this URL's host instead of fetching.")
    outcome = p.add_mutually_exclusive_group()
    outcome.add_argument("--ok", action="store_true")
    outcome.add_argument("--failed", action="store_true")
    p.set_defaults(run=run)


def run(args):
    cfg = load_config()
    url = clean_url(args.url)
    host = host_of(url)
    today = datetime.date.today().isoformat()
    registry = load_registry()

    if args.record:
        if not (args.ok or args.failed):
            fail("--record needs --ok or --failed")
        save_registry(record_outcome(registry, host, args.record, ok=args.ok, date=today))
        print(f"Recorded {args.record} {'ok' if args.ok else 'failed'} for {host}")
        return 0

    matches = detect(url)
    ladder = plan_ladder(registry, host, cfg.fetch.allow, has_api=bool(matches))
    print(f"URL: {url}\nLadder for {host}: {' > '.join(ladder) or '(nothing allowed)'}")

    for method in ladder:
        if method not in _SCRIPTED:
            save_registry(registry)
            print(f"NEXT: {method}: {_MANUAL_INSTRUCTIONS[method]}.")
            print(f"Then record it: python -m claudeapply fetch \"{url}\" --record {method} --ok|--failed")
            return NEXT_STEP
        postings = _SCRIPTED[method](url, matches)
        registry = record_outcome(registry, host, method, ok=bool(postings), date=today)
        if postings:
            save_registry(registry)
            path = _write_intake(postings[0], url, method, today, cfg.output.layout)
            print(f"Fetched via {method}: {postings[0].company}: {postings[0].title}\nIntake: {path}")
            return 0
        print(f"{method}: no job description found")

    save_registry(registry)
    fail("every allowed fetch method failed. Ask the user to paste the job description.")


def _via_api(url, matches):
    for match in matches:
        if not match.api_url:
            # Greenhouse on the company's own domain: the board token is only in the page itself.
            token = find_greenhouse_token(get_text(url))
            if not token:
                continue
            match = with_greenhouse_board(match, token)
        postings = parse_api_payload(match, get_text(match.api_url))
        if postings:
            return postings
    return ()


def _via_jsonld(url, matches):
    return parse_jsonld_posting(get_text(url))


_SCRIPTED = {"api": _via_api, "jsonld": _via_jsonld}


def _write_intake(posting, url, method, today, layout) -> Path:
    path = drafts_dir() / intake_filename(posting.company, posting.title)
    if path.exists():
        print(f"Intake already exists; leaving it as is: {path}")
        return path
    path.write_text(intake_markdown(posting, url, method, today, layout), encoding="utf-8")
    return path
