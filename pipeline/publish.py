"""Place a validated profile at its public path. Refuses anything that did not pass its gates."""
import hashlib
import json
import os
from pathlib import Path

from .build import body_hash
from .validate import baseline


class PublishError(Exception):
    pass


def body(path):
    return [l for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("!")]


def publish(dist, profile, target, first_migration=False, env=os.environ):
    if env.get("V2_PUBLISH_ENABLED") != "true":
        raise PublishError("publication is switched off (V2_PUBLISH_ENABLED is not 'true')")
    dist, target = Path(dist), Path(target)
    report = json.loads((dist / "validation.json").read_text())
    stats = json.loads((dist / "build-stats.json").read_text())["profiles"][profile]
    if not report.get(profile, {}).get("passed"):
        raise PublishError(f"{profile} did not pass validation")
    data = (dist / f"{profile}.txt").read_bytes()
    if hashlib.sha256(data).hexdigest() != stats["sha256"]:
        raise PublishError("list does not match the checksum recorded at build time")
    current = baseline(target)
    if current and current["profile"] != profile and not first_migration:
        raise PublishError(f"{target.name} is not a V2 {profile} list; the first migration needs --first-migration")
    if current and current["profile"] == profile and body_hash(body(target)) == stats["body_sha256"]:
        return False  # same rules: no write, so no commit
    tmp = target.with_name(f".{target.name}.tmp")
    with tmp.open("wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(target)
    return True
