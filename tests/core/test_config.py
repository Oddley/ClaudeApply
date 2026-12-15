import unittest

from claudeapply.core.config import ConfigError, UNLIMITED_PAGES, parse_config

MINIMAL = {
    "user": {"name": "Alex Rivera"},
    "resume": {"variants": [{"name": "engineer", "file": "resumes/engineer.html", "use_when": "IC roles"}]},
}


class ParseConfigTests(unittest.TestCase):
    def test_minimal_config_fills_defaults(self):
        cfg = parse_config(MINIMAL)
        self.assertEqual(cfg.user.name, "Alex Rivera")
        self.assertEqual(cfg.user.file_prefix, "Rivera")
        self.assertEqual(cfg.resume.max_pages, 1)
        self.assertEqual(cfg.cover_letter.max_pages, 1)
        self.assertTrue(cfg.cover_letter.required)
        self.assertEqual(cfg.output.layout, "merged")
        self.assertEqual(cfg.output.merged_order, ("cover_letter", "resume"))
        self.assertEqual(cfg.render.page_size, "Letter")
        self.assertEqual(cfg.fetch.allow, ("api", "jsonld", "browser", "paste"))

    def test_variants_parse_into_tuple(self):
        cfg = parse_config(MINIMAL)
        self.assertEqual(len(cfg.resume.variants), 1)
        self.assertEqual(cfg.resume.variants[0].name, "engineer")
        self.assertEqual(cfg.resume.variants[0].file, "resumes/engineer.html")

    def test_zero_max_pages_means_unlimited(self):
        raw = {**MINIMAL, "resume": {**MINIMAL["resume"], "max_pages": 0}}
        self.assertEqual(parse_config(raw).resume.max_pages, UNLIMITED_PAGES)

    def test_missing_user_name_is_an_error(self):
        with self.assertRaises(ConfigError) as ctx:
            parse_config({"resume": MINIMAL["resume"]})
        self.assertIn("user.name", str(ctx.exception))

    def test_no_variants_is_an_error(self):
        with self.assertRaises(ConfigError):
            parse_config({"user": {"name": "A B"}, "resume": {"variants": []}})

    def test_unknown_layout_is_an_error(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "output": {"layout": "stapled"}})

    def test_unknown_fetch_method_is_an_error(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "fetch": {"allow": ["api", "carrier-pigeon"]}})

    def test_min_zoom_must_be_between_zero_and_one(self):
        with self.assertRaises(ConfigError):
            parse_config({**MINIMAL, "render": {"min_zoom": 1.5}})

    def test_keep_together_disabled_yields_empty_class(self):
        cfg = parse_config({**MINIMAL, "render": {"keep_together": {"enabled": False}}})
        self.assertEqual(cfg.render.keep_together_class, "")

    def test_keep_together_enabled_by_default(self):
        self.assertEqual(parse_config(MINIMAL).render.keep_together_class, "keep-together")


class WritingRulesTests(unittest.TestCase):
    def test_defaults_include_em_dash_and_common_flags(self):
        rules = parse_config(MINIMAL).writing
        self.assertTrue(rules.forbid_em_dash)
        terms = {f.term for f in rules.words}
        self.assertIn("delve", terms)

    def test_allow_removes_a_default_word(self):
        cfg = parse_config({**MINIMAL, "writing": {"allow": ["delve"]}})
        self.assertNotIn("delve", {f.term for f in cfg.writing.words})

    def test_extra_words_accept_plain_strings(self):
        cfg = parse_config({**MINIMAL, "writing": {"extra_words": ["synergy"]}})
        self.assertIn("synergy", {f.term for f in cfg.writing.words})

    def test_extra_words_accept_term_and_hint(self):
        cfg = parse_config({**MINIMAL, "writing": {"extra_words": [{"term": "rockstar", "hint": "cut it"}]}})
        flag = next(f for f in cfg.writing.words if f.term == "rockstar")
        self.assertEqual(flag.hint, "cut it")

    def test_defaults_can_be_switched_off(self):
        cfg = parse_config({**MINIMAL, "writing": {"use_default_flags": False}})
        self.assertEqual(cfg.writing.words, ())
        self.assertEqual(cfg.writing.phrases, ())


if __name__ == "__main__":
    unittest.main()
