# ClaudeApply: Agent Instructions

ClaudeApply turns a job description into a tailored resume and cover letter, drawing on a profile of the user's experience that grows with every application. This file stays thin on purpose (PUG ADR-0003): the ADR corpora govern how the tool is built, `docs/process.md` governs how it is used, and everything about the user lives in their `me/` folder (ClaudeApply ADR-0001).

## Using the tool

- The user's folder is `./me`, or `$CLAUDEAPPLY_HOME` if set; `me/` in any doc means that folder. If it has no `config.toml`, run the `setup` skill before anything else.
- When the user posts a job description or a job URL, follow [docs/process.md](docs/process.md). No further prompting needed.
- `examples/sample/` is the author's own profile, a format reference only: never copy it into `me/` and never use its content in a user's application.

## Changing the tool (code, tests, docs, plans)

Load these only when the task changes this repository; applying to a job does not need them.

- [PUG ADR index](docs/adrs/pug/000-index.md): mounted as a git submodule. Load every `Always`-tagged ADR in full, plus any ADR whose `Applies to` matches the file categories the task touches.
- [ClaudeApply ADR index](docs/adrs/index.md): same loading rule, for decisions specific to this project. It is also this repo's namespace registry (PUG ADR-0017); always qualify numbers as `PUG ADR-000X` or `ClaudeApply ADR-000X`.
- [Docs index](docs/index.md): requirements, architecture, and other project documentation. Same load-what's-relevant approach.

## Plans and subagents

A plan file resolves and records which ADRs apply, separately for plan-time decisions and execution-time work, attached per task or phase where those differ, so subagent briefs carry the relevant subset instead of each subagent consulting the full index. For each phase or subagent, the plan also recommends a model and effort level, choosing the cheaper option wherever it is adequate for the work.
