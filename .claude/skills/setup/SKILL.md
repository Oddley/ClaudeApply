---
name: setup
description: First-time ClaudeApply setup. Gets Python and dependencies working, creates the user's me/ folder, builds their profile and base resumes from their own material, designs the resume look from their samples or from scratch, and walks through their preferences. Use when me/config.toml does not exist, or when the user asks to set up, reconfigure, or redesign their resume look.
---

# ClaudeApply setup

Walk the user through this conversationally, one stage at a time. Skip any stage that's already done; `python -m claudeapply check-env` tells you most of that once Python works. Until Python works, do each step by hand (ClaudeApply ADR-0003).

## 1. Python

Find a working interpreter: try `python --version`, then `python3 --version`, then `py --version` (Windows). Python 3.11 or newer is needed. If none works, tell the user how to install it for their OS (python.org installer on Windows/macOS with "Add to PATH" ticked; the package manager on Linux), wait, and retry. Use whichever command worked for the rest of setup and tell the user which one it is.

Then install dependencies: `<python> -m pip install -r requirements.txt`.

## 2. Renderer

Run `<python> -m claudeapply check-env`. Most machines already have Chrome or Edge; that's all the renderer needs. If none is found, suggest installing Chrome, Edge, or Chromium, or setting `[render] browser` to an executable path later.

## 3. Where personal data lives

Explain: everything personal goes in a `me/` folder that this repo never commits. Because git ignores it, git won't back it up either, and `git clean -x` would delete it, so they should keep a backup (README, "Backing up your folder"). Ask if they want it at `./me` (default; they can still `git init` inside it later) or somewhere else, e.g. a private git repo or a synced drive.

If somewhere else, save the absolute path in the `env` block of `.claude/settings.local.json` (`{"env": {"CLAUDEAPPLY_HOME": "<path>"}}`), merging with anything already in that file. It is per-user and git-ignored (PUG ADR-0013), and Claude Code applies it to every later session, so the user never sets the variable by hand. It takes effect from the next session; until then, prefix each `claudeapply` command in this one with the variable. Mention that running `python -m claudeapply` themselves outside Claude Code needs the variable set in their shell too. Never suggest adding the folder as a git submodule: it would show as a change in this repo's checkout.

Create the folder with `resumes/`, `templates/`, `theme/`, and `drafts/`, and copy `docs/config-reference.toml` to `config.toml` in it. Everything else in `me/` comes from the user's own material in the stages below.

`examples/sample/` shows what a finished folder looks like. Read it only for file shapes and HTML class names; never copy its files, and never put its content (it is the author's own profile) into the user's.

## 4. Profile and base resumes

Ask for whatever they have: existing resumes (PDF, DOCX, text), a LinkedIn profile export or paste, a portfolio, notes. Read it all, then interview to fill `me/profile.md`: roles with dates, concrete accomplishments with numbers, skills split into deep, working, and **not claimed** (things never to imply), and the kinds of roles they're targeting.

Ask how many base resume variants they want (most people need 1–3, e.g. IC vs. lead). For each, write `me/resumes/<name>.html` using the class names in `examples/sample/resumes/engineer.html` and `keep-together` on each job entry, and add a `[[resume.variants]]` entry with a clear `use_when` (replace the reference's placeholder variants). Write `me/templates/cover_letter.html` with the same shape as the sample's (`[JOB TITLE]` and `[BODY]` placeholders) and the user's own name and contact details, and set `[user] name`.

## 5. The look

Offer two paths:

- **From their samples.** If they gave a resume they like the look of (PDF is best), study it: fonts or close web-safe stand-ins, sizes, weights, colours, spacing, rules, header layout, bullet style. Write `me/theme/resume.css` to match, adjusting the HTML structure if their layout needs it. Do the same for `me/theme/cover_letter.css`.
- **Design together.** Ask what they want it to feel like (conservative, modern, dense, airy, one or two columns), propose a theme, and iterate.

Either way, write both CSS files fresh; `examples/sample/theme/` shows which classes need styling, not a look to reuse. Check each iteration by building a real PDF and reading it back:
`<python> -m claudeapply build --resume me/resumes/<name>.html --no-cover --company Preview --role Theme`
Show the result, adjust, repeat until they're happy. Page size, margins, and fitting come from config, not the CSS.

## 6. Preferences

Go through `me/config.toml` section by section, explaining each choice in a sentence and asking only where the default might not suit them: page limits (0 = no limit) and keep-together, page size (Letter vs. A4), whether every application gets a cover letter, merged vs. separate output by default, filename pattern, location and work authorization (free text, any country), which fetch methods are allowed (say plainly that `browser` means Claude reading pages in a browser it can drive), and writing rules (em dash, the default flag list, words to allow or add). Run `check-env` after editing to confirm the config parses.

## 7. Permissions (optional)

Offer to add `"Bash(<python> -m claudeapply *)"` to the `permissions.allow` list in `.claude/settings.local.json` so the commands don't prompt every time. That file is per-user and not committed (PUG ADR-0013). Only write it if they say yes.

## 8. Done

Run `check-env` one last time, then tell them how to start: post a job URL or paste a JD, and Claude follows `docs/process.md`.
