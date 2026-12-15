# ClaudeApply

Tailored resumes and cover letters, built with [Claude Code](https://claude.com/claude-code) from a profile of your experience that grows with every application.

Post a job URL. Claude fetches the posting, checks it against your location and preferences, picks the right base resume, works out what the job wants that your resume doesn't show yet, and asks you only what your profile can't answer. Then it drafts the resume and cover letter, checks the letter for tell-tale AI writing, and builds submission-ready PDFs that fit your page limits.

Each answer you give goes into your profile, so the questions get fewer over time.

## Quick start

1. Clone with the ADR submodule:
   ```
   git clone --recurse-submodules <this repo>
   ```
2. Open the folder in Claude Code and say "set me up". The `setup` skill gets Python working, imports your existing resumes, designs the look from your samples or with you from scratch, and walks through your preferences.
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

Everything personal lives in one folder: `me/`, or wherever the `CLAUDEAPPLY_HOME` environment variable points (for example, a private git repo you back up). `examples/me/` is a complete fictional user to copy from.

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

## Docs

- [docs/process.md](docs/process.md): the workflow Claude follows
- [docs/architecture.md](docs/architecture.md): code layout and how to extend it
- [docs/adrs/index.md](docs/adrs/index.md): design decisions

Engineering norms come from the [Punch Up Games ADRs](https://github.com/PunchUpGames/PunchUpADRs) (CC BY 4.0), mounted at `docs/adrs/pug/`.

## License

[MIT](LICENSE)
