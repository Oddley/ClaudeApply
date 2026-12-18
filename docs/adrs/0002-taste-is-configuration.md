# ClaudeApply ADR-0002: Taste Is Configuration

**Status:** Accepted
**Date:** 2026-12-15
**Deciders:** Branden, Claude
**Applies to:** Code files, Plan files

## Context

The original tool encoded its author's preferences as rules: resumes are one page, every application gets a cover letter, the cover letter is merged in front of the resume, em dashes are banned, and any role that is not remote or near a particular US state is flagged. Each rule was right for that author. Many are wrong for someone else. Some users want two-page resumes, some work outside the US, and some write in a style that uses em dashes well.

## Decision

**Any choice a reasonable user could make differently is a setting in `me/config.toml`, not a rule in code or in `docs/process.md`.**

- `docs/config-reference.toml` is the documented default and the only place defaults are written down. Setup copies it into a new `me/`.
- Settings that vary per application, not per user (merged vs. separate PDFs), are config defaults that the intake file or a CLI flag overrides.
- Judgment-shaped preferences (location acceptability, tone) are stated in config as structured hints plus free text, for Claude to apply. Mechanical preferences (page limits, banned words, filename pattern) are applied by scripts.
- The config is parsed once, at the shell boundary, into frozen Core types (PUG ADR-0006). Core functions receive those types, never the raw TOML.

## Reasons

- **The tool is shared now.** A rule that only one user agrees with becomes a fork point for everyone else.
- **One file answers "why did it do that?"** A user can read their config and see every preference the tool applies.

## Consequences

- When a process step says "the user prefers," it must cite a config key.
- A new preference ships with its default in `docs/config-reference.toml` and its parser in `claudeapply/core/config.py`, with tests.
- "Unlimited" or "off" is a value the parser produces (a very large page limit, an empty rule list), not a `None` that callers branch on (PUG ADR-0009).

## Validation

- Grep `docs/process.md` and `.claude/skills/` for hard numbers or absolute rules ("one page," "always," "never") about output shape or writing style; each should point to a config key instead.
- For a new config key: is it in `docs/config-reference.toml` with a comment, parsed in `core/config.py`, and covered by a test in `tests/core/test_config.py`?
- In Python, an `if cfg.get(...) is None` check outside `core/config.py` means a raw value escaped the parser.

## See Also

- ClaudeApply ADR-0001: User Data Lives in `me/`.
- PUG ADR-0006: Parse External Data at Shell Boundary.
- PUG ADR-0009: Nothing Is Something.
