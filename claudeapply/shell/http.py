"""Plain HTTP GET for the script rungs of the fetch ladder."""

import urllib.error
import urllib.request

_USER_AGENT = "ClaudeApply/0.1 (job description fetcher)"
_TIMEOUT_SECONDS = 20


def get_text(url: str) -> str:
    """Response body as text, or "" on any network, HTTP, or charset failure: a failed
    rung is an expected outcome the ladder records, not an error."""
    request = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=_TIMEOUT_SECONDS) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(charset, errors="replace")
    except (urllib.error.URLError, TimeoutError, ValueError, OSError, LookupError):
        return ""
