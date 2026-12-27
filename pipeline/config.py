"""Load and check the source manifest and profile definitions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMATS = {"adblock", "hosts", "domains", "wildcard"}
# Licences accepted for redistribution inside a GPL-3.0 list.
ACCEPTED_LICENCES = {"GPL-3.0", "MIT", "CC-BY-4.0", "CC-BY-SA-4.0"}


class ConfigError(Exception):
    pass


def load(root=ROOT):
    root = Path(root)
    sources = {s["id"]: s for s in json.loads((root / "config/sources.json").read_text())["sources"]}
    profiles = {p["id"]: p for p in json.loads((root / "config/profiles.json").read_text())["profiles"]}
    check(sources, profiles, root)
    return sources, profiles


def check(sources, profiles, root):
    for sid, s in sources.items():
        for key in ("name", "url", "format", "role", "licence", "licence_url", "homepage", "min_rules"):
            if s.get(key) in (None, ""):
                raise ConfigError(f"source {sid}: missing {key}")
        if s["format"] not in FORMATS:
            raise ConfigError(f"source {sid}: unknown format {s['format']}")
        if s["licence"] not in ACCEPTED_LICENCES:
            raise ConfigError(f"source {sid}: licence {s['licence']} is not on the accepted list")
    for pid, p in profiles.items():
        for sid in p["sources"]:
            if sid not in sources:
                raise ConfigError(f"profile {pid}: unknown source {sid}")
            if sources[sid]["role"] == "reference":
                raise ConfigError(f"profile {pid}: {sid} is reference-only")
        for name in p.get("allow_files", []) + p.get("block_files", []) + p.get("denied_exception_files", []):
            if not (Path(root) / name).is_file():
                raise ConfigError(f"profile {pid}: missing file {name}")
