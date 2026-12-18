"""A4: any uncaught exception becomes one plain-language line naming what to do."""

import subprocess
import unittest

from claudeapply.core.errors import plain_message


class PypdfError(Exception):
    __module__ = "pypdf.errors"


class PlainMessageTests(unittest.TestCase):
    def test_runtime_error_text_is_kept(self):
        self.assertEqual(plain_message(RuntimeError("chromium produced no PDF.")), "chromium produced no PDF.")

    def test_renderer_timeout_names_the_limit_and_a_fix(self):
        msg = plain_message(subprocess.TimeoutExpired(["chrome"], 120))
        self.assertIn("120 seconds", msg)
        self.assertIn("browser", msg)

    def test_pypdf_error_says_pdf_and_keeps_detail(self):
        msg = plain_message(PypdfError("EOF marker not found"))
        self.assertIn("PDF", msg)
        self.assertIn("EOF marker not found", msg)

    def test_missing_file_names_the_file(self):
        err = FileNotFoundError(2, "No such file or directory", "me/resumes/x.html")
        self.assertIn("me/resumes/x.html", plain_message(err))

    def test_unknown_exception_names_its_type(self):
        msg = plain_message(KeyError("oops"))
        self.assertIn("KeyError", msg)


if __name__ == "__main__":
    unittest.main()
