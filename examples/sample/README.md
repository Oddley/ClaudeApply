# The sample

This folder shows what a filled-in `me/` folder looks like. It is an abbreviated version of the ClaudeApply author's own profile, published on purpose, with fake contact details.

**It is a format reference, never a starting point.**

- Never copy this folder, or any file in it, into a user's `me/`. Setup builds `me/` from `docs/config-reference.toml` and the user's own material.
- Never use anything written here (names, employers, accomplishments, phrasing) in another user's resume, cover letter, or profile.
- Read it only to see file shapes: which files exist, the HTML class names, how `profile.md` is organized, and how `config.toml` expresses one person's taste.

For every config key and its default, see [`docs/config-reference.toml`](../../docs/config-reference.toml), not `config.toml` here.

| File | What it shows |
|---|---|
| `profile.md` | The facts Claude reads before every intake and adds to after each application |
| `config.toml` | One person's preferences (only the keys that differ from the defaults, plus required ones) |
| `resumes/*.html` | Two base resume variants, one per kind of target role |
| `templates/cover_letter.html` | The letter shell; `[JOB TITLE]` and `[BODY]` are filled per application |
| `theme/*.css` | The visual style; page size and margins come from config |
| `drafts/Cover_Letter_Example.html` | A finished letter, to an invented company |
