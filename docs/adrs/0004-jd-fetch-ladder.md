# ClaudeApply ADR-0004: JD Fetch Ladder Learns per Host

**Status:** Accepted
**Date:** 2026-12-15
**Deciders:** Branden, Claude
**Applies to:** Code files

## Context

Getting a job description's text is the first step of every application, and the hardest to make reliable. The original tool used a custom Chrome extension and local server. That worked, but it needed setup and manual clicks on every tab, even for job boards with public JSON APIs. Web fetches fail on JavaScript-rendered pages, and some hosts block automated requests entirely. Users differ in what they allow: some let Claude drive their browser, some don't.

## Decision

**Fetch a JD by climbing a ladder of methods, cheapest first, and remember per host which rung worked.**

| Rung | Method | Who runs it |
|---|---|---|
| 1 | `api`: a known ATS's public JSON endpoint (currently Greenhouse, Lever, Ashby, SmartRecruiters) | script |
| 2 | `jsonld`: plain HTTP fetch, read the page's schema.org `JobPosting` JSON-LD | script |
| 3 | `browser`: read the page in a browser Claude can drive | Claude, if the user allows it |
| 4 | `paste`: the user pastes the JD text | user |

- `me/config.toml` `[fetch] allow` lists which rungs this user permits. Rungs not listed are skipped.
- `me/ats_registry.json` records, per host, the last method that worked and the methods that failed. The next fetch from that host starts at the rung that worked and skips known failures.
- `python -m claudeapply fetch <url>` runs the script rungs and, on failure, prints the next rung to try. Claude records the outcome of a browser or paste rung with `fetch --record`.
- Choosing the ladder and updating the registry are pure Core functions; HTTP and file writes are Shell.

## Reasons

- **The cheapest working method is usually a script.** Many companies use an ATS with a public API; no browser is needed.
- **Learning removes repeated failures.** A host that blocks scripts costs one failed attempt, ever, not one per job.
- **Permissions vary by user.** Encoding them as config keeps the ladder honest about what Claude may do.

## Consequences

- Adding an ATS is a new entry in `core/ats.py` (URL pattern, API URL builder, payload parser) plus tests; no other code changes (PUG ADR-0007, open/closed).
- The registry is user data and lives in `me/` (ClaudeApply ADR-0001).

## Validation

- A new ATS in `core/ats.py` has tests for URL detection, API URL construction, and payload parsing from a saved sample payload.
- `fetch` never tries a rung that is missing from `[fetch] allow`. Check by test: a config allowing only `paste` produces a ladder of `["paste"]`.
- Registry updates return a new registry value; nothing in `core/` writes the file (Python: no `open(` in `core/fetch_ladder.py`).

## See Also

- ClaudeApply ADR-0003: Deterministic Steps Are Scripts.
- PUG ADR-0004: Functional Core / Imperative Shell.
