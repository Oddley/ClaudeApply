import unittest

from claudeapply.core.envcheck import EnvFacts, assess

GOOD = EnvFacts(python_version=(3, 12), has_pypdf=True, renderer="msedge.exe",
                me_exists=True, config_error="")


class AssessTests(unittest.TestCase):
    def test_all_good(self):
        self.assertTrue(all(c.ok for c in assess(GOOD)))

    def test_old_python_fails_with_fix(self):
        checks = assess(EnvFacts((3, 9), True, "x", True, ""))
        py = next(c for c in checks if c.name == "python")
        self.assertFalse(py.ok)
        self.assertIn("3.11", py.fix)

    def test_missing_renderer_fails(self):
        checks = assess(EnvFacts((3, 12), True, "", True, ""))
        self.assertFalse(next(c for c in checks if c.name == "renderer").ok)

    def test_config_error_is_reported(self):
        checks = assess(EnvFacts((3, 12), True, "x", True, "user.name is required"))
        cfg = next(c for c in checks if c.name == "config")
        self.assertFalse(cfg.ok)
        self.assertIn("user.name", cfg.fix)

    def test_missing_me_folder_points_to_setup(self):
        checks = assess(EnvFacts((3, 12), True, "x", False, ""))
        self.assertIn("setup", next(c for c in checks if c.name == "me folder").fix)


if __name__ == "__main__":
    unittest.main()
