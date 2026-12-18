"""A1: parsers tolerate string-or-object fields and non-string text; never raise."""

import json
import unittest

from claudeapply.core.ats import detect, parse_api_payload, parse_jsonld_posting


def page(obj):
    return f'<html><head><script type="application/ld+json">{json.dumps(obj)}</script></head></html>'


def posting(**fields):
    return {"@type": "JobPosting", "title": "Engineer", "description": "<p>Work</p>", **fields}


class JsonLdShapeTests(unittest.TestCase):
    def test_hiring_organization_as_plain_string(self):
        (p,) = parse_jsonld_posting(page(posting(hiringOrganization="Acme")))
        self.assertEqual(p.company, "Acme")

    def test_hiring_organization_as_list_of_objects(self):
        (p,) = parse_jsonld_posting(page(posting(hiringOrganization=[{"name": "Acme"}])))
        self.assertEqual(p.company, "Acme")

    def test_hiring_organization_with_non_string_name(self):
        (p,) = parse_jsonld_posting(page(posting(hiringOrganization={"name": None})))
        self.assertEqual(p.company, "")

    def test_job_location_as_plain_string(self):
        (p,) = parse_jsonld_posting(page(posting(jobLocation="Seattle, WA")))
        self.assertEqual(p.location, "Seattle, WA")

    def test_job_location_list_mixing_strings_and_objects(self):
        places = ["Remote", {"address": {"addressLocality": "Austin", "addressRegion": "TX"}}]
        (p,) = parse_jsonld_posting(page(posting(jobLocation=places)))
        self.assertEqual(p.location, "Remote; Austin, TX")

    def test_address_as_plain_string(self):
        (p,) = parse_jsonld_posting(page(posting(jobLocation={"address": "1 Main St, Reno"})))
        self.assertEqual(p.location, "1 Main St, Reno")

    def test_address_country_as_object_or_string(self):
        for country in ({"@type": "Country", "name": "US"}, "US"):
            with self.subTest(country=country):
                loc = {"address": {"addressLocality": "Reno", "addressCountry": country}}
                (p,) = parse_jsonld_posting(page(posting(jobLocation=loc)))
                self.assertEqual(p.location, "Reno, US")

    def test_non_string_address_parts_do_not_raise(self):
        loc = {"address": {"addressLocality": 98101, "addressRegion": None, "addressCountry": ["US"]}}
        (p,) = parse_jsonld_posting(page(posting(jobLocation=loc)))
        self.assertIn("98101", p.location)

    def test_null_entries_in_job_location_list(self):
        (p,) = parse_jsonld_posting(page(posting(jobLocation=[None, {"address": {"addressLocality": "Reno"}}])))
        self.assertEqual(p.location, "Reno")

    def test_non_string_description_is_empty_text(self):
        for description in (None, ["a", "b"], 7):
            with self.subTest(description=description):
                (p,) = parse_jsonld_posting(page(posting(description=description)))
                self.assertEqual(p.text, "")


class ApiShapeTests(unittest.TestCase):
    def parse(self, url, data):
        (m,) = detect(url)
        return parse_api_payload(m, json.dumps(data))

    def test_greenhouse_location_as_string_and_null_content(self):
        (p,) = self.parse("https://boards.greenhouse.io/acme/jobs/1",
                          {"title": "T", "location": "Remote", "content": None, "company_name": 5})
        self.assertEqual((p.location, p.text), ("Remote", ""))

    def test_lever_with_odd_shapes(self):
        (p,) = self.parse("https://jobs.lever.co/acme/abc",
                          {"text": "T", "categories": "Berlin", "lists": ["x", {"text": None, "content": None}],
                           "descriptionPlain": None})
        self.assertEqual(p.title, "T")

    def test_ashby_with_odd_shapes(self):
        (p,) = self.parse("https://jobs.ashbyhq.com/acme/id-1",
                          {"jobs": ["junk", {"id": "id-1", "title": "T", "location": {"name": "NYC"},
                                              "descriptionHtml": None}]})
        self.assertEqual((p.title, p.location), ("T", "NYC"))

    def test_smartrecruiters_with_odd_shapes(self):
        (p,) = self.parse("https://jobs.smartrecruiters.com/Acme/123-x",
                          {"name": "T", "company": "Acme", "location": "Lisbon", "jobAd": {"sections": ["x"]}})
        self.assertEqual(p.title, "T")

    def test_top_level_array_payload_is_empty(self):
        (m,) = detect("https://boards.greenhouse.io/acme/jobs/1")
        self.assertEqual(parse_api_payload(m, "[1, 2]"), ())


if __name__ == "__main__":
    unittest.main()
