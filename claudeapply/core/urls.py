"""Canonical job URLs: strip tracking, normalize known boards."""

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_TRACKING_EXACT = frozenset({
    "ref", "referer", "referrer", "trk", "trkinfo", "trackingid", "refid", "src", "source",
    "gh_src", "lever-source", "lever-origin", "lever-source[]", "campaign", "mc_cid", "mc_eid",
    "fbclid", "gclid", "msclkid", "ccuid", "origin", "from", "vjs", "tk", "hl", "iis", "iisn",
    "_hsenc", "_hsmi", "sid", "codes", "ebp", "lipi", "eid", "pid",
})
_TRACKING_PREFIXES = ("utm_",)
_LINKEDIN_VIEW = re.compile(r"/jobs/view/(?:[^/]*-)?(\d+)")


def clean_url(url: str) -> str:
    url = url.strip()
    if "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    host = parts.netloc.lower()
    query = parse_qsl(parts.query, keep_blank_values=True)

    if host.endswith("linkedin.com"):
        job_id = _linkedin_job_id(parts.path, query)
        if job_id:
            return f"https://www.linkedin.com/jobs/view/{job_id}/"
    if host.endswith("indeed.com"):
        query = [(k, v) for k, v in query if k == "jk"]

    kept = [(k, v) for k, v in query if not _is_tracking(k)]
    return urlunsplit((parts.scheme.lower(), host, parts.path, urlencode(kept), _route_fragment(parts.fragment)))


def host_of(url: str) -> str:
    netloc = urlsplit(url if "://" in url else "https://" + url).netloc.lower()
    host = netloc.split(":")[0]
    return host[4:] if host.startswith("www.") else host


def _route_fragment(fragment):
    """Single-page career sites put the job in the fragment (#/jobs/42, #!/jobs/42);
    other fragments are in-page anchors and noise."""
    for prefix in ("/", "!/"):
        if fragment.startswith(prefix) and len(fragment) > len(prefix):
            return fragment
    return ""


def _linkedin_job_id(path, query):
    match = _LINKEDIN_VIEW.search(path)
    if match:
        return match.group(1)
    return dict(query).get("currentJobId", "")


def _is_tracking(key):
    k = key.lower()
    return k in _TRACKING_EXACT or k.startswith(_TRACKING_PREFIXES)
