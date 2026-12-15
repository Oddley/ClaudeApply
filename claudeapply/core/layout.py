"""Page-fit, keep-together, and output-file decisions for rendered documents."""

from dataclasses import dataclass
from html.parser import HTMLParser

from claudeapply.core.text import match_key, slug

ZOOM_STEP = 0.03
_SNIPPET_WORDS = 5


def zoom_steps(min_zoom: float, step: float = ZOOM_STEP) -> tuple:
    """Zoom factors to try, largest first. Fitting stops at the first one that
    meets the page limit, so the document shrinks no more than it must."""
    steps = []
    zoom = 1.0
    while zoom > min_zoom + 1e-9:
        steps.append(round(zoom, 4))
        zoom -= step
    steps.append(round(min_zoom, 4))
    return tuple(steps)


def trailing_blank_pages(page_texts) -> int:
    """How many empty pages to drop from the end. Always keeps one page."""
    count = 0
    for text in reversed(page_texts[1:]):
        if text.strip():
            break
        count += 1
    return count


@dataclass(frozen=True)
class KeepBlock:
    first: str
    last: str
    label: str


class _BlockCollector(HTMLParser):
    """Collects the text of each element carrying the keep-together class."""

    def __init__(self, css_class):
        super().__init__(convert_charrefs=True)
        self.css_class = css_class
        self.blocks = []
        self._stack = []  # per open element: index into blocks, or None

    def handle_starttag(self, tag, attrs):
        classes = (dict(attrs).get("class") or "").split()
        if self.css_class in classes:
            self.blocks.append([])
            self._stack.append(len(self.blocks) - 1)
        else:
            self._stack.append(None)

    def handle_endtag(self, tag):
        if self._stack:
            self._stack.pop()

    def handle_data(self, data):
        for index in {i for i in self._stack if i is not None}:
            self.blocks[index].append(data)


def keep_together_blocks(markup: str, css_class: str) -> tuple:
    if not css_class:
        return ()
    collector = _BlockCollector(css_class)
    collector.feed(markup)
    collector.close()
    return tuple(_block(" ".join(parts)) for parts in collector.blocks if " ".join(parts).split())


def _block(text):
    words = text.split()
    return KeepBlock(
        first=match_key(" ".join(words[:_SNIPPET_WORDS])),
        last=match_key(" ".join(words[-_SNIPPET_WORDS:])),
        label=" ".join(words[:8]),
    )


def split_blocks(page_texts, blocks) -> tuple:
    """Blocks whose start and end land on different pages. A block whose text
    can't be located (extraction quirks) is not reported."""
    keys = [match_key(t) for t in page_texts]
    return tuple(b for b in blocks if _is_split(keys, b))


def _is_split(page_keys, block):
    """The end is searched for only after the block's start, so text repeated
    in an earlier block can't be mistaken for this block's end."""
    if not block.first or not block.last:
        return False
    for page, key in enumerate(page_keys):
        at = key.find(block.first)
        if at < 0:
            continue
        if block.last in key[at:]:
            return False
        return any(block.last in later for later in page_keys[page + 1:])
    return False


@dataclass(frozen=True)
class OutputFile:
    name: str
    parts: tuple


def output_plan(pattern, prefix, company, role, layout, merged_order, has_cover) -> tuple:
    base = pattern.format(prefix=slug(prefix), company=slug(company), role=slug(role))
    parts = tuple(p for p in merged_order if has_cover or p != "cover_letter")
    if layout == "separate" and len(parts) > 1:
        return tuple(OutputFile(f"{base}_{p}.pdf", (p,)) for p in parts)
    return (OutputFile(f"{base}.pdf", parts),)
