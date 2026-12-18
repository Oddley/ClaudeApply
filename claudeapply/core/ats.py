"""Applicant-tracking-system knowledge: recognize a posting URL, build its public
API URL, and parse the response into a JobPosting.

The parse_* functions are the parse-and-harden step for fetched data
(PUG ADR-0006). They are pure, so they live in Core and are unit-tested;
the shell does the HTTP. Unparseable input yields an empty tuple, never an exception.

Adding an ATS: one _Ats entry (pattern, api_url builder, parser) plus tests
(ClaudeApply ADR-0004).
"""

import json
import re
from dataclasses import dataclass, replace
from urllib.parse import parse_qs, urlsplit

from claudeapply.core.text import html_to_text, unescape_then_text


@dataclass(frozen=True)
class JobPosting:
    title: str
    company: str
    location: str
    text: str


@dataclass(frozen=True)
class AtsMatch:
    ats: str
    api_url: str
    company: str
    job_id: str


@dataclass(frozen=True)
class _Ats:
    name: str
    match: object  # (host, path, query) -> (company, job_id, api_host) or None
    api_url: object  # (company, job_id, api_host) -> str
    parse: object  # (data, AtsMatch) -> tuple of JobPosting


def _greenhouse_match(host, path, query):
    if not host.endswith("greenhouse.io"):
        # A company's own domain embedding Greenhouse: the job id is in the URL, the board token is not.
        job_id = query.get("gh_jid", [""])[0]
        return ("", job_id, "") if job_id.isdigit() else None
    if "/embed/" in path:
        company, token = query.get("for", [""])[0], query.get("token", [""])[0]
        return (company, token, "") if company and token else None
    m = re.match(r"^/([^/]+)/jobs/(\d+)", path)
    return (m.group(1), m.group(2), "") if m else None


def _greenhouse_parse(data, match):
    return _posting(data.get("title"), _name(data.get("company_name")) or match.company,
                    _name(data.get("location")), unescape_then_text(_str(data.get("content"))))


def _lever_match(host, path, query):
    if host not in ("jobs.lever.co", "jobs.eu.lever.co"):
        return None
    m = re.match(r"^/([^/]+)/([^/?#]+)", path)
    api_host = "api.eu.lever.co" if host == "jobs.eu.lever.co" else "api.lever.co"
    return (m.group(1), m.group(2), api_host) if m else None


def _lever_parse(data, match):
    sections = [_str(data.get("descriptionPlain"))]
    for item in _dicts(data.get("lists")):
        sections += [_str(item.get("text")), html_to_text(_str(item.get("content")))]
    sections.append(_str(data.get("additionalPlain")))
    return _posting(data.get("text"), match.company, _name(_dict(data.get("categories")).get("location")),
                    "\n".join(s.strip() for s in sections if s.strip()))


def _ashby_match(host, path, query):
    if host != "jobs.ashbyhq.com":
        return None
    m = re.match(r"^/([^/]+)/([^/?#]+)", path)
    return (m.group(1), m.group(2), "") if m else None


def _ashby_parse(data, match):
    job = next((j for j in _dicts(data.get("jobs")) if j.get("id") == match.job_id), {})
    text = _str(job.get("descriptionPlain")) or html_to_text(_str(job.get("descriptionHtml")))
    return _posting(job.get("title"), match.company, _name(job.get("location")), text)


def _smartrecruiters_match(host, path, query):
    if host != "jobs.smartrecruiters.com":
        return None
    m = re.match(r"^/([^/]+)/(\d+)", path)
    return (m.group(1), m.group(2), "") if m else None


def _smartrecruiters_parse(data, match):
    loc = _dict(data.get("location"))
    place = ", ".join(p for p in (_name(loc.get("city")), _name(loc.get("country")).upper()) if p)
    sections = _dict(_dict(data.get("jobAd")).get("sections")).values()
    text = "\n".join(html_to_text(_str(s.get("text"))) for s in sections if isinstance(s, dict) and s.get("text"))
    return _posting(data.get("name"), _name(data.get("company")) or match.company,
                    "Remote" if loc.get("remote") and not place else place, text)


