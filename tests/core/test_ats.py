import json
import unittest

from claudeapply.core.ats import detect, parse_api_payload, parse_jsonld_posting


class DetectTests(unittest.TestCase):
    def test_greenhouse_board_url(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/4567890")
        self.assertEqual(m.ats, "greenhouse")
        self.assertEqual(m.api_url, "https://boards-api.greenhouse.io/v1/boards/acme/jobs/4567890")

    def test_greenhouse_job_boards_host(self):
        (m,) = detect("https://job-boards.greenhouse.io/acme/jobs/4567890")
        self.assertEqual(m.api_url, "https://boards-api.greenhouse.io/v1/boards/acme/jobs/4567890")

    def test_greenhouse_embed_url(self):
        (m,) = detect("https://boards.greenhouse.io/embed/job_app?for=acme&token=4567890")
        self.assertEqual(m.api_url, "https://boards-api.greenhouse.io/v1/boards/acme/jobs/4567890")

    def test_lever_url(self):
        (m,) = detect("https://jobs.lever.co/acme/0b1c2d3e-aaaa-bbbb-cccc-1234567890ab")
        self.assertEqual(m.ats, "lever")
        self.assertEqual(m.api_url, "https://api.lever.co/v0/postings/acme/0b1c2d3e-aaaa-bbbb-cccc-1234567890ab")

    def test_lever_eu_url(self):
        (m,) = detect("https://jobs.eu.lever.co/acme/0b1c2d3e-aaaa-bbbb-cccc-1234567890ab")
        self.assertTrue(m.api_url.startswith("https://api.eu.lever.co/v0/postings/acme/"))

    def test_ashby_url(self):
        (m,) = detect("https://jobs.ashbyhq.com/acme/0b1c2d3e-aaaa-bbbb-cccc-1234567890ab")
        self.assertEqual(m.ats, "ashby")
        self.assertEqual(m.api_url, "https://api.ashbyhq.com/posting-api/job-board/acme")
        self.assertEqual(m.job_id, "0b1c2d3e-aaaa-bbbb-cccc-1234567890ab")

    def test_smartrecruiters_url(self):
        (m,) = detect("https://jobs.smartrecruiters.com/AcmeInc/744000012345678-senior-engineer")
        self.assertEqual(m.ats, "smartrecruiters")
        self.assertEqual(m.api_url, "https://api.smartrecruiters.com/v1/companies/AcmeInc/postings/744000012345678")

    def test_unknown_host_has_no_match(self):
        self.assertEqual(detect("https://acme.com/careers/123"), ())


class ParseApiPayloadTests(unittest.TestCase):
    def test_greenhouse_payload(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/1")
        data = {"title": "Staff Engineer", "company_name": "Acme", "location": {"name": "Remote"},
                "content": "&lt;p&gt;Build things&lt;/p&gt;&lt;ul&gt;&lt;li&gt;Python&lt;/li&gt;&lt;/ul&gt;"}
        (p,) = parse_api_payload(m, json.dumps(data))
        self.assertEqual((p.title, p.company, p.location), ("Staff Engineer", "Acme", "Remote"))
        self.assertEqual(p.text, "Build things\nPython")

    def test_greenhouse_without_company_name_uses_board_token(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/1")
        (p,) = parse_api_payload(m, json.dumps({"title": "T", "location": {"name": "X"}, "content": "x"}))
        self.assertEqual(p.company, "acme")

    def test_lever_payload(self):
        (m,) = detect("https://jobs.lever.co/acme/abc")
        data = {"text": "Backend Engineer", "categories": {"location": "Berlin"},
                "descriptionPlain": "About us.", "lists": [{"text": "You will", "content": "<li>Ship</li>"}],
                "additionalPlain": "Benefits."}
        (p,) = parse_api_payload(m, json.dumps(data))
        self.assertEqual(p.title, "Backend Engineer")
        self.assertEqual(p.location, "Berlin")
        self.assertEqual(p.text, "About us.\nYou will\nShip\nBenefits.")

    def test_ashby_payload_selects_job_by_id(self):
        (m,) = detect("https://jobs.ashbyhq.com/acme/id-2")
        data = {"jobs": [
            {"id": "id-1", "title": "Other", "location": "NYC", "descriptionPlain": "no"},
            {"id": "id-2", "title": "Platform Engineer", "location": "Remote", "descriptionPlain": "yes"},
        ]}
        (p,) = parse_api_payload(m, json.dumps(data))
        self.assertEqual((p.title, p.location, p.text), ("Platform Engineer", "Remote", "yes"))

    def test_ashby_payload_without_the_job_is_empty(self):
        (m,) = detect("https://jobs.ashbyhq.com/acme/id-9")
        self.assertEqual(parse_api_payload(m, json.dumps({"jobs": []})), ())

    def test_smartrecruiters_payload(self):
        (m,) = detect("https://jobs.smartrecruiters.com/Acme/123-x")
        data = {"name": "QA Lead", "company": {"name": "Acme"},
                "location": {"city": "Lisbon", "country": "pt", "remote": False},
                "jobAd": {"sections": {"jobDescription": {"text": "<p>Test</p>"},
                                       "qualifications": {"text": "<p>Care</p>"}}}}
        (p,) = parse_api_payload(m, json.dumps(data))
        self.assertEqual((p.title, p.company, p.location), ("QA Lead", "Acme", "Lisbon, PT"))
        self.assertEqual(p.text, "Test\nCare")

    def test_malformed_json_is_empty(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/1")
        self.assertEqual(parse_api_payload(m, "<html>blocked</html>"), ())

    def test_payload_without_title_is_empty(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/1")
        self.assertEqual(parse_api_payload(m, json.dumps({"content": "x"})), ())


class JsonLdTests(unittest.TestCase):
    def page(self, obj):
        return f'<html><head><script type="application/ld+json">{json.dumps(obj)}</script></head><body/></html>'

    def test_jobposting_is_parsed(self):
        html = self.page({"@context": "https://schema.org", "@type": "JobPosting", "title": "Data Engineer",
                          "hiringOrganization": {"@type": "Organization", "name": "Acme"},
                          "jobLocation": {"@type": "Place", "address": {"addressLocality": "Toronto",
                                                                        "addressRegion": "ON",
                                                                        "addressCountry": "CA"}},
                          "description": "<p>Pipelines</p>"})
        (p,) = parse_jsonld_posting(html)
        self.assertEqual((p.title, p.company, p.location, p.text),
                         ("Data Engineer", "Acme", "Toronto, ON, CA", "Pipelines"))

    def test_jobposting_inside_graph(self):
        html = self.page({"@graph": [{"@type": "WebPage"}, {"@type": "JobPosting", "title": "T",
                                                             "hiringOrganization": {"name": "A"},
                                                             "description": "d"}]})
        (p,) = parse_jsonld_posting(html)
        self.assertEqual(p.title, "T")

    def test_telecommute_location_is_remote(self):
        html = self.page({"@type": "JobPosting", "title": "T", "hiringOrganization": {"name": "A"},
                          "jobLocationType": "TELECOMMUTE", "description": "d"})
        (p,) = parse_jsonld_posting(html)
        self.assertEqual(p.location, "Remote")

    def test_page_without_jsonld_is_empty(self):
        self.assertEqual(parse_jsonld_posting("<html><body>Hi</body></html>"), ())

    def test_broken_jsonld_is_skipped(self):
        html = '<script type="application/ld+json">{not json</script>'
        self.assertEqual(parse_jsonld_posting(html), ())


if __name__ == "__main__":
    unittest.main()
