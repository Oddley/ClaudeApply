# ClaudeApply

[![Tests](https://github.com/Oddley/ClaudeApply/actions/workflows/tests.yml/badge.svg)](https://github.com/Oddley/ClaudeApply/actions/workflows/tests.yml)

Tailored resumes and cover letters, built with [Claude Code](https://claude.com/claude-code) from a profile of your experience that grows with every application.

Post a job URL. Claude fetches the posting, checks it against your location and preferences, picks the right base resume, works out what the job wants that your resume doesn't show yet, and asks you only what your profile can't answer. Then it drafts the resume and cover letter, checks the letter for tell-tale AI writing, and builds submission-ready PDFs that fit your page limits.

Each answer you give goes into your profile, so the questions get fewer over time.

![A resume built by ClaudeApply from the sample profile](docs/images/sample-resume.png)

*Built from [`examples/sample/`](examples/sample/), the author's own abbreviated profile, which shows what each file in your folder looks like. It is a format reference only; setup never copies it into yours.*

## Quick start

1. Clone with the ADR submodule:
   ```
   git clone --recurse-submodules https://github.com/Oddley/ClaudeApply.git
   ```
2. Open the folder in Claude Code and say "set me up". The `setup` skill gets Python working, offers to keep your data in a private repo of your own (see [Backing up your folder](#backing-up-your-folder)), imports your existing resumes, designs the look from your samples or with you from scratch, and walks through your preferences.
3. Post a job URL or paste a job description.

Requirements: Python 3.11+, `pypdf` (setup installs it), and Chrome, Edge, or Chromium for rendering (wkhtmltopdf works as a fallback).

## Your data and privacy

**This project collects nothing.** It has no server, no account, no telemetry, and no analytics. Your profile, resumes, drafts, and PDFs are files on your own machine, in a folder this repo never commits. The scripts make network requests in one case only: when you ask Claude to fetch a job posting, they request that posting from the job site (or the site's public job API). Those requests carry the posting's URL and nothing about you.

**Claude is a separate matter, between you and Anthropic.** ClaudeApply runs inside Claude Code, and Claude Code sends your conversations to Anthropic's servers so the model can respond. Anything Claude reads to do its work, such as your profile, resumes, and the answers you give during intake, becomes part of that conversation. What Anthropic keeps, for how long, and whether it's used to train models depends on your account type and settings, not on this project:

- **How Claude Code handles your data:** [code.claude.com/docs/en/data-usage](https://code.claude.com/docs/en/data-usage)
- **Whether your chats are used for training:** [Is my data used for model training?](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training). For Free, Pro, and Max accounts this is your choice. Team, Enterprise, and API accounts are not used for training unless the organization opts in.
- **Change your setting:** [claude.ai/settings/data-privacy-controls](https://claude.ai/settings/data-privacy-controls) (Settings, then Privacy, then the model-improvement toggle), with [step-by-step help](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings).
- **Everything else:** the [Anthropic Privacy Center](https://privacy.claude.com/) and [Privacy Policy](https://www.anthropic.com/legal/privacy).

Claude Code also keeps local session transcripts under `~/.claude/projects/` (30 days by default). Those are on your machine too.

## Your content vs. your preferences

Everything personal lives in one folder: `me/`, or wherever the `CLAUDEAPPLY_HOME` environment variable points (see [Backing up your folder](#backing-up-your-folder)). [`examples/sample/`](examples/sample/) shows a filled-in folder, and [`docs/config-reference.toml`](docs/config-reference.toml) lists every preference with its default.

**Content** is what you've done and what you send:

| File | Holds |
|---|---|
| `profile.md` | Your experience, accomplishments, and skills; grows with every application |
| `resumes/*.html` | Your base resume variants |
| `templates/cover_letter.html` | Your cover letter letterhead and sign-off |
| `drafts/`, `output/` | Per-application intake notes, tailored drafts, and finished PDFs |

**Preferences** are how you like things done, all in `config.toml`:

| Setting | Examples |
|---|---|
| Length and layout | Page limits (or none), keep-together, page size (Letter, A4), margins |
| Output | Cover letter always or optional, merged or separate PDFs by default, filename pattern |
| Look | `theme/*.css`, generated from your sample resumes or designed with Claude |
| Location | Where you live, where you can work, remote and onsite terms, what to flag |
| Fetching | Which methods Claude may use to get a job posting (API, page data, your browser, paste) |
| Writing | Em dash rule, the AI-tell word list, words to allow or add |

### Backing up your folder

`me/` is ignored by this repo's git, so updating ClaudeApply with `git pull` never touches it. That also means git won't save it for you, and **`git clean -x` deletes it** along with other ignored files. Keep a backup.

**Recommended: a private repo with ClaudeApply inside it.** Your own private repo holds your folder and pins ClaudeApply as a git submodule:

```
my-job-search/         your private repo: open this folder in Claude Code
  ClaudeApply/         this repo, as a submodule
  me/                  your profile, resumes, theme, drafts
  CLAUDE.md            points Claude at ClaudeApply/CLAUDE.md
```

Commit after each application and every draft, answer, and profile update is saved with history. A fresh machine needs only `git clone --recurse-submodules <your repo>`, then "set me up" to reconnect it. You choose when to take ClaudeApply updates:

```
git submodule update --remote ClaudeApply
git submodule update --init --recursive
git commit -am "Update ClaudeApply"
```

Setup offers to build this for you. It creates the outer repo next to your clone, moves nothing you've already written until you say so, and tells you when to switch to the new folder. To build it by hand instead:

```
mkdir my-job-search
cd my-job-search
git init
git submodule add https://github.com/Oddley/ClaudeApply.git
git submodule update --init --recursive
```

Then open `my-job-search` in Claude Code and say "read ClaudeApply/CLAUDE.md and set me up". Setup writes the outer `CLAUDE.md`, `.gitignore`, and the per-machine settings that point the tool at `my-job-search/me`.

**Alternatives,** if you'd rather not have an outer repo:

- **Make `me/` its own private repo.** Run `git init` inside `me/` and push it to a private remote. The ClaudeApply repo ignores the folder, nested `.git` and all.
- **Keep the folder somewhere else,** such as a synced drive, and point `CLAUDEAPPLY_HOME` at it. Setup saves the path in `.claude/settings.local.json`, which Claude Code reads every session and git ignores. If you run `python -m claudeapply` yourself outside Claude Code, set the variable in your shell too.

Don't add your folder as a submodule *of ClaudeApply*. That records your private repo's address in this public project's tracked files, and your checkout would always show changes. The recommended layout is the other way round: ClaudeApply goes inside your repo.

## Docs

- [docs/process.md](docs/process.md): the workflow Claude follows
- [docs/architecture.md](docs/architecture.md): code layout and how to extend it
- [docs/adrs/index.md](docs/adrs/index.md): design decisions

Engineering norms come from the [Punch Up Games ADRs](https://github.com/PunchUpGames/PunchUpADRs) (CC BY 4.0), mounted at `docs/adrs/pug/`.

## License

[MIT](LICENSE)
