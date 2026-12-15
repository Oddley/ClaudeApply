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

Explain: everything personal goes in a `me/` folder that this repo never commits. Ask if they want it at `./me` (default) or somewhere else, e.g. a private git repo for backup. If somewhere else, they set `CLAUDEAPPLY_HOME` to that path; give them the command for their shell to set it permanently.

Copy `examples/me/` there as a starting point, then delete the copied `drafts/` and `output/` contents (they belong to the fictional example user).

## 4. Profile and base resumes

Ask for whatever they have: existing resumes (PDF, DOCX, text), a LinkedIn profile export or paste, a portfolio, notes. Read it all, then interview to fill `me/profile.md`: roles with dates, concrete accomplishments with numbers, skills split into deep, working, and **not claimed** (things never to imply), and the kinds of roles they're targeting.

Ask how many base resume variants they want (most people need 1–3, e.g. IC vs. lead). For each, write `me/resumes/<name>.html` using the class names in `examples/me/resumes/engineer.html` and `keep-together` on each job entry, and add a `[[resume.variants]]` entry with a clear `use_when`. Replace the example user's name and contact details everywhere in `me/`, including `templates/cover_letter.html`.

## 5. The look

Offer two paths:

- **From their samples.** If they gave a resume they like the look of (PDF is best), study it: fonts or close web-safe stand-ins, sizes, weights, colours, spacing, rules, header layout, bullet style. Write `me/theme/resume.css` to match, adjusting the HTML structure if their layout needs it. Do the same for `me/theme/cover_letter.css`.
- **Design together.** Ask what they want it to feel like (conservative, modern, dense, airy, one or two columns), propose a theme, and iterate.

Either way, check each iteration by building a real PDF and reading it back:
`<python> -m claudeapply build --resume me/resumes/<name>.html --no-cover --company Preview --role Theme`
Show the result, adjust, repeat until they're happy. Page size, margins, and fitting come from config, not the CSS.

## 6. Preferences

Go through `me/config.toml` section by section, explaining each choice in a sentence and asking only where the default might not suit them: page limits (0 = no limit) and keep-together, page size (Letter vs. A4), whether every application gets a cover letter, merged vs. separate output by default, filename pattern, location and work authorization (free text, any country), which fetch methods are allowed (say plainly that `browser` means Claude reading pages in a browser it can drive), and writing rules (em dash, the default flag list, words to allow or add). Run `check-env` after editing to confirm the config parses.

## 7. Permissions (optional)

Offer to add `"Bash(<python> -m claudeapply *)"` to the `permissions.allow` list in `.claude/settings.local.json` so the commands don't prompt every time. That file is per-user and not committed (PUG ADR-0013). Only write it if they say yes.

## 8. Done

Run `check-env` one last time, then tell them how to start: post a job URL or paste a JD, and Claude follows `docs/process.md`.
