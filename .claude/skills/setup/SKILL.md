---
name: setup
description: First-time ClaudeApply setup. Gets Python and dependencies working, creates the user's me/ folder, builds their profile and base resumes from their own material, designs the resume look from their samples or from scratch, and walks through their preferences. Also builds or reconnects a private outer repo that holds the user's data with ClaudeApply as a submodule. Use when me/config.toml does not exist, when an outer repo's .claude/settings.local.json is missing (a new machine), or when the user asks to set up, reconfigure, back up their data, or redesign their resume look.
---

# ClaudeApply setup

Walk the user through this conversationally, one stage at a time. Skip any stage that's already done; `python -m claudeapply check-env` tells you most of that once Python works. Until Python works, do each step by hand (ClaudeApply ADR-0003).

Paths below (`requirements.txt`, `docs/`, `examples/`) are relative to the ClaudeApply checkout. If the session is open in an outer repo that holds ClaudeApply as a submodule (stage 3), that checkout is `ClaudeApply/`: prefix those paths, and until the outer repo's settings take effect, run each `claudeapply` command with `PYTHONPATH` set to the checkout's absolute path (and `CLAUDEAPPLY_HOME` once the folder exists).

## 1. Python

Find a working interpreter: try `python --version`, then `python3 --version`, then `py --version` (Windows). Python 3.11 or newer is needed. If none works, tell the user how to install it for their OS (python.org installer on Windows/macOS with "Add to PATH" ticked; the package manager on Linux), wait, and retry. Use whichever command worked for the rest of setup and tell the user which one it is.

Then install dependencies: `<python> -m pip install -r requirements.txt`.

## 2. Renderer

Run `<python> -m claudeapply check-env`. Most machines already have Chrome or Edge; that's all the renderer needs. If none is found, suggest installing Chrome, Edge, or Chromium, or setting `[render] browser` to an executable path later.

## 3. Where personal data lives

Explain: everything personal goes in a `me/` folder that ClaudeApply never commits. Because git ignores it, git won't back it up either, and `git clean -x` would delete it, so they should keep a backup (README, "Backing up your folder").

**If the session is already in an outer repo** (its root has a `ClaudeApply/` submodule, or `git -C <checkout> rev-parse --show-superproject-working-tree` prints a path), the folder is `<outer>/me`. Don't ask; go to "Wiring up the outer repo". This is also the whole of this stage on a new machine after cloning their outer repo, where `me/` already exists.

**Otherwise,** offer three places, recommending the first:

1. **Their own private repo with ClaudeApply inside it** (recommended: every application is backed up with history, and they choose when to take engine updates). Ask for a folder name (default `my-job-search`) and create it next to this checkout: `git init`, then `git submodule add <this checkout's origin URL> ClaudeApply` and `git submodule update --init --recursive`. If this checkout already has a `me/`, ask before moving it into the new repo; move it rather than copy, so only one copy exists. Then wire up the outer repo.
2. **`./me` in this checkout** (simplest; they can still `git init` inside it later).
3. **Somewhere else,** such as a synced drive: save the absolute path in the `env` block of this checkout's `.claude/settings.local.json` (`{"env": {"CLAUDEAPPLY_HOME": "<path>"}}`), merging with anything already there. Mention that running `python -m claudeapply` themselves outside Claude Code needs the variable set in their shell too.

Never suggest adding their folder as a submodule *of ClaudeApply*: it would put their private repo's address in this public repo's tracked files. ClaudeApply inside their repo is the supported direction.

`.claude/settings.local.json` is per-user and git-ignored (PUG ADR-0013), and Claude Code applies its `env` block to every later session, so the user never sets variables by hand. It takes effect from the next session; until then, prefix commands in this one with the variables.

### Wiring up the outer repo

In the outer repo's root, creating each file only if it's missing:

- `CLAUDE.md`:
  ```
  @ClaudeApply/CLAUDE.md

  ## Running ClaudeApply from this root

  - ClaudeApply lives in `./ClaudeApply` (a git submodule). Paths in its docs (`docs/process.md`, `examples/`, `.claude/skills/`) are relative to that folder.
  - My folder `me/` is `./me` here (`CLAUDEAPPLY_HOME`, set in `.claude/settings.local.json`).
  - Run the tool from this root as `python -m claudeapply ...`; `PYTHONPATH` in `.claude/settings.local.json` points at `./ClaudeApply`. If those settings are missing (a new machine), run setup.
  - ClaudeApply's skills are in `ClaudeApply/.claude/skills/` (`setup`, `ai-flag-audit`). If they aren't offered as skills, read the SKILL.md there and follow it.
  ```
- `.gitignore`: `.claude/settings.local.json` and `me/output/` (finished PDFs can be rebuilt from `me/drafts/`; leave that line out if they'd rather back up the PDFs too).
- `.claude/settings.local.json`: an `env` block with `CLAUDEAPPLY_HOME` set to `<outer>/me` and `PYTHONPATH` set to `<outer>/ClaudeApply`, both absolute. They differ per machine, which is why this file stays out of git and setup rewrites it on each new machine.

Commit these files in the outer repo. Suggest a private remote (on GitHub, a new private repository) and offer to push once they've made it; never push without their yes.

If this session was opened in the old checkout, finish setup here with the variables prefixed, then tell them to open the outer folder in Claude Code from now on. The old checkout can be deleted once they've checked their data is in the new repo.

### Creating the folder

If the folder doesn't exist yet, create it with `resumes/`, `templates/`, `theme/`, and `drafts/`, and copy `docs/config-reference.toml` to `config.toml` in it. Everything else in `me/` comes from the user's own material in the stages below.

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

Offer to add `"Bash(<python> -m claudeapply *)"` to the `permissions.allow` list in `.claude/settings.local.json` (the outer repo's, if they use one) so the commands don't prompt every time. That file is per-user and not committed (PUG ADR-0013). Only write it if they say yes.

## 8. Done

Run `check-env` one last time, then tell them how to start: post a job URL or paste a JD, and Claude follows `docs/process.md`.
