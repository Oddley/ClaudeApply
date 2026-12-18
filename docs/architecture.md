# Architecture

ClaudeApply is a small Python package, `claudeapply`, with one entry point: `python -m claudeapply <command>`. Claude does the judgment (choosing a variant, gap analysis, writing); the package does every step with a single right answer (ClaudeApply ADR-0003).

## Layout

```
claudeapply/
  core/     pure functions and frozen dataclasses; no I/O, no clock (PUG ADR-0004/0005)
  shell/    commands, files, HTTP, PDF renderers, pypdf
tests/core/ unit tests for core only (PUG ADR-0010)
tests/integration/ one golden-path build test, skipped without a renderer
examples/sample/  format reference (the author's abbreviated profile); never copied into me/
docs/config-reference.toml  every config key with its default
me/       the real user's data, git-ignored (ClaudeApply ADR-0001)
```

| Core module | Decides |
|---|---|
| `config.py` | Parses `config.toml` into frozen types; all defaults live here and in `docs/config-reference.toml` |
| `writing_defaults.py` | Built-in AI-tell word and phrase flags with fix hints |
| `lint.py` | Writing findings, closing sentence, closer clashes |
| `urls.py` | Canonical job URLs, host keys |
| `ats.py` | ATS detection, API URLs, payload and JSON-LD parsing into `JobPosting` |
| `fetch_ladder.py` | Fetch method order per host; immutable registry updates |
| `layout.py` | Zoom steps for fitting, blank-page trimming, keep-together split detection, output file plan |
| `page_spec.py` | Page size, margins, and zoom as Chromium CSS or wkhtmltopdf arguments |
| `intake.py` | Intake file name and skeleton |
| `envcheck.py` | Readiness verdicts from facts the shell gathers |

| Command | Does |
|---|---|
| `check-env` | Python, pypdf, renderer, `me/` and config validity |
| `fetch <url>` | Fetch ladder; writes the intake file; `--record` logs a manual rung |
| `new-intake` | Intake file from browser-read or pasted text |
| `clean-url <url>` | Canonical URL |
| `lint <letter.html>` | Writing flags; exit 1 if any |
| `build` | Theme, fit, keep-together check, merge/separate, write to `me/output/` |

## Running tests

```
python -m unittest discover -s tests -t .
```

Stdlib `unittest` only, so contributors need nothing beyond the runtime requirements.

## Extending

- **A new ATS:** add match, API-URL, and parse functions plus one `_Ats` entry in `core/ats.py`; tests first, from a saved sample payload.
- **A new preference:** default and comment in `docs/config-reference.toml`, parser in `core/config.py`, tests in `tests/core/test_config.py` (ClaudeApply ADR-0002).
- **A new renderer:** a class in `shell/render.py` with `name` and `render(...)`, plus a branch in `find_renderer` (ClaudeApply ADR-0005).
