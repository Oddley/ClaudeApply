"""Pure text helpers: HTML to plain text, match keys, filename slugs."""

import html as _html
import re
from html.parser import HTMLParser

_BLOCK_TAGS = frozenset({
    "p", "div", "li", "ul", "ol", "br", "h1", "h2", "h3", "h4", "h5", "h6",
    "tr", "table", "section", "article", "header", "footer", "hr", "blockquote",
})
_SKIP_TAGS = frozenset({"style", "script", "head", "title"})


class _TextCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP_TAGS:
            self._skip_depth += 1
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_startendtag(self, tag, attrs):
        if tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in _SKIP_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip_depth:
            self.parts.append(data)


def html_to_text(markup: str) -> str:
    """Visible text of an HTML fragment or document, one line per block element."""
    collector = _TextCollector()
    collector.feed(markup)
    collector.close()
    raw = "".join(collector.parts)
    lines = (re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in raw.split("\n"))
    return "\n".join(line for line in lines if line)


def unescape_then_text(escaped_markup: str) -> str:
    """For APIs (e.g. Greenhouse) that return HTML-entity-escaped HTML."""
    return html_to_text(_html.unescape(escaped_markup))


def match_key(text: str) -> str:
    """Lowercase alphanumerics only. PDF text extraction mangles spacing and
    punctuation, so comparisons against it ignore both."""
    return "".join(ch for ch in text.lower() if ch.isalnum())


def slug(text: str) -> str:
    """Filename-safe CamelCase-ish token: 'Acme Corp, Inc.' -> 'AcmeCorpInc'."""
    kept = "".join(ch for ch in text if ch.isalnum())
    return kept or "Unknown"
