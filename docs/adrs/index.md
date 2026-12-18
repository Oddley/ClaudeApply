# ClaudeApply ADR Index

Architecture decisions specific to ClaudeApply. The Punch Up Games ADRs live in the mounted [PUG index](pug/000-index.md) and bind this repository too.

Use this index the same way as the PUG one: read `Always` ADRs in full when the ADR gate fires, and any other ADR whose `Applies to` tag matches what the task touches. Each ADR's `## Validation` section is the review checklist.

**Disambiguation:** numbers here overlap with PUG numbers. Outside this file, write `ClaudeApply ADR-000X` or `PUG ADR-000X`, never a bare number (PUG ADR-0017).

## Namespace registry

ClaudeApply is not part of an organisation with a central registry, so this table is the registry for every ADR namespace this repository uses (PUG ADR-0017 §2). Add a row before using a new namespace; never reuse a name.

| Name | Repository | Holds | Mounted at |
|---|---|---|---|
| `PUG` | [PunchUpGames/PunchUpADRs](https://github.com/PunchUpGames/PunchUpADRs) | Engineering norms and architecture (FC/IS, TDD, SOLID, docs standards) | `docs/adrs/pug/` (git submodule) |
| `ClaudeApply` | this repository | Decisions specific to ClaudeApply | `docs/adrs/` |

**Alias:** that corpus names itself `Studio` in its own index and cross-references. Inside `docs/adrs/pug/`, read "Studio ADR-000X" as "PUG ADR-000X"; they are the same records.

## Decisions

| # | Title | Applies to | One line |
|---|---|---|---|
| [0001](0001-user-data-lives-in-me.md) | User Data Lives in `me/` | Always | Everything personal sits in a git-ignored `me/` folder; the engine never holds a user's name, history, or taste; `examples/sample/` is a format reference, never copied |
| [0002](0002-taste-is-configuration.md) | Taste Is Configuration | Code files, Plan files | Choices one user would make differently from another go in `me/config.toml`, with defaults documented in `docs/config-reference.toml` |
| [0003](0003-deterministic-steps-are-scripts.md) | Deterministic Steps Are Scripts | Code files, Plan files, Documentation | If a step has one right answer, a script does it; Claude does judgment |
| [0004](0004-jd-fetch-ladder.md) | JD Fetch Ladder Learns per Host | Code files | Try the cheapest fetch method, record what worked for that host, start there next time |
| [0005](0005-chromium-renderer.md) | Chromium-Family Browser Renders PDFs | Code files | Headless Chrome/Edge is the primary renderer; wkhtmltopdf is a fallback behind the same interface |
