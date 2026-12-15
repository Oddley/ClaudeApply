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
from dataclasses import dataclass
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
        return None
    if "/embed/" in path:
        company, token = query.get("for", [""])[0], query.get("token", [""])[0]
        return (company, token, "") if company and token else None
    m = re.match(r"^/([^/]+)/jobs/(\d+)", path)
    return (m.group(1), m.group(2), "") if m else None


def _greenhouse_parse(data, match):
    return _posting(data.get("title"), data.get("company_name") or match.company,
                    (data.get("location") or {}).get("name", ""), unescape_then_text(data.get("content", "")))


def _lever_match(host, path, query):
    if host not in ("jobs.lever.co", "jobs.eu.lever.co"):
        return None
    m = re.match(r"^/([^/]+)/([^/?#]+)", path)
    api_host = "api.eu.lever.co" if host == "jobs.eu.lever.co" else "api.lever.co"
    return (m.group(1), m.group(2), api_host) if m else None


def _lever_parse(data, match):
    sections = [data.get("descriptionPlain", "")]
    for item in data.get("lists", []):
        sections += [item.get("text", ""), html_to_text(item.get("content", ""))]
    sections.append(data.get("additionalPlain", ""))
    return _posting(data.get("text"), match.company, (data.get("categories") or {}).get("location", ""),
                    "\n".join(s.strip() for s in sections if s and s.strip()))


def _ashby_match(host, path, query):
    if host != "jobs.ashbyhq.com":
        return None
    m = re.match(r"^/([^/]+)/([^/?#]+)", path)
    return (m.group(1), m.group(2), "") if m else None


def _ashby_parse(data, match):
    job = next((j for j in data.get("jobs", []) if j.get("id") == match.job_id), {})
    text = job.get("descriptionPlain") or html_to_text(job.get("descriptionHtml", ""))
    return _posting(job.get("title"), match.company, job.get("location", ""), text)


def _smartrecruiters_match(host, path, query):
    if host != "jobs.smartrecruiters.com":
        return None
    m = re.match(r"^/([^/]+)/(\d+)", path)
    return (m.group(1), m.group(2), "") if m else None


def _smartrecruiters_parse(data, match):
    loc = data.get("location") or {}
    place = ", ".join(p for p in (loc.get("city", ""), str(loc.get("country", "")).upper()) if p)
    sections = ((data.get("jobAd") or {}).get("sections") or {}).values()
    text = "\n".join(html_to_text(s.get("text", "")) for s in sections if isinstance(s, dict) and s.get("text"))
    return _posting(data.get("name"), (data.get("company") or {}).get("name") or match.company,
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
            matches.append(AtsMatch(ats.name, ats.api_url(company, job_id, api_host), company, job_id))
    return tuple(matches)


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
                return _posting(node.get("title"), (node.get("hiringOrganization") or {}).get("name", ""),
                                _jsonld_location(node), html_to_text(node.get("description", "")))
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
        addr = (place or {}).get("address") or {}
        if isinstance(addr, dict):
            country = addr.get("addressCountry", "")
            country = country.get("name", "") if isinstance(country, dict) else country
            parts = (addr.get("addressLocality", ""), addr.get("addressRegion", ""), country)
            names.append(", ".join(p for p in parts if p))
    return "; ".join(n for n in names if n)


def _posting(title, company, location, text):
    if not isinstance(title, str) or not title.strip():
        return ()
    return (JobPosting(title.strip(), str(company or "").strip(), str(location or "").strip(), text.strip()),)
