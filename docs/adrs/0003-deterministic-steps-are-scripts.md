# ClaudeApply ADR-0003: Deterministic Steps Are Scripts

**Status:** Accepted
**Date:** 2026-12-15
**Deciders:** Branden, Claude
**Applies to:** Code files, Plan files, Documentation

## Context

The original process document asked Claude to do many mechanical jobs in prose: strip tracking parameters from URLs, scan cover letters for banned words and em dashes, nudge CSS sizes until a resume fit on one page, and build ATS API URLs by hand. Claude does these unreliably and expensively. It misses an em dash, forgets a parameter, or burns several render cycles adjusting a font size.

## Decision

**If a step has exactly one right answer given its inputs, a script in `claudeapply/` does it. Claude does the judgment.**

- Scripts are subcommands of one entry point, `python -m claudeapply <command>`, so a single permission rule covers them.
- Where a step mixes both, the script does the detection and Claude does the decision. The lint finds every flagged word; Claude rewrites the sentence.
- Scripts exit non-zero on failure and print what is wrong in plain language. They do not silently "fix" output.
- Scripts follow Functional Core / Imperative Shell (PUG ADR-0004): `claudeapply/core/` is pure and unit-tested; `claudeapply/shell/` does I/O.

## Reasons

- **Reliability.** A regex never misses an em dash.
- **Cost.** A script call is one tool call; a manual scan of a letter is a read plus reasoning plus a re-read.
- **Laziness over time** (PUG ADR-0015): each script removes a step from every future application.

## Consequences

- When `docs/process.md` describes a mechanical step, it names the command instead of describing the algorithm.
- When Claude notices it is repeating a mechanical step by hand, it proposes a new subcommand.
- Before the Python dependency is met (first-time setup), Claude does these steps by hand; the setup skill's first job is to get Python working.

## Validation

- Read `docs/process.md` for a step whose instructions read like an algorithm ("strip these parameters," "check for these words"); it should be a command.
- New files under `claudeapply/core/` import nothing from `claudeapply/shell/`, `subprocess`, `urllib`, `pathlib` I/O, or `datetime.now` (Python).
- A new subcommand prints a plain-language error and exits non-zero on failure; check its error paths.

## See Also

- PUG ADR-0004: Functional Core / Imperative Shell.
- PUG ADR-0013 §3: wrap recurring multi-step patterns as scripts or skills.
- PUG ADR-0015: The Three Virtues.
