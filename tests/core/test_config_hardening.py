"""A6, A8, A11: stricter config parsing and unknown-key detection."""

import unittest

from claudeapply.core.config import ConfigError, parse_config, unknown_config_keys

MINIMAL = {
    "user": {"name": "Alex Rivera"},
    "resume": {"variants": [{"name": "engineer", "file": "resumes/engineer.html", "use_when": "IC roles"}]},
}


class FilenamePlaceholderTests(unittest.TestCase):
    def test_known_placeholders_are_accepted(self):
        cfg = parse_config({**MINIMAL, "output": {"filename": "{company}-{role}-{prefix}"}})
        self.assertEqual(cfg.output.filename, "{company}-{role}-{prefix}")

    def test_unknown_placeholder_is_rejected_naming_it(self):
        with self.assertRaises(ConfigError) as ctx:
            parse_config({**MINIMAL, "output": {"filename": "{prefix}_{date}"}})
        self.assertIn("{date}", str(ctx.exception))

    def test_positional_placeholder_is_rejected(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "output": {"filename": "{}_{company}"}})

    def test_attribute_access_is_rejected(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "output": {"filename": "{company.__class__}"}})

    def test_unbalanced_braces_are_rejected(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "output": {"filename": "{prefix"}})


class WritingAllowTests(unittest.TestCase):
    def test_allow_must_be_a_list(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "writing": {"allow": "excited"}})

    def test_allow_entries_must_be_text(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "writing": {"allow": ["delve", 3]}})


class UnknownKeyTests(unittest.TestCase):
    def test_valid_config_has_none(self):
        raw = {**MINIMAL, "render": {"page_size": "A4", "keep_together": {"enabled": True, "class": "k"}},
               "writing": {"allow": []}}
        self.assertEqual(unknown_config_keys(raw), ())

    def test_misspelled_key_is_listed_with_its_table(self):
        raw = {**MINIMAL, "render": {"pagesize": "A4"}, "writing": {"forbid_emdash": True}}
        self.assertEqual(unknown_config_keys(raw), ("render.pagesize", "writing.forbid_emdash"))

    def test_unknown_top_level_table(self):
        self.assertEqual(unknown_config_keys({**MINIMAL, "extras": {}}), ("extras",))

    def test_claude_read_tables_accept_anything(self):
        raw = {**MINIMAL, "location": {"home": "Anywhere", "custom": {"x": 1}}, "intake": {"whatever": True}}
        self.assertEqual(unknown_config_keys(raw), ())

    def test_unknown_key_inside_a_variant(self):
        raw = {"user": {"name": "A B"},
               "resume": {"variants": [{"name": "n", "file": "f", "use_when": "u", "usewhen": "x"}]}}
        self.assertEqual(unknown_config_keys(raw), ("resume.variants[0].usewhen",))

    def test_non_table_sections_do_not_raise(self):
        self.assertEqual(unknown_config_keys({"user": "oops", "render": {"keep_together": 3}}), ())


if __name__ == "__main__":
    unittest.main()
