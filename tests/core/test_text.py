import unittest

from claudeapply.core.text import html_to_text, match_key, slug


class HtmlToTextTests(unittest.TestCase):
    def test_strips_tags_and_style(self):
        html = "<html><head><style>p{color:red}</style></head><body><p>Hello <b>world</b></p></body></html>"
        self.assertEqual(html_to_text(html), "Hello world")

    def test_block_elements_become_line_breaks(self):
        html = "<p>One</p><p>Two</p><ul><li>a</li><li>b</li></ul>"
        self.assertEqual(html_to_text(html), "One\nTwo\na\nb")

    def test_entities_are_unescaped(self):
        self.assertEqual(html_to_text("<p>R&amp;D &mdash; ok</p>"), "R&D — ok")

    def test_br_becomes_newline(self):
        self.assertEqual(html_to_text("a<br>b"), "a\nb")

    def test_script_content_is_dropped(self):
        self.assertEqual(html_to_text("<script>var x=1;</script><p>Hi</p>"), "Hi")


class MatchKeyTests(unittest.TestCase):
    def test_match_key_ignores_case_whitespace_and_punctuation(self):
        self.assertEqual(match_key("Acme  Corp —\nStaff"), match_key("acmecorp staff"))


class SlugTests(unittest.TestCase):
    def test_slug_removes_spaces_and_punctuation(self):
        self.assertEqual(slug("Acme Corp, Inc."), "AcmeCorpInc")

    def test_slug_keeps_accented_letters(self):
        self.assertEqual(slug("Café Ünïon"), "CaféÜnïon")

    def test_slug_of_empty_is_placeholder(self):
        self.assertEqual(slug("  !! "), "Unknown")


if __name__ == "__main__":
    unittest.main()
