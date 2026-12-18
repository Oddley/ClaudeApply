"""A3: route-style fragments identify the job on single-page career sites; others are noise."""

import unittest

from claudeapply.core.urls import clean_url


class RouteFragmentTests(unittest.TestCase):
    def test_keeps_hash_slash_route(self):
        self.assertEqual(clean_url("https://a.com/careers#/jobs/42"), "https://a.com/careers#/jobs/42")

    def test_keeps_hashbang_route(self):
        self.assertEqual(clean_url("https://a.com/careers#!/jobs/42"), "https://a.com/careers#!/jobs/42")

    def test_still_drops_plain_anchor(self):
        self.assertEqual(clean_url("https://a.com/job/1#apply"), "https://a.com/job/1")

    def test_route_fragment_survives_tracking_strip(self):
        self.assertEqual(clean_url("https://a.com/careers?utm_source=x#/jobs/42"), "https://a.com/careers#/jobs/42")

    def test_bare_hash_slash_is_dropped(self):
        self.assertEqual(clean_url("https://a.com/job/1#/"), "https://a.com/job/1")


if __name__ == "__main__":
    unittest.main()
