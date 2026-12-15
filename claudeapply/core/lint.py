"""Detect AI-tell flags in prose. Claude does the rewriting (ClaudeApply ADR-0003)."""

import re
from dataclasses import dataclass

from claudeapply.core.config import WritingRules
from claudeapply.core.text import match_key

EM_DASH = "—"
_SUFFIXES = r"(?:s|d|ed|es|ing|ly)?"
_SENTENCE = re.compile(r"[^.!?\n]*[.!?]")
_CLASH_WORDS = 4


@dataclass(frozen=True)
class Finding:
    line: int
    rule: str
    match: str
    hint: str


def lint_text(text: str, rules: WritingRules) -> tuple:
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        findings.extend(_line_findings(number, line, rules))
    return tuple(findings)


def _line_findings(number, line, rules):
    if rules.forbid_em_dash:
        for _ in re.finditer(EM_DASH, line):
            yield Finding(number, "em dash", EM_DASH, "Use a comma, semicolon, colon, parentheses, or two sentences.")
    for flag in rules.words:
        stem = re.escape(flag.term.rstrip("e")) if flag.term.endswith("e") else re.escape(flag.term)
        pattern = rf"\b{stem}e?{_SUFFIXES}\b"
        for m in re.finditer(pattern, line, flags=re.IGNORECASE):
            yield Finding(number, "word", m.group(0), flag.hint)
    for flag in rules.phrases:
        for m in re.finditer(re.escape(flag.term), line, flags=re.IGNORECASE):
            yield Finding(number, "phrase", m.group(0), flag.hint)


def closing_sentence(text: str) -> str:
    """Last complete sentence. A sign-off ('Sincerely,') has no terminal
    punctuation, so it is never mistaken for the closer."""
    sentences = [s.strip() for s in _SENTENCE.findall(text) if s.strip()]
    return sentences[-1] if sentences else ""


def closer_clashes(closer: str, others) -> tuple:
    """Other letters' closers that repeat this one's opening words."""
    key = _opening(closer)
    if not key:
        return ()
    return tuple(o for o in others if _opening(o) == key)


def _opening(sentence):
    words = [match_key(w) for w in sentence.split()]
    words = [w for w in words if w]
    return " ".join(words[:_CLASH_WORDS])
