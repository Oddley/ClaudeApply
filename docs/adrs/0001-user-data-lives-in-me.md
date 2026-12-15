# ClaudeApply ADR-0001: User Data Lives in `me/`

**Status:** Accepted
**Date:** 2026-12-15
**Deciders:** Branden, Claude
**Applies to:** Always

## Context

ClaudeApply began as one person's private job-search repository. Their profile, resumes, contact details, application history, and a service-account key all sat next to the code, and the code itself had their surname in output filenames and their spreadsheet ID in a constant. None of that could be published, and none of it was useful to anyone else.

The tool is now public and meant for any user. A user's data is the most valuable and most sensitive thing it touches: career history, contact details, salary expectations, location, and the record of where they applied.

## Decision

**Everything about a specific user lives in one folder, `me/`, which is git-ignored by this repository.** The engine (code, process docs, skills, examples) holds nothing about any real person.

- `me/` holds the profile, base resumes, theme CSS, cover letter template, `config.toml`, the fetch-method registry, drafts, and rendered output.
- The location is `./me` by default and can be moved with the `CLAUDEAPPLY_HOME` environment variable, so a user can keep `me/` in its own private repository.
- `examples/me/` ships a complete, fictional user. It is the reference for every file's shape and the starting point for setup.
- Engine code reads user-specific values (name for filenames, page limits, writing rules) from `me/config.toml`, never from constants.

## Reasons

- **One boundary is easy to hold.** "Nothing personal outside `me/`" is checkable by grep; a scattered list of exceptions is not.
- **Users can version their own data.** Pointing `CLAUDEAPPLY_HOME` at a private repo gives the user history and backup without ever mixing it with the public engine.
- **Updates stay painless.** Pulling a new engine version never conflicts with user files.

## Consequences

- Never commit anything under `me/`. Never copy a user's real data into `examples/`, tests, or docs, even as an illustration.
- New features that need per-user data add a key to `config.toml` or a file under `me/`, documented in `examples/me/`.
- Credentials, if a future feature needs them, live under `me/` or the user's home directory, never in the repo.

## Validation

- `git ls-files me/` returns nothing.
- Grep a diff to engine files for a real person's name, email address, phone number, street or city, or an ID that looks like a spreadsheet, account, or API key. Example (bash): `git diff --cached -- . ':!examples' | grep -nEi '@[a-z0-9-]+\.[a-z]{2,}|[0-9]{3}[-. ][0-9]{3}[-. ][0-9]{4}'`.
- For a new user-facing option: is there a matching entry in `examples/me/config.toml`?

## See Also

- ClaudeApply ADR-0002: Taste Is Configuration (what goes in `config.toml`).
- PUG ADR-0006: Parse External Data at Shell Boundary (`config.toml` is parsed once into Core types).
