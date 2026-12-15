import unittest

from claudeapply.core.fetch_ladder import (
    EMPTY_REGISTRY,
    parse_registry,
    plan_ladder,
    record_outcome,
    registry_to_raw,
)

ALL = ("api", "jsonld", "browser", "paste")


class PlanLadderTests(unittest.TestCase):
    def test_unknown_host_with_api_uses_full_ladder(self):
        self.assertEqual(plan_ladder(EMPTY_REGISTRY, "jobs.lever.co", ALL, has_api=True), ALL)

    def test_no_api_match_skips_api(self):
        self.assertEqual(plan_ladder(EMPTY_REGISTRY, "acme.com", ALL, has_api=False),
                         ("jsonld", "browser", "paste"))

    def test_only_allowed_methods_are_used(self):
        self.assertEqual(plan_ladder(EMPTY_REGISTRY, "acme.com", ("paste",), has_api=True), ("paste",))

    def test_known_working_method_goes_first(self):
        reg = record_outcome(EMPTY_REGISTRY, "acme.com", "browser", ok=True, date="2026-12-15")
        self.assertEqual(plan_ladder(reg, "acme.com", ALL, has_api=False), ("browser", "jsonld", "paste"))

    def test_known_failures_are_skipped(self):
        reg = record_outcome(EMPTY_REGISTRY, "acme.com", "jsonld", ok=False, date="2026-12-15")
        self.assertEqual(plan_ladder(reg, "acme.com", ALL, has_api=False), ("browser", "paste"))

    def test_if_everything_failed_fall_back_to_full_ladder(self):
        reg = EMPTY_REGISTRY
        for m in ("jsonld", "browser", "paste"):
            reg = record_outcome(reg, "acme.com", m, ok=False, date="2026-12-15")
        self.assertEqual(plan_ladder(reg, "acme.com", ALL, has_api=False), ("jsonld", "browser", "paste"))


class RecordOutcomeTests(unittest.TestCase):
    def test_record_returns_new_registry_and_leaves_old_untouched(self):
        new = record_outcome(EMPTY_REGISTRY, "acme.com", "api", ok=True, date="2026-12-15")
        self.assertEqual(registry_to_raw(EMPTY_REGISTRY), {})
        self.assertEqual(registry_to_raw(new)["acme.com"]["works"], "api")

    def test_success_clears_that_method_from_failures(self):
        reg = record_outcome(EMPTY_REGISTRY, "a.com", "jsonld", ok=False, date="d1")
        reg = record_outcome(reg, "a.com", "jsonld", ok=True, date="d2")
        raw = registry_to_raw(reg)["a.com"]
        self.assertEqual(raw["failed"], [])
        self.assertEqual(raw["works"], "jsonld")
        self.assertEqual(raw["updated"], "d2")

    def test_failure_of_working_method_forgets_it(self):
        reg = record_outcome(EMPTY_REGISTRY, "a.com", "api", ok=True, date="d1")
        reg = record_outcome(reg, "a.com", "api", ok=False, date="d2")
        raw = registry_to_raw(reg)["a.com"]
        self.assertEqual(raw["works"], "")
        self.assertEqual(raw["failed"], ["api"])


class RegistryRoundTripTests(unittest.TestCase):
    def test_round_trip(self):
        raw = {"acme.com": {"works": "browser", "failed": ["jsonld"], "updated": "2026-12-15"}}
        self.assertEqual(registry_to_raw(parse_registry(raw)), raw)

    def test_unknown_methods_in_file_are_dropped(self):
        raw = {"acme.com": {"works": "telepathy", "failed": ["fax", "api"], "updated": "x"}}
        self.assertEqual(registry_to_raw(parse_registry(raw))["acme.com"],
                         {"works": "", "failed": ["api"], "updated": "x"})

    def test_garbage_entries_are_dropped(self):
        self.assertEqual(registry_to_raw(parse_registry({"a.com": "nope", "b.com": 3})), {})


if __name__ == "__main__":
    unittest.main()
