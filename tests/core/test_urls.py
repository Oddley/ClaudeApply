import unittest

from claudeapply.core.urls import clean_url, host_of


class CleanUrlTests(unittest.TestCase):
    def test_strips_utm_and_tracking_params(self):
        url = "https://jobs.lever.co/acme/123e4567?utm_source=x&utm_medium=y&ref=abc&lever-source=LinkedIn"
        self.assertEqual(clean_url(url), "https://jobs.lever.co/acme/123e4567")

    def test_keeps_meaningful_params(self):
        url = "https://acme.com/careers?gh_jid=4567&utm_campaign=z"
        self.assertEqual(clean_url(url), "https://acme.com/careers?gh_jid=4567")

    def test_drops_fragment(self):
        self.assertEqual(clean_url("https://a.com/job/1#apply"), "https://a.com/job/1")

    def test_lowercases_host_only(self):
        self.assertEqual(clean_url("https://Jobs.Lever.CO/Acme/ID"), "https://jobs.lever.co/Acme/ID")

    def test_linkedin_view_url_is_canonical(self):
        url = "https://www.linkedin.com/jobs/view/senior-engineer-at-acme-3912345678/?trk=abc&refId=x"
        self.assertEqual(clean_url(url), "https://www.linkedin.com/jobs/view/3912345678/")

    def test_linkedin_current_job_id_is_canonical(self):
        url = "https://www.linkedin.com/jobs/collections/recommended/?currentJobId=3912345678&origin=x"
        self.assertEqual(clean_url(url), "https://www.linkedin.com/jobs/view/3912345678/")

    def test_indeed_keeps_only_jk(self):
        url = "https://www.indeed.com/viewjob?jk=abc123&from=serp&vjs=3"
        self.assertEqual(clean_url(url), "https://www.indeed.com/viewjob?jk=abc123")

    def test_adds_scheme_when_missing(self):
        self.assertEqual(clean_url("jobs.lever.co/acme/1"), "https://jobs.lever.co/acme/1")

    def test_surrounding_whitespace_is_trimmed(self):
        self.assertEqual(clean_url("  https://a.com/j/1  "), "https://a.com/j/1")


class HostOfTests(unittest.TestCase):
    def test_host_drops_www_and_port(self):
        self.assertEqual(host_of("https://www.Acme.com:443/jobs"), "acme.com")


if __name__ == "__main__":
    unittest.main()
