import unittest

from claudeapply.core.page_spec import chromium_css, expand_margin, inject_css, wkhtml_args


class ExpandMarginTests(unittest.TestCase):
    def test_one_value(self):
        self.assertEqual(expand_margin("0.5in"), ("0.5in", "0.5in", "0.5in", "0.5in"))

    def test_two_values(self):
        self.assertEqual(expand_margin("0.6in 0.7in"), ("0.6in", "0.7in", "0.6in", "0.7in"))

    def test_three_values(self):
        self.assertEqual(expand_margin("1cm 2cm 3cm"), ("1cm", "2cm", "3cm", "2cm"))

    def test_four_values(self):
        self.assertEqual(expand_margin("1in 2in 3in 4in"), ("1in", "2in", "3in", "4in"))


class ChromiumCssTests(unittest.TestCase):
    def test_page_rule_and_zoom(self):
        css = chromium_css("A4", "0.6in 0.7in", 0.94, "keep-together")
        self.assertIn("@page { size: A4; margin: 0.6in 0.7in; }", css)
        self.assertIn("zoom: 0.94", css)
        self.assertIn(".keep-together { break-inside: avoid; page-break-inside: avoid; }", css)

    def test_no_keep_class_means_no_keep_rule(self):
        self.assertNotIn("break-inside", chromium_css("Letter", "0.5in", 1.0, ""))


class WkhtmlArgsTests(unittest.TestCase):
    def test_args_carry_size_margins_and_zoom(self):
        args = wkhtml_args("Letter", "0.6in 0.7in", 0.9)
        self.assertEqual(args, ("--page-size", "Letter", "-T", "0.6in", "-R", "0.7in",
                                "-B", "0.6in", "-L", "0.7in", "--zoom", "0.9"))


class InjectCssTests(unittest.TestCase):
    def test_injects_before_head_close(self):
        out = inject_css("<html><head><title>x</title></head><body/></html>", "p{}")
        self.assertIn("<style>\np{}\n</style></head>", out)

    def test_injects_at_top_without_head(self):
        self.assertTrue(inject_css("<p>hi</p>", "p{}").startswith("<style>\np{}\n</style>"))


if __name__ == "__main__":
    unittest.main()
