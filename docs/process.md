# Application Process

*The workflow Claude follows when the user posts a job description or job URL. AI-maintained; rewrite freely as the process improves. User preferences come from `me/config.toml` (cited below as `[section] key`); facts about the user come from `me/profile.md`.*

**Ground rule: never fabricate.** Every claim on a resume or cover letter comes from `me/profile.md` or the user's answers. If something the JD wants isn't there, ask; don't invent it.

| Phase | Steps | User present? |
|---|---|---|
| Intake | Fetch, check, gap analysis, Q&A, save intake | Yes |
| Production | Draft resume, draft letter, lint, build | No; each application is delivered as it finishes |

All commands are `python -m claudeapply <command>`, run from the repo root (use `python3` if that's the user's interpreter). With several JDs queued, finish intake for all of them before production starts.

---

## Intake

### 1. Fetch

For a URL: `fetch <url>`. It cleans the URL, tries the cheapest allowed method that has worked for that host before, and writes `me/drafts/intake_<Company>_<Role>.md` with the JD text.

- Exit code 3 means the script methods failed and the output names the next rung (`browser` or `paste`). Do that rung only if it appears in `[fetch] allow`, then save the text to a file, run `new-intake --company .. --title .. --location .. --url .. --via browser|paste --text-file <file>`, and record the result: `fetch <url> --record browser --ok` (or `--failed`).
- For pasted JD text with no URL: `new-intake ... --via paste`.

**Sniff test.** If the company, title, or JD body looks missing, garbled, truncated, or not like a job posting, show what was parsed and ask. Otherwise continue without asking.

**Location check.** Compare the JD's location and remote terms with `[location]`. If it matches `flag_when`, or plainly conflicts with `work_authorization` / `relocate`, stop and flag it before any more work.

### 2. Choose variant and analyze gaps (silently, for every queued JD)

- Pick a base resume from `[resume] variants` using each variant's `use_when`. Record it and a one-line reason in the intake file.
- Read `me/profile.md`, then list what the JD wants that the variant doesn't show, JD language worth mirroring, and anything over- or under-claimed. Write this under `## Gap analysis`.

### 3. Q&A

Ask only what `me/profile.md` can't answer: gaps worth filling, and material for the cover letter. If `[intake] batch_questions` is true and several JDs are queued, ask everything in **one** message grouped by company, and wait for the single reply.

### 4. Complete the intake file and update the profile

- Fill `## Q&A` (answers verbatim or close) and `## Cover letter angles`. Set `Layout:` to `merged` or `separate` if this application needs something other than the default (e.g. the form has separate upload slots).
- The intake file must be enough to produce the application with no further input.
- Add new facts from the answers to `me/profile.md`, and a row to its Applications log.

---

## Production

Run per application, one at a time. Drafts go in `me/drafts/`.

### 5. Resume

Copy the chosen variant to `me/drafts/Resume_<Variant>_<Company>.html`. Tailor bullets to the JD's priorities and language; add, cut, or reorder using the intake file. Set the title line under the name to the JD's job title or a close paraphrase. Keep `keep-together` classes on job entries. Don't add CSS to drafts: the theme in `me/theme/` is applied at build time.

### 6. Cover letter

Copy `[cover_letter] template` to `me/drafts/Cover_Letter_<Company>.html`. Replace `[JOB TITLE]`, and replace `[BODY]` with 2–4 `<p>` paragraphs drawn from the intake file's angles and answers. Skip this step only if `[cover_letter] required` is false and the intake says no letter.

### 7. Lint the letter

`lint me/drafts/Cover_Letter_<Company>.html`. Fix every finding by rewriting the sentence (each finding carries a hint), then re-run until it says Clean. Leave a flagged word only where it quotes the JD or is a technical term, and note why in the delivery message. The `ai-flag-audit` skill does this loop.

### 8. Build

```
build --resume me/drafts/Resume_<Variant>_<Company>.html --cover me/drafts/Cover_Letter_<Company>.html --company <Company> --role <RoleShort> [--layout separate] [--no-cover]
```

`build` applies the theme, fits each document to its page limit by shrinking zoom no further than `[render] min_zoom`, checks that no keep-together block splits across pages, and writes to `me/output/` named by `[output] filename`. If it fails, **trim the draft first**; change config only if the user agrees.

**Deliver:** the output path(s) and "Done", plus a note only for non-obvious decisions. Then start the next application.

### 9. After the user submits

Mark the application as submitted in the profile's Applications log, with the date.
