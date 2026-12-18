# ClaudeApply ADR-0001: User Data Lives in `me/`

**Status:** Accepted
**Date:** 2026-12-15
**Deciders:** Branden, Claude
**Applies to:** Always
**Amended:** 2026-12-16 (the shipped example became a real, abbreviated sample; see Amendment); 2026-12-18 (backup and relocation consequence; outer private repo recommended)

## Context

ClaudeApply began as one person's private job-search repository. Their profile, resumes, contact details, application history, and a service-account key all sat next to the code, and the code itself had their surname in output filenames and their spreadsheet ID in a constant. None of that could be published, and none of it was useful to anyone else.

The tool is now public and meant for any user. A user's data is the most valuable and most sensitive thing it touches: career history, contact details, salary expectations, location, and the record of where they applied.

## Decision

**Everything about a specific user lives in one folder, `me/`, which is git-ignored by this repository.** The engine (code, process docs, skills) holds nothing about any real person; the one deliberate exception is the sample below.

- `me/` holds the profile, base resumes, theme CSS, cover letter template, `config.toml`, the fetch-method registry, drafts, and rendered output.
- The location is `./me` by default and can be moved with the `CLAUDEAPPLY_HOME` environment variable, so a user can keep `me/` in its own private repository.
- `examples/sample/` is the author's deliberately published, abbreviated profile, with fake contact details. It is a format reference only: setup never copies it into `me/`, and its content is never used in another user's application. Defaults live in `docs/config-reference.toml`, which setup copies instead.
- Engine code reads user-specific values (name for filenames, page limits, writing rules) from `me/config.toml`, never from constants.

## Reasons

- **One boundary is easy to hold.** "Nothing personal outside `me/`" is checkable by grep; a scattered list of exceptions is not.
- **Users can version their own data.** Pointing `CLAUDEAPPLY_HOME` at a private repo gives the user history and backup without ever mixing it with the public engine.
- **Updates stay painless.** Pulling a new engine version never conflicts with user files.

## Consequences

- Never commit anything under `me/`. Never copy a user's real data into `examples/`, tests, or docs, even as an illustration. The sample's content was chosen line by line by its own author; nothing else goes there.
- New features that need per-user data add a key to `config.toml` or a file under `me/`, documented in `docs/config-reference.toml`.
- Credentials, if a future feature needs them, live under `me/` or the user's home directory, never in the repo.
- Backing up `me/` is the user's job, and the tool only has to stay out of the way. The recommended layout is the user's own private repo holding `me/` with ClaudeApply as a submodule inside it; setup builds it and points `CLAUDEAPPLY_HOME` and `PYTHONPATH` there. A separate repo inside `./me`, or a folder elsewhere named by `CLAUDEAPPLY_HOME`, also work unchanged. The user's folder as a submodule *of this repo* does not, because it would put their private repo's address into this repo's tracked files. Setup saves a non-default location in `.claude/settings.local.json`'s `env` block so users never edit shell profiles.

## Validation

- `git ls-files me/` returns nothing.
- Grep a diff to engine files for a real person's name, email address, phone number, street or city, or an ID that looks like a spreadsheet, account, or API key. Example (bash): `git diff --cached -- . ':!examples/sample' | grep -nEi '@[a-z0-9-]+\.[a-z]{2,}|[0-9]{3}[-. ][0-9]{3}[-. ][0-9]{4}'`.
- For a new user-facing option: is there a matching entry in `docs/config-reference.toml`?
- Does anything outside `examples/sample/` (setup skill, process docs, code) copy from the sample or reuse its content? It should only point to it for file shapes.

## Amendment (2026-12-16)

The original decision shipped a fictional user, `examples/me/`, that served as both the format reference and setup's starting point. It is replaced by `examples/sample/`, the author's real, abbreviated profile: a real profile cannot drift from the tool's "never fabricate" rule, and the author's public profiles already carry the same facts. Contact details are obvious fakes; the LinkedIn URL is real, by the author's choice. The folder is named `sample`, not `me`, so a sample and a user's data cannot be confused, and setup no longer copies it. Defaults moved to `docs/config-reference.toml` (ClaudeApply ADR-0002).

## See Also

- ClaudeApply ADR-0002: Taste Is Configuration (what goes in `config.toml`).
- PUG ADR-0006: Parse External Data at Shell Boundary (`config.toml` is parsed once into Core types).
