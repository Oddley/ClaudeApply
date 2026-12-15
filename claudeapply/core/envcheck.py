"""Judge whether this machine is ready to run ClaudeApply. The shell gathers facts."""

from dataclasses import dataclass

MIN_PYTHON = (3, 11)


@dataclass(frozen=True)
class EnvFacts:
    python_version: tuple
    has_pypdf: bool
    renderer: str
    me_exists: bool
    config_error: str


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str
    fix: str


def assess(f: EnvFacts) -> tuple:
    py = ".".join(map(str, f.python_version))
    need = ".".join(map(str, MIN_PYTHON))
    return (
        Check("python", f.python_version >= MIN_PYTHON, py, f"Install Python {need} or newer."),
        Check("pypdf", f.has_pypdf, "installed" if f.has_pypdf else "missing",
              "Run: python -m pip install -r requirements.txt"),
        Check("renderer", bool(f.renderer), f.renderer or "none found",
              "Install Chrome, Edge, or Chromium (or wkhtmltopdf), or set [render] browser in me/config.toml."),
        Check("me folder", f.me_exists, "found" if f.me_exists else "missing",
              "Run the setup skill to create your me/ folder."),
        Check("config", f.me_exists and not f.config_error, f.config_error or "valid",
              f"Fix me/config.toml: {f.config_error}" if f.config_error else "Run the setup skill."),
    )
