"""Locate the user's me/ folder and load its files (ClaudeApply ADR-0001)."""

import json
import os
import sys
import tomllib
from pathlib import Path

from claudeapply.core.config import ConfigError, parse_config
from claudeapply.core.fetch_ladder import parse_registry, registry_to_raw

REPO_ROOT = Path(__file__).resolve().parents[2]


def me_dir() -> Path:
    return Path(os.environ.get("CLAUDEAPPLY_HOME", REPO_ROOT / "me")).resolve()


def drafts_dir() -> Path:
    path = me_dir() / "drafts"
    path.mkdir(parents=True, exist_ok=True)
    return path


def output_dir() -> Path:
    path = me_dir() / "output"
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_config_raw(me: Path) -> dict:
    with open(me / "config.toml", "rb") as fh:
        return tomllib.load(fh)


def load_config():
    """Parsed config, or exit with a plain-language error."""
    me = me_dir()
    try:
        return parse_config(read_config_raw(me))
    except FileNotFoundError:
        fail(f"No config found at {me / 'config.toml'}. Run the setup skill first.")
    except (tomllib.TOMLDecodeError, ConfigError) as err:
        fail(f"me/config.toml: {err}")


def read_sample_name() -> str:
    """[user] name from the repo's format-reference sample, or "" if the sample is absent or unreadable."""
    try:
        with open(REPO_ROOT / "examples" / "sample" / "config.toml", "rb") as fh:
            name = tomllib.load(fh).get("user", {}).get("name", "")
    except (OSError, ValueError):
        return ""
    return name if isinstance(name, str) else ""


def load_registry():
    path = me_dir() / "ats_registry.json"
    try:
        return parse_registry(json.loads(path.read_text(encoding="utf-8")))
    except (FileNotFoundError, ValueError):
        return parse_registry({})


def save_registry(registry) -> None:
    path = me_dir() / "ats_registry.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(registry_to_raw(registry), indent=2) + "\n", encoding="utf-8")


def fail(message: str, code: int = 1):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(code)
