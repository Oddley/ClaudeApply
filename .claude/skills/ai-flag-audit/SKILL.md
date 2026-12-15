---
name: ai-flag-audit
description: Find and fix AI-tell writing (flagged words, phrases, em dashes, repeated closers) in a cover letter draft, using the user's [writing] rules. Use after drafting a cover letter and before building the PDF, or when the user asks to audit a letter.
---

# AI flag audit

1. Run `python -m claudeapply lint <letter.html>`. It applies the user's `[writing]` rules from `me/config.toml` and compares the closing sentence with other letters drafted in the last 24 hours.
2. For each finding, rewrite the sentence in the HTML file following the finding's hint. Rewrite the sentence; don't just swap in a synonym that reads the same way. Don't ask permission for each fix.
3. Leave a flag only where the word quotes the JD or is a technical term (e.g. "robust statistics"). Note each one you leave, with the reason.
4. Re-run `lint` until it prints `Clean: no flags.` or only your deliberate skips remain.
5. Report: "Audit complete. N fixed, M skipped (reasons)."

The lint catches mechanical tells. Read the letter once more for unflagged ones: generic enthusiasm, claims with no specifics, and paragraphs that could appear in any letter to any company.
