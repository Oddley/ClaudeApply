"""A13: Greenhouse postings on a company's own domain (gh_jid query parameter)."""

import json
import unittest
from pathlib import Path

from claudeapply.core.ats import detect, find_greenhouse_token, parse_api_payload, with_greenhouse_board

FIXTURES = Path(__file__).parent / "fixtures"
URL = "https://careers.exampleco.com/open-roles?gh_jid=4567890"


def fixture(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


class DetectTests(unittest.TestCase):
    def test_gh_jid_on_company_domain_is_greenhouse_without_a_board_yet(self):
        (m,) = detect(URL)
        self.assertEqual((m.ats, m.job_id, m.company, m.api_url), ("greenhouse", "4567890", "", ""))

    def test_non_numeric_gh_jid_is_ignored(self):
        self.assertEqual(detect("https://exampleco.com/jobs?gh_jid=abc"), ())

    def test_greenhouse_hosted_urls_are_unchanged(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/9?gh_jid=9")
        self.assertEqual(m.company, "acme")


class FindTokenTests(unittest.TestCase):
    def test_embed_reference_in_page(self):
        self.assertEqual(find_greenhouse_token(fixture("greenhouse_company_page.html")), "exampleco")

    def test_job_boards_reference_in_page(self):
        self.assertEqual(find_greenhouse_token(fixture("greenhouse_company_page_job_boards.html")), "exampleco")

    def test_page_without_a_board_reference(self):
        self.assertEqual(find_greenhouse_token(fixture("plain_company_page.html")), "")

    def test_empty_markup(self):
        self.assertEqual(find_greenhouse_token(""), "")


class ResolveTests(unittest.TestCase):
    def test_token_completes_the_match(self):
        (m,) = detect(URL)
        resolved = with_greenhouse_board(m, "exampleco")
        self.assertEqual(resolved.api_url, "https://boards-api.greenhouse.io/v1/boards/exampleco/jobs/4567890")
        self.assertEqual(resolved.company, "exampleco")

    def test_resolved_match_parses_a_greenhouse_payload(self):
        (m,) = detect(URL)
        data = {"title": "Senior Platform Engineer", "location": {"name": "Remote"}, "content": "x"}
        (p,) = parse_api_payload(with_greenhouse_board(m, "exampleco"), json.dumps(data))
        self.assertEqual((p.title, p.company), ("Senior Platform Engineer", "exampleco"))


if __name__ == "__main__":
    unittest.main()
