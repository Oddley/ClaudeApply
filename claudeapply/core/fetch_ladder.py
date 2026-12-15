"""Choose how to fetch a JD and learn per host what works (ClaudeApply ADR-0004).

The registry is an immutable mapping of host -> HostRecord. Every update
returns a new registry; the shell owns reading and writing the file.
"""

from dataclasses import dataclass, replace
from types import MappingProxyType

from claudeapply.core.config import FETCH_METHODS


@dataclass(frozen=True)
class HostRecord:
    works: str
    failed: tuple
    updated: str


_NO_RECORD = HostRecord(works="", failed=(), updated="")
EMPTY_REGISTRY = MappingProxyType({})


def plan_ladder(registry, host: str, allowed, has_api: bool) -> tuple:
    usable = tuple(m for m in FETCH_METHODS if m in allowed and (has_api or m != "api"))
    record = registry.get(host, _NO_RECORD)
    fresh = tuple(m for m in usable if m not in record.failed) or usable
    first = tuple(m for m in fresh if m == record.works)
    return first + tuple(m for m in fresh if m != record.works)


def record_outcome(registry, host: str, method: str, ok: bool, date: str):
    record = registry.get(host, _NO_RECORD)
    others = tuple(m for m in record.failed if m != method)
    if ok:
        updated = HostRecord(works=method, failed=others, updated=date)
    else:
        updated = replace(record, works="" if record.works == method else record.works,
                          failed=others + (method,), updated=date)
    return MappingProxyType({**registry, host: updated})


def parse_registry(raw) -> MappingProxyType:
    """Harden the JSON file's contents; drop anything malformed rather than fail,
    since the registry is only a cache of past outcomes."""
    entries = {}
    for host, value in (raw.items() if isinstance(raw, dict) else ()):
        if not isinstance(value, dict):
            continue
        works = value.get("works", "")
        failed = value.get("failed", [])
        entries[host] = HostRecord(
            works=works if works in FETCH_METHODS else "",
            failed=tuple(m for m in failed if m in FETCH_METHODS) if isinstance(failed, list) else (),
            updated=str(value.get("updated", "")),
        )
    return MappingProxyType(entries)


def registry_to_raw(registry) -> dict:
    return {host: {"works": r.works, "failed": list(r.failed), "updated": r.updated}
            for host, r in sorted(registry.items())}
