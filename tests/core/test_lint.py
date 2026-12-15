import unittest

from claudeapply.core.config import Flag, WritingRules
from claudeapply.core.lint import closer_clashes, closing_sentence, lint_text

RULES = WritingRules(
    forbid_em_dash=True,
    words=(Flag("delve", "rephrase"), Flag("robust", "name the quality")),
    phrases=(Flag("I look forward to discussing", "rewrite"),),
    distinct_closers=True,
)


class LintTextTests(unittest.TestCase):
    def test_clean_text_has_no_findings(self):
        self.assertEqual(lint_text("I built the build system.", RULES), ())

    def test_em_dash_is_flagged_with_line_number(self):
        findings = lint_text("First line.\nThis — that.", RULES)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, 2)
        self.assertEqual(findings[0].rule, "em dash")

    def test_em_dash_allowed_when_rule_off(self):
        rules = WritingRules(False, (), (), False)
        self.assertEqual(lint_text("This — that.", rules), ())

    def test_word_match_is_case_insensitive_and_whole_word(self):
        findings = lint_text("Let us Delve in. Robustness is fine.", RULES)
        self.assertEqual([f.match for f in findings], ["Delve"])

    def test_word_match_catches_inflections_with_suffix(self):
        findings = lint_text("We delved into it.", RULES)
        self.assertEqual([f.match for f in findings], ["delved"])

    def test_phrase_match_is_case_insensitive(self):
        findings = lint_text("i look forward to discussing this.", RULES)
        self.assertEqual(findings[0].rule, "phrase")
        self.assertEqual(findings[0].hint, "rewrite")

    def test_findings_are_ordered_by_line(self):
        findings = lint_text("robust\nok\ndelve", RULES)
        self.assertEqual([f.line for f in findings], [1, 3])


class CloserTests(unittest.TestCase):
    def test_closing_sentence_skips_sign_off(self):
        text = "I built things. I would like to talk about your roadmap.\n\nSincerely,\nAlex Rivera"
        self.assertEqual(closing_sentence(text), "I would like to talk about your roadmap.")

    def test_closing_sentence_of_text_without_punctuation_is_empty(self):
        self.assertEqual(closing_sentence("Sincerely,\nAlex"), "")

    def test_identical_closers_clash(self):
        c = "I would like to talk about your roadmap."
        self.assertEqual(closer_clashes(c, (c,)), (c,))

    def test_closers_with_same_opening_clash(self):
        mine = "I would like to talk about your roadmap."
        other = "I would like to talk about the platform team."
        self.assertEqual(closer_clashes(mine, (other,)), (other,))

    def test_different_closers_do_not_clash(self):
        mine = "I would like to talk about your roadmap."
        other = "Your migration plan is the part I most want to hear about."
        self.assertEqual(closer_clashes(mine, (other,)), ())

    def test_empty_closer_never_clashes(self):
        self.assertEqual(closer_clashes("", ("",)), ())


if __name__ == "__main__":
    unittest.main()
