"""Parse-and-harden for me/config.toml (PUG ADR-0006, ClaudeApply ADR-0002).

The shell loads TOML into a plain dict and calls parse_config once. Everything
downstream receives these frozen types and may assume they are valid. Defaults
here must match the documented defaults in docs/config-reference.toml.
"""

from dataclasses import dataclass
from string import Formatter

from claudeapply.core.writing_defaults import DEFAULT_PHRASES, DEFAULT_WORDS

UNLIMITED_PAGES = 1_000_000
LAYOUTS = ("merged", "separate")
DOC_KINDS = ("cover_letter", "resume")
FETCH_METHODS = ("api", "jsonld", "browser", "paste")
FILENAME_PLACEHOLDERS = ("prefix", "company", "role")


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Flag:
    term: str
    hint: str


@dataclass(frozen=True)
class WritingRules:
    forbid_em_dash: bool
    words: tuple
    phrases: tuple
    distinct_closers: bool


@dataclass(frozen=True)
class UserSettings:
    name: str
    file_prefix: str


@dataclass(frozen=True)
class Variant:
    name: str
    file: str
    use_when: str


@dataclass(frozen=True)
class ResumeSettings:
    variants: tuple
    max_pages: int
    margin: str
    theme: str


@dataclass(frozen=True)
class CoverLetterSettings:
    required: bool
    max_pages: int
    margin: str
    theme: str
    template: str


@dataclass(frozen=True)
class OutputSettings:
    layout: str
    merged_order: tuple
    filename: str


@dataclass(frozen=True)
class RenderSettings:
    page_size: str
    min_zoom: float
    browser: str
    keep_together_class: str


@dataclass(frozen=True)
class FetchSettings:
    allow: tuple


@dataclass(frozen=True)
class Config:
    user: UserSettings
    resume: ResumeSettings
    cover_letter: CoverLetterSettings
    output: OutputSettings
    render: RenderSettings
    fetch: FetchSettings
    writing: WritingRules


def parse_config(raw: dict) -> Config:
    return Config(
        user=_user(_table(raw, "user")),
        resume=_resume(_table(raw, "resume")),
        cover_letter=_cover_letter(_table(raw, "cover_letter")),
        output=_output(_table(raw, "output")),
        render=_render(_table(raw, "render")),
        fetch=_fetch(_table(raw, "fetch")),
        writing=_writing(_table(raw, "writing")),
    )


def _table(raw, key):
    value = raw.get(key, {})
    if not isinstance(value, dict):
        raise ConfigError(f"[{key}] must be a table")
    return value


def _str(table, key, section, default=None):
    value = table.get(key, default)
    if not isinstance(value, str) or (default is None and not value.strip()):
        raise ConfigError(f"{section}.{key} is required and must be text")
    return value


def _bool(table, key, section, default):
    value = table.get(key, default)
    if not isinstance(value, bool):
        raise ConfigError(f"{section}.{key} must be true or false")
    return value


def _pages(table, key, section, default):
    value = table.get(key, default)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ConfigError(f"{section}.{key} must be a whole number (0 = no limit)")
    return value or UNLIMITED_PAGES


def _choice(value, allowed, name):
    if value not in allowed:
        raise ConfigError(f"{name} must be one of {', '.join(allowed)}; got {value!r}")
    return value


def _user(t):
    name = _str(t, "name", "user")
    return UserSettings(name=name, file_prefix=_str(t, "file_prefix", "user", name.split()[-1]))


def _resume(t):
    variants = t.get("variants", [])
    if not isinstance(variants, list) or not variants:
        raise ConfigError("resume.variants needs at least one [[resume.variants]] entry")
    return ResumeSettings(
        variants=tuple(_variant(v, i) for i, v in enumerate(variants)),
        max_pages=_pages(t, "max_pages", "resume", 1),
        margin=_str(t, "margin", "resume", "0.6in 0.7in"),
        theme=_str(t, "theme", "resume", "theme/resume.css"),
    )


def _variant(v, index):
    if not isinstance(v, dict):
        raise ConfigError(f"resume.variants[{index}] must be a table")
    section = f"resume.variants[{index}]"
    return Variant(name=_str(v, "name", section), file=_str(v, "file", section),
                   use_when=_str(v, "use_when", section, ""))


def _cover_letter(t):
    return CoverLetterSettings(
        required=_bool(t, "required", "cover_letter", True),
        max_pages=_pages(t, "max_pages", "cover_letter", 1),
        margin=_str(t, "margin", "cover_letter", "0.85in"),
        theme=_str(t, "theme", "cover_letter", "theme/cover_letter.css"),
        template=_str(t, "template", "cover_letter", "templates/cover_letter.html"),
    )


def _output(t):
    order = t.get("merged_order", list(DOC_KINDS))
    if not isinstance(order, list) or sorted(order) != sorted(DOC_KINDS):
        raise ConfigError('output.merged_order must list "cover_letter" and "resume" once each')
    return OutputSettings(
        layout=_choice(t.get("layout", "merged"), LAYOUTS, "output.layout"),
        merged_order=tuple(order),
        filename=_filename(_str(t, "filename", "output", "{prefix}_{company}_{role}")),
    )


