"""A10: default hints carry no invented statistics."""

import re
import unittest

from claudeapply.core.writing_defaults import DEFAULT_PHRASES, DEFAULT_WORDS


class HintTests(unittest.TestCase):
    def test_closer_hint_makes_no_numeric_claim(self):
        (hint,) = [h for term, h in DEFAULT_PHRASES if term == "I look forward to discussing"]
        self.assertNotRegex(hint.lower(), r"half|most|\bmany\b|percent|%|\d")

    def test_no_hint_claims_a_proportion(self):
        for term, hint in DEFAULT_WORDS + DEFAULT_PHRASES:
            with self.subTest(term=term):
                self.assertIsNone(re.search(r"half of|most |percent|%|\d", hint.lower()))


if __name__ == "__main__":
    unittest.main()