_REGISTRY = (
    _Ats("greenhouse", _greenhouse_match,
         lambda c, j, h: f"https://boards-api.greenhouse.io/v1/boards/{c}/jobs/{j}", _greenhouse_parse),
    _Ats("lever", _lever_match, lambda c, j, h: f"https://{h}/v0/postings/{c}/{j}", _lever_parse),
    _Ats("ashby", _ashby_match,
         lambda c, j, h: f"https://api.ashbyhq.com/posting-api/job-board/{c}", _ashby_parse),
    _Ats("smartrecruiters", _smartrecruiters_match,
         lambda c, j, h: f"https://api.smartrecruiters.com/v1/companies/{c}/postings/{j}", _smartrecruiters_parse),
)
_BY_NAME = {a.name: a for a in _REGISTRY}


def detect(url: str) -> tuple:
    parts = urlsplit(url)
    host, query = parts.netloc.lower(), parse_qs(parts.query)
    matches = []
    for ats in _REGISTRY:
        found = ats.match(host, parts.path, query)
        if found:
            company, job_id, api_host = found
            api_url = ats.api_url(company, job_id, api_host) if company else ""
            matches.append(AtsMatch(ats.name, api_url, company, job_id))
    return tuple(matches)


_GREENHOUSE_EMBED = re.compile(r"greenhouse\.io/embed/[\w/]*\?(?:[^\"'\s<>]*?[?&;])?for=([\w-]+)", re.I)
_GREENHOUSE_BOARD = re.compile(r"job-boards\.greenhouse\.io/(?!embed\b)([\w-]+)", re.I)


def find_greenhouse_token(markup: str) -> str:
    """Board token from a company page that embeds Greenhouse, or "" if none is referenced."""
    for pattern in (_GREENHOUSE_EMBED, _GREENHOUSE_BOARD):
        found = pattern.search(markup or "")
        if found:
            return found.group(1)
    return ""


def with_greenhouse_board(match: AtsMatch, token: str) -> AtsMatch:
    """Complete a company-domain Greenhouse match once its board token is known."""
    return replace(match, company=token, api_url=_BY_NAME["greenhouse"].api_url(token, match.job_id, ""))


def parse_api_payload(match: AtsMatch, body: str) -> tuple:
    data = _json(body)
    if not isinstance(data, dict):
        return ()
    return _BY_NAME[match.ats].parse(data, match)


def parse_jsonld_posting(markup: str) -> tuple:
    """schema.org JobPosting from a page's JSON-LD script blocks."""
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', markup, re.S | re.I):
        for node in _nodes(_json(block)):
            if _is_jobposting(node):
                return _posting(node.get("title"), _name(node.get("hiringOrganization")),
                                _jsonld_location(node), html_to_text(_str(node.get("description"))))
    return ()


def _json(body):
    try:
        return json.loads(body)
    except (ValueError, TypeError):
        return None


def _nodes(data):
    if isinstance(data, list):
        for item in data:
            yield from _nodes(item)
    elif isinstance(data, dict):
        yield data
        yield from _nodes(data.get("@graph", []))


def _is_jobposting(node):
    kind = node.get("@type")
    return kind == "JobPosting" or (isinstance(kind, list) and "JobPosting" in kind)


def _jsonld_location(node):
    if node.get("jobLocationType") == "TELECOMMUTE":
        return "Remote"
    places = node.get("jobLocation") or []
    places = places if isinstance(places, list) else [places]
    names = []
    for place in places:
        addr = place.get("address") if isinstance(place, dict) else place
        if isinstance(addr, dict):
            parts = (addr.get("addressLocality"), addr.get("addressRegion"), addr.get("addressCountry"))
            names.append(", ".join(p for p in map(_name, parts) if p))
        else:
            names.append(_name(addr))
    return "; ".join(n for n in names if n)


def _str(value):
    return value if isinstance(value, str) else ""


def _dict(value):
    return value if isinstance(value, dict) else {}


def _dicts(value):
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _name(value):
    """Display text from a field that may be text, a number, an object with a name, or a list of those."""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, dict):
        return _name(value.get("name"))
    if isinstance(value, list):
        return ", ".join(n for n in map(_name, value) if n)
    return ""


def _posting(title, company, location, text):
    if not isinstance(title, str) or not title.strip():
        return ()
    return (JobPosting(title.strip(), str(company or "").strip(), str(location or "").strip(), text.strip()),)
