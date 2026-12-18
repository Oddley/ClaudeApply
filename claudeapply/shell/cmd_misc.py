"""Small commands: clean-url, new-intake, check-env."""

import datetime
import importlib.util
import sys
from pathlib import Path

from claudeapply.core.ats import JobPosting
from claudeapply.core.config import parse_config, unknown_config_keys
from claudeapply.core.envcheck import EnvFacts, assess, warnings
from claudeapply.core.intake import intake_filename, intake_markdown
from claudeapply.core.urls import clean_url
from claudeapply.shell.render import find_renderer
from claudeapply.shell.workspace import drafts_dir, fail, load_config, me_dir, read_config_raw, read_sample_name


def add_parsers(sub):
    p = sub.add_parser("clean-url", help="Print the canonical form of a job URL.")
    p.add_argument("url")
    p.set_defaults(run=run_clean_url)

    p = sub.add_parser("new-intake", help="Write an intake file from a JD obtained by browser or paste.")
    p.add_argument("--company", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--location", default="")
    p.add_argument("--url", default="")
    p.add_argument("--via", choices=("browser", "paste"), default="paste")
    p.add_argument("--text-file", required=True, help="File holding the JD text.")
    p.set_defaults(run=run_new_intake)

    p = sub.add_parser("check-env", help="Check Python, dependencies, renderer, and me/config.toml.")
    p.set_defaults(run=run_check_env)


def run_clean_url(args):
    print(clean_url(args.url))
    return 0


def run_new_intake(args):
    cfg = load_config()
    text = Path(args.text_file).read_text(encoding="utf-8").strip()
    if not text:
        fail(f"{args.text_file} is empty")
    posting = JobPosting(args.title, args.company, args.location, text)
    path = drafts_dir() / intake_filename(args.company, args.title)
    if path.exists():
        fail(f"Intake already exists: {path}")
    url = clean_url(args.url) if args.url else "(none)"
    path.write_text(intake_markdown(posting, url, args.via, datetime.date.today().isoformat(),
                                    cfg.output.layout), encoding="utf-8")
    print(f"Intake: {path}")
    return 0


def run_check_env(args):
    me = me_dir()
    config_error, browser, unknown, user_name = "", "", (), ""
    if me.exists():
        try:
            raw = read_config_raw(me)
            browser = parse_config(raw).render.browser
            unknown = unknown_config_keys(raw)
            user_name = raw["user"]["name"]
        except FileNotFoundError:
            config_error = "me/config.toml is missing"
        except Exception as err:  # any parse failure is reported, not raised
            config_error = str(err)
    renderer = find_renderer(browser)
    facts = EnvFacts(python_version=sys.version_info[:2],
                     has_pypdf=importlib.util.find_spec("pypdf") is not None,
                     renderer=renderer.name if renderer else "",
                     me_exists=me.exists(), config_error=config_error, unknown_config_keys=unknown,
                     user_name=user_name, sample_name=read_sample_name())
    checks = assess(facts)
    for c in checks:
        print(f"[{'ok' if c.ok else 'FAIL'}] {c.name}: {c.detail}" + ("" if c.ok else f"\n       fix: {c.fix}"))
    for w in warnings(facts):
        print(f"[warn] {w}")
    print(f"me folder: {me}")
    return 0 if all(c.ok for c in checks) else 1