def _filename(pattern):
    allowed = ", ".join("{" + p + "}" for p in FILENAME_PLACEHOLDERS)
    try:
        fields = [field for _, field, _, _ in Formatter().parse(pattern) if field is not None]
    except ValueError as err:
        raise ConfigError(f"output.filename has unbalanced braces ({err}); placeholders are {allowed}") from err
    for field in fields:
        if field not in FILENAME_PLACEHOLDERS:
            raise ConfigError(f"output.filename uses unknown placeholder {{{field}}}; placeholders are {allowed}")
    return pattern


def _render(t):
    min_zoom = t.get("min_zoom", 0.85)
    if not isinstance(min_zoom, (int, float)) or isinstance(min_zoom, bool) or not 0 < min_zoom <= 1:
        raise ConfigError("render.min_zoom must be a number above 0 and at most 1")
    keep = t.get("keep_together", {})
    if not isinstance(keep, dict):
        raise ConfigError("[render.keep_together] must be a table")
    keep_class = _str(keep, "class", "render.keep_together", "keep-together")
    return RenderSettings(
        page_size=_str(t, "page_size", "render", "Letter"),
        min_zoom=float(min_zoom),
        browser=_str(t, "browser", "render", ""),
        keep_together_class=keep_class if _bool(keep, "enabled", "render.keep_together", True) else "",
    )


def _fetch(t):
    allow = t.get("allow", list(FETCH_METHODS))
    if not isinstance(allow, list):
        raise ConfigError("fetch.allow must be a list")
    for method in allow:
        _choice(method, FETCH_METHODS, "each fetch.allow entry")
    return FetchSettings(allow=tuple(m for m in FETCH_METHODS if m in allow))


def _writing(t):
    use_defaults = _bool(t, "use_default_flags", "writing", True)
    allow = t.get("allow", [])
    if not isinstance(allow, list) or not all(isinstance(w, str) for w in allow):
        raise ConfigError("writing.allow must be a list of text, e.g. [\"excited\"]")
    allowed = {w.lower() for w in allow}
    words = _flags(DEFAULT_WORDS if use_defaults else (), t.get("extra_words", []), allowed, "extra_words")
    phrases = _flags(DEFAULT_PHRASES if use_defaults else (), t.get("extra_phrases", []), allowed, "extra_phrases")
    return WritingRules(
        forbid_em_dash=_bool(t, "forbid_em_dash", "writing", True),
        words=words,
        phrases=phrases,
        distinct_closers=_bool(t, "distinct_closers", "writing", True),
    )


def _flags(defaults, extras, allowed, key):
    if not isinstance(extras, list):
        raise ConfigError(f"writing.{key} must be a list")
    flags = [Flag(term, hint) for term, hint in defaults]
    for entry in extras:
        if isinstance(entry, str):
            flags.append(Flag(entry, ""))
        elif isinstance(entry, dict) and isinstance(entry.get("term"), str):
            flags.append(Flag(entry["term"], str(entry.get("hint", ""))))
        else:
            raise ConfigError(f'writing.{key} entries must be text or {{term = "...", hint = "..."}}')
    return tuple(f for f in flags if f.term.lower() not in allowed)


# Every key the parser reads. [location] and [intake] are read by Claude, not the parser, so any keys are fine.
_KNOWN_KEYS = {
    "user": {"name", "file_prefix"},
    "resume": {"max_pages", "margin", "theme", "variants"},
    "cover_letter": {"required", "max_pages", "margin", "theme", "template"},
    "output": {"layout", "merged_order", "filename"},
    "render": {"page_size", "min_zoom", "browser", "keep_together"},
    "fetch": {"allow"},
    "writing": {"use_default_flags", "forbid_em_dash", "distinct_closers", "allow", "extra_words", "extra_phrases"},
}
_FREE_TABLES = frozenset({"location", "intake"})
_VARIANT_KEYS = {"name", "file", "use_when"}
_KEEP_TOGETHER_KEYS = {"enabled", "class"}


def unknown_config_keys(raw: dict) -> tuple:
    """Dotted names of config keys the tool does not read (likely typos), in file order."""
    unknown = []
    for section, value in raw.items():
        if section in _FREE_TABLES:
            continue
        if section not in _KNOWN_KEYS:
            unknown.append(section)
        elif isinstance(value, dict):
            unknown += _unknown_in(section, value)
    return tuple(unknown)


def _unknown_in(section, table):
    found = [f"{section}.{k}" for k in table if k not in _KNOWN_KEYS[section]]
    if section == "resume" and isinstance(table.get("variants"), list):
        for i, variant in enumerate(table["variants"]):
            if isinstance(variant, dict):
                found += [f"resume.variants[{i}].{k}" for k in variant if k not in _VARIANT_KEYS]
    if section == "render" and isinstance(table.get("keep_together"), dict):
        found += [f"render.keep_together.{k}" for k in table["keep_together"] if k not in _KEEP_TOGETHER_KEYS]
    return found
