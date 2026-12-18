"""Golden path (D6): the shipped sample builds a real PDF through the CLI, end to end."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader

from claudeapply.shell.render import find_renderer

REPO = Path(__file__).resolve().parents[2]


@unittest.skipUnless(find_renderer("") is not None, "no PDF renderer installed")
class BuildGoldenPath(unittest.TestCase):
    def test_sample_builds_two_page_merged_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "me"
            shutil.copytree(REPO / "examples" / "sample", home)
            env = {**os.environ, "CLAUDEAPPLY_HOME": str(home)}
            result = subprocess.run(
                [sys.executable, "-m", "claudeapply", "build",
                 "--resume", str(home / "resumes" / "engineer.html"),
                 "--cover", str(home / "drafts" / "Cover_Letter_Example.html"),
                 "--company", "Fakecompany", "--role", "Golden", "--layout", "merged"],
                cwd=REPO, env=env, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}")
            pdfs = list((home / "output").glob("*.pdf"))
            self.assertEqual(len(pdfs), 1, pdfs)
            self.assertEqual(len(PdfReader(str(pdfs[0])).pages), 2)


if __name__ == "__main__":
    unittest.main()
