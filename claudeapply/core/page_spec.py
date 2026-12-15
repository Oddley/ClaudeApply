"""Turn page settings into what each renderer needs (ClaudeApply ADR-0005)."""


def expand_margin(margin: str) -> tuple:
    """CSS margin shorthand -> (top, right, bottom, left)."""
    v = margin.split()
    if len(v) == 1:
        return (v[0],) * 4
    if len(v) == 2:
        return (v[0], v[1], v[0], v[1])
    if len(v) == 3:
        return (v[0], v[1], v[2], v[1])
    return tuple(v[:4])


def chromium_css(page_size: str, margin: str, zoom: float, keep_class: str) -> str:
    rules = [f"@page {{ size: {page_size}; margin: {margin}; }}", f"html {{ zoom: {zoom}; }}"]
    if keep_class:
        rules.append(f".{keep_class} {{ break-inside: avoid; page-break-inside: avoid; }}")
    return "\n".join(rules)


def wkhtml_args(page_size: str, margin: str, zoom: float) -> tuple:
    top, right, bottom, left = expand_margin(margin)
    return ("--page-size", page_size, "-T", top, "-R", right, "-B", bottom, "-L", left, "--zoom", str(zoom))


def wkhtml_css(keep_class: str) -> str:
    return f".{keep_class} {{ page-break-inside: avoid; }}" if keep_class else ""


def inject_css(markup: str, css: str) -> str:
    block = f"<style>\n{css}\n</style>"
    index = markup.lower().find("</head>")
    if index < 0:
        return block + markup
    return markup[:index] + block + markup[index:]
