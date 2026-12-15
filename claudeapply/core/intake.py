"""The intake file: the single input to production for one application."""

from claudeapply.core.text import slug


def intake_filename(company: str, role: str) -> str:
    return f"intake_{slug(company)}_{slug(role)}.md"


def intake_markdown(posting, url: str, fetched_via: str, date: str, layout: str) -> str:
    return f"""# {posting.company}: {posting.title}

- URL: {url}
- Location: {posting.location or "(not stated)"}
- Fetched via: {fetched_via}
- Intake date: {date}
- Resume variant: (choose)
- Layout: {layout}

## Gap analysis

## Q&A

## Cover letter angles

## Job description

{posting.text}
"""
