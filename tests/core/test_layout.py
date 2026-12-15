import unittest

from claudeapply.core.layout import (
    KeepBlock,
    OutputFile,
    keep_together_blocks,
    output_plan,
    split_blocks,
    trailing_blank_pages,
    zoom_steps,
)


class ZoomStepsTests(unittest.TestCase):
    def test_starts_at_one_and_ends_at_min(self):
        steps = zoom_steps(0.85)
        self.assertEqual(steps[0], 1.0)
        self.assertEqual(steps[-1], 0.85)

    def test_steps_are_strictly_descending(self):
        steps = zoom_steps(0.8)
        self.assertTrue(all(a > b for a, b in zip(steps, steps[1:])))

    def test_min_of_one_means_no_shrinking(self):
        self.assertEqual(zoom_steps(1.0), (1.0,))


class TrailingBlankPagesTests(unittest.TestCase):
    def test_counts_trailing_whitespace_pages(self):
        self.assertEqual(trailing_blank_pages(("text", " \n", "")), 2)

    def test_no_blank_pages(self):
        self.assertEqual(trailing_blank_pages(("a", "b")), 0)

    def test_never_removes_every_page(self):
        self.assertEqual(trailing_blank_pages(("", "")), 1)


class KeepTogetherTests(unittest.TestCase):
    HTML = (
        '<div class="job keep-together"><b>Acme Corp</b> Engineer'
        "<ul><li>Built the payments service</li><li>Cut build times in half</li></ul></div>"
        '<div class="job">Not tracked</div>'
    )

    def test_blocks_found_by_class(self):
        blocks = keep_together_blocks(self.HTML, "keep-together")
        self.assertEqual(len(blocks), 1)
        self.assertIn("acme", blocks[0].first)
        self.assertIn("half", blocks[0].last)

    def test_empty_class_finds_no_blocks(self):
        self.assertEqual(keep_together_blocks(self.HTML, ""), ())

    def test_block_on_one_page_is_not_split(self):
        block = keep_together_blocks(self.HTML, "keep-together")[0]
        pages = ("Acme Corp Engineer Built the payments service Cut build times in half",)
        self.assertEqual(split_blocks(pages, (block,)), ())

    def test_block_across_pages_is_split(self):
        block = keep_together_blocks(self.HTML, "keep-together")[0]
        pages = ("Acme Corp Engineer Built the payments service", "Cut build times in half")
        self.assertEqual(split_blocks(pages, (block,)), (block,))

    def test_repeated_block_text_is_matched_after_the_block_start(self):
        # Regression: two blocks ending in the same words; the end snippet of the
        # second block also occurs on page 1, which once produced a false split.
        html = ('<div class="keep-together">Alpha role did the same work here</div>'
                '<div class="keep-together">Beta role did the same work here</div>')
        blocks = keep_together_blocks(html, "keep-together")
        pages = ("Alpha role did the same work here", "Beta role did the same work here")
        self.assertEqual(split_blocks(pages, blocks), ())

    def test_block_not_found_is_not_reported(self):
        block = KeepBlock(first="zzz", last="yyy", label="zzz")
        self.assertEqual(split_blocks(("abc",), (block,)), ())


class OutputPlanTests(unittest.TestCase):
    def test_merged_layout_is_one_file_in_configured_order(self):
        plan = output_plan("{prefix}_{company}_{role}", "Rivera", "Acme Corp", "Staff Eng",
                           "merged", ("cover_letter", "resume"), has_cover=True)
        self.assertEqual(plan, (OutputFile("Rivera_AcmeCorp_StaffEng.pdf", ("cover_letter", "resume")),))

    def test_separate_layout_is_two_files(self):
        plan = output_plan("{prefix}_{company}_{role}", "Rivera", "Acme", "Eng",
                           "separate", ("cover_letter", "resume"), has_cover=True)
        self.assertEqual(plan, (
            OutputFile("Rivera_Acme_Eng_cover_letter.pdf", ("cover_letter",)),
            OutputFile("Rivera_Acme_Eng_resume.pdf", ("resume",)),
        ))

    def test_without_cover_letter_is_resume_only(self):
        plan = output_plan("{prefix}_{company}_{role}", "Rivera", "Acme", "Eng",
                           "merged", ("cover_letter", "resume"), has_cover=False)
        self.assertEqual(plan, (OutputFile("Rivera_Acme_Eng.pdf", ("resume",)),))

    def test_resume_first_order_is_respected(self):
        plan = output_plan("{company}", "R", "Acme", "Eng", "merged", ("resume", "cover_letter"), True)
        self.assertEqual(plan[0].parts, ("resume", "cover_letter"))


if __name__ == "__main__":
    unittest.main()
