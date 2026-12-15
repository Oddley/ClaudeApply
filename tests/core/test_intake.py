import unittest

from claudeapply.core.ats import JobPosting
from claudeapply.core.intake import intake_filename, intake_markdown

POSTING = JobPosting(title="Staff Engineer", company="Acme Corp", location="Remote (EU)",
                     text="Build things.\nWith Python.")


class IntakeTests(unittest.TestCase):
    def test_filename_uses_slugs(self):
        self.assertEqual(intake_filename("Acme Corp", "Staff Engineer"), "intake_AcmeCorp_StaffEngineer.md")

    def test_markdown_carries_everything_production_needs(self):
        md = intake_markdown(POSTING, "https://jobs.lever.co/acme/1", "api", "2026-12-15", "merged")
        for expected in ("# Acme Corp: Staff Engineer", "https://jobs.lever.co/acme/1", "Remote (EU)",
                         "Fetched via: api", "2026-12-15", "Layout: merged",
                         "## Gap analysis", "## Q&A", "## Cover letter angles",
                         "## Job description", "Build things.\nWith Python."):
            self.assertIn(expected, md)

    def test_resume_variant_is_left_for_claude(self):
        md = intake_markdown(POSTING, "u", "paste", "d", "separate")
        self.assertIn("Resume variant: (choose)", md)


if __name__ == "__main__":
    unittest.main()
