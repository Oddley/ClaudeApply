# ClaudeApply ADR-0005: Chromium-Family Browser Renders PDFs

**Status:** Accepted
**Date:** 2026-12-15
**Deciders:** Branden, Claude
**Applies to:** Code files

## Context

The original tool rendered HTML to PDF with wkhtmltopdf. Its upstream project is archived, it uses an old WebKit with weak support for modern CSS (no CSS variables, unreliable `break-inside`), it has to be installed separately, and it exits non-zero on harmless font errors. Keeping multi-page content together needs reliable `break-inside: avoid`.

Almost every desktop already has a Chromium-family browser: Edge ships with Windows, and Chrome is common elsewhere. Both print to PDF headlessly with `--print-to-pdf`, support modern CSS paged media (`@page` size and margins, `break-inside`, `zoom`), and need no extra install.

## Decision

**Render with a headless Chromium-family browser (Chrome, Edge, Chromium, Brave) found on the machine. Fall back to wkhtmltopdf if no such browser is found.** Both sit behind one renderer interface in `claudeapply/shell/render.py`.

- Page size and margins come from `me/config.toml` and are injected as `@page` CSS, so Letter and A4 users both work.
- Fitting to a page limit uses a zoom factor chosen by a pure Core function; the renderer applies it (CSS `zoom` for Chromium, `--zoom` for wkhtmltopdf).
- `me/config.toml` `[render] browser` may name an explicit executable path; otherwise the shell searches standard install paths.

## Reasons

- **Zero extra installs for most users.**
- **Modern CSS** makes themes generated from a user's sample resumes render the way they look in a browser.
- **The interface keeps the choice reversible.** A future renderer is one new implementation (PUG ADR-0007, open/closed).

## Consequences

- Themes target current Chromium CSS. wkhtmltopdf output may differ slightly; `check-env` says which renderer is active.
- Each render uses a throwaway browser profile directory so it never touches the user's real browser profile.

## Validation

- Grep `claudeapply/` for a renderer executable name outside `shell/render.py`; there should be none.
- A theme or CSS change is checked by rendering `examples/sample/` with `python -m claudeapply build` (copy it to a temporary folder and point `CLAUDEAPPLY_HOME` at the copy) and confirming the page counts it prints. `tests/integration/test_build_golden_path.py` does this automatically.

## See Also

- ClaudeApply ADR-0002: Taste Is Configuration (page size, margins, limits).
- PUG ADR-0007: SOLID Baseline.
