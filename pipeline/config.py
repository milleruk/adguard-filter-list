"""Load and check the source manifest and profile definitions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMATS = {"adblock", "hosts", "domains", "wildcard"}
# Licences accepted for redistribution inside a GPL-3.0 list.
ACCEPTED_LICENCES = {"GPL-3.0", "MIT", "CC-BY-4.0", "CC-BY-SA-4.0", "Unlicense"}


class ConfigError(Exception):
    pass


def load(root=ROOT):
    root = Path(root)
    sources = {s["id"]: s for s in json.loads((root / "config/sources.json").read_text())["sources"]}
    profiles = {p["id"]: p for p in json.loads((root / "config/profiles.json").read_text())["profiles"]}
    for p in profiles.values():
        p.setdefault("includes", [])
        for child in p["includes"]:
            if child not in profiles or profiles[child].get("includes"):
                raise ConfigError(f"profile {p['id']}: cannot include {child}")
        if p["includes"]:
            p["sources"] = [s for c in p["includes"] for s in profiles[c]["sources"]]
        if p.get("subtract") and p["subtract"] not in profiles:
            raise ConfigError(f"profile {p['id']}: cannot subtract {p['subtract']}")
    check(sources, profiles, root)
    return sources, profiles


def site(root=ROOT):
    return json.loads((Path(root) / "config/site.json").read_text())


def build_order(profiles):
    """Profiles that others depend on come first."""
    first = {p["subtract"] for p in profiles.values() if p.get("subtract")}
    return sorted(profiles.values(), key=lambda p: (bool(p.get("includes")), p["id"] not in first, list(profiles).index(p["id"])))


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
