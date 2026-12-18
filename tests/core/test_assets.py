"""A14: local asset references resolve against me/ (ClaudeApply ADR-0001 keeps user files there)."""

import unittest

from claudeapply.core.assets import local_references, with_base_href


class LocalReferencesTests(unittest.TestCase):
    def test_finds_img_src_and_link_href(self):
        markup = '<link rel="stylesheet" href="theme/extra.css"><img src="images/logo.png">'
        self.assertEqual(local_references(markup), ("theme/extra.css", "images/logo.png"))

    def test_finds_css_url_in_style_blocks_and_attributes(self):
        markup = ('<style>.h { background: url("images/bg.png"); } .f { src: url(fonts/a.woff2) }</style>'
                  '<div style="background:url(\'images/x.jpg\')"></div>')
        self.assertEqual(local_references(markup), ("images/bg.png", "fonts/a.woff2", "images/x.jpg"))

    def test_ignores_remote_data_and_fragment_references(self):
        markup = ('<img src="https://x.com/a.png"><img src="//cdn.x.com/a.png"><img src="data:image/png;base64,AA==">'
                  '<a href="mailto:a@b.co">m</a><a href="#top">t</a><style>a{background:url(data:image/gif;base64,R0l)}</style>')
        self.assertEqual(local_references(markup), ())

    def test_anchor_links_are_not_assets(self):
        self.assertEqual(local_references('<a href="resume.html">other page</a>'), ())

    def test_strips_query_and_fragment_and_dedupes(self):
        markup = '<img src="a/b.png?v=2"><img src="a/b.png#x">'
        self.assertEqual(local_references(markup), ("a/b.png",))

    def test_root_and_drive_paths_are_not_relative(self):
        self.assertEqual(local_references('<img src="/abs/a.png"><img src="C:/a.png">'), ())

    def test_empty_src_is_ignored(self):
        self.assertEqual(local_references('<img src="">'), ())


class WithBaseHrefTests(unittest.TestCase):
    def test_inserts_base_as_first_child_of_head(self):
        out = with_base_href("<html><head><title>t</title></head><body/></html>", "file:///me/")
        self.assertIn('<head><base href="file:///me/">', out)

    def test_head_with_attributes(self):
        out = with_base_href('<html><HEAD lang="en"><meta></HEAD></html>', "file:///me/")
        self.assertIn('<HEAD lang="en"><base href="file:///me/">', out)

    def test_without_head_prepends(self):
        self.assertEqual(with_base_href("<p>x</p>", "file:///me/"), '<base href="file:///me/"><p>x</p>')

    def test_href_is_attribute_escaped(self):
        self.assertIn('href="file:///a&amp;b/"', with_base_href("<p/>", "file:///a&b/"))


if __name__ == "__main__":
    unittest.main()
