"""A7, A11, A12: version gate text and check-env warnings."""

import unittest

from claudeapply.core.envcheck import EnvFacts, old_python_report, warnings

GOOD = dict(python_version=(3, 12), has_pypdf=True, renderer="x", me_exists=True, config_error="")


class OldPythonReportTests(unittest.TestCase):
    def test_old_version_reports_fail_with_fix(self):
        report = old_python_report((3, 10))
        self.assertIn("[FAIL] python: 3.10", report)
        self.assertIn("3.11", report)

    def test_supported_version_has_no_report(self):
        self.assertEqual(old_python_report((3, 11)), "")


class WarningsTests(unittest.TestCase):
    def test_clean_facts_have_no_warnings(self):
        self.assertEqual(warnings(EnvFacts(**GOOD)), ())

    def test_unknown_keys_are_listed(self):
        (w,) = warnings(EnvFacts(**GOOD, unknown_config_keys=("render.pagesize", "extras")))
        self.assertIn("render.pagesize", w)
        self.assertIn("extras", w)

    def test_sample_name_is_flagged_ignoring_case_and_spacing(self):
        (w,) = warnings(EnvFacts(**GOOD, user_name="  jane   q  public", sample_name="Jane Q Public"))
        self.assertIn("sample", w)

    def test_different_name_is_not_flagged(self):
        self.assertEqual(warnings(EnvFacts(**GOOD, user_name="Alex Rivera", sample_name="Jane Q Public")), ())

    def test_missing_sample_name_never_warns(self):
        self.assertEqual(warnings(EnvFacts(**GOOD, user_name="", sample_name="")), ())


if __name__ == "__main__":
    unittest.main()
