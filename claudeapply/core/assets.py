"""Local files a document references (images, fonts, CSS), resolved against me/ (ClaudeApply ADR-0001).

Drafts are copied from resumes/ to drafts/, so file-relative paths would break; paths relative to me/
survive the copy. The shell injects a <base href> pointing at me/ and fails if a referenced file is missing.
"""

import re
from html import escape
from html.parser import HTMLParser

_CSS_URL = re.compile(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^)\"']*?))\s*\)", re.I)
_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


class _ReferenceCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self._in_style = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "style":
            self._in_style = True
        if attrs.get("src"):
            self.refs.append(attrs["src"])
        if tag == "link" and attrs.get("href"):
            self.refs.append(attrs["href"])
        if attrs.get("style"):
            self.refs += _css_urls(attrs["style"])

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False

    def handle_data(self, data):
        if self._in_style:
            self.refs += _css_urls(data)


def _css_urls(css):
    return [next(g for g in m.groups() if g is not None) for m in _CSS_URL.finditer(css)]


def local_references(markup: str) -> tuple:
    """Relative file references (src, link href, CSS url()) in document order, without query or fragment."""
    collector = _ReferenceCollector()
    collector.feed(markup)
    collector.close()
    found = []
    for ref in collector.refs:
        path = re.split(r"[?#]", ref.strip(), maxsplit=1)[0]
        if path and not path.startswith(("/", "\\")) and not _SCHEME.match(path) and path not in found:
            found.append(path)
    return tuple(found)


def with_base_href(markup: str, href: str) -> str:
    """Make relative references resolve against href (a directory URL ending in /)."""
    base = f'<base href="{escape(href, quote=True)}">'
    match = re.search(r"<head\b[^>]*>", markup, re.I)
    if not match:
        return base + markup
    return markup[: match.end()] + base + markup[match.end():]
