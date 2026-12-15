"""HTML -> PDF renderers behind one interface (ClaudeApply ADR-0005).

Each renderer exposes `name` and `render(markup, out_pdf, page_size, margin, zoom,
keep_class)`. No base class (PUG ADR-0008); find_renderer picks one.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from claudeapply.core.page_spec import chromium_css, inject_css, wkhtml_args, wkhtml_css

_TIMEOUT_SECONDS = 120

_CHROMIUM_CANDIDATES = {
    "win32": (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    ),
    "darwin": (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    ),
}
_CHROMIUM_ON_PATH = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                     "microsoft-edge", "msedge", "brave-browser")


class ChromiumRenderer:
    def __init__(self, executable: str):
        self.executable = executable
        self.name = f"chromium ({Path(executable).name})"

    def render(self, markup, out_pdf, page_size, margin, zoom, keep_class):
        page = inject_css(markup, chromium_css(page_size, margin, zoom, keep_class))
        with tempfile.TemporaryDirectory(prefix="claudeapply-") as tmp:
            html_path = Path(tmp) / "page.html"
            html_path.write_text(page, encoding="utf-8")
            # A throwaway profile keeps renders away from the user's real browser profile.
            cmd = [self.executable, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                   "--print-to-pdf-no-header", f"--user-data-dir={Path(tmp) / 'profile'}",
                   f"--print-to-pdf={Path(out_pdf).resolve()}", html_path.as_uri()]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=_TIMEOUT_SECONDS)
        _require_output(out_pdf, result, self.name)


class WkhtmlRenderer:
    def __init__(self, executable: str):
        self.executable = executable
        self.name = "wkhtmltopdf"

    def render(self, markup, out_pdf, page_size, margin, zoom, keep_class):
        page = inject_css(markup, wkhtml_css(keep_class))
        with tempfile.TemporaryDirectory(prefix="claudeapply-") as tmp:
            html_path = Path(tmp) / "page.html"
            html_path.write_text(page, encoding="utf-8")
            cmd = [self.executable, "--quiet", "--enable-local-file-access",
                   *wkhtml_args(page_size, margin, zoom), str(html_path), str(Path(out_pdf).resolve())]
            # wkhtmltopdf exits 1 on harmless font/network warnings; judge by the output file instead.
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=_TIMEOUT_SECONDS)
        _require_output(out_pdf, result, self.name)


def _require_output(out_pdf, result, name):
    path = Path(out_pdf)
    if not path.exists() or path.stat().st_size == 0:
        raise RuntimeError(f"{name} produced no PDF. stderr:\n{result.stderr[-800:]}")


def find_renderer(explicit_path: str = ""):
    """Renderer for the configured or first-found executable, or None if nothing is installed."""
    if explicit_path:
        lowered = Path(explicit_path).name.lower()
        return WkhtmlRenderer(explicit_path) if "wkhtmltopdf" in lowered else ChromiumRenderer(explicit_path)
    for candidate in _CHROMIUM_CANDIDATES.get(sys.platform, ()):
        if Path(candidate).exists():
            return ChromiumRenderer(candidate)
    for name in _CHROMIUM_ON_PATH:
        found = shutil.which(name)
        if found:
            return ChromiumRenderer(found)
    wk = shutil.which("wkhtmltopdf") or _first_existing((r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe",))
    return WkhtmlRenderer(wk) if wk else None


def _first_existing(paths):
    return next((p for p in paths if Path(p).exists()), "")
