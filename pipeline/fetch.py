"""Download sources into a candidate set, falling back to the last known good copy."""
import hashlib
import json
import re
import shutil
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import rules

MAX_BYTES = 60 * 1024 * 1024
UA = "milleruk-adguard-filter-list/2 (+https://github.com/milleruk/adguard-filter-list)"
DECLARED = re.compile(r"^[!#]\s*(?:number of )?entries:\s*([\d,]+)\s*$", re.I | re.M)
MODIFIED = re.compile(r"^[!#]\s*last[ -](?:modified|updated):\s*(.+?)\s*$", re.I | re.M)
DATE_FORMATS = ("%d %b %Y %H:%M %Z", "%d %b %Y %H:%M UTC", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z",
                "%Y-%m-%d", "%d %b %Y")


class SourceError(Exception):
    pass


def utcnow():
    return datetime.now(timezone.utc).replace(microsecond=0)


def upstream_date(text):
    found = MODIFIED.search(text[:20000])
    if not found:
        return None
    for fmt in DATE_FORMATS:
        try:
            d = datetime.strptime(found.group(1).replace("Z", "+0000"), fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def download(url, timeout=60, retries=3, allow_http=False):
    if not url.startswith("https://") and not allow_http:
        raise SourceError("refusing a non-HTTPS URL")
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if not r.geturl().startswith("https://") and not allow_http:
                    raise SourceError("redirected to a non-HTTPS URL")
                body = r.read(MAX_BYTES + 1)
                if len(body) > MAX_BYTES:
                    raise SourceError("larger than the size limit")
                # read(n) does not raise on a short body, so compare with the declared length.
                length = r.headers.get("Content-Length")
                if length and not r.headers.get("Content-Encoding") and len(body) != int(length):
                    raise ConnectionError(f"incomplete download: {len(body)} of {length} bytes")
                return body
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (401, 403, 404, 410):
                break
        except SourceError:
            raise
        except Exception as e:  # timeouts, resets, truncated bodies
            last = f"{type(e).__name__}: {e}"
        if attempt + 1 < retries:
            time.sleep(min(2 ** attempt, 8))
    raise SourceError(last)


def parse_source(src, text):
    return rules.parse(text, src["format"], src.get("allow_patterns", False),
                       src.get("allow_exceptions", False), src.get("allow_ips", False))


def inspect(src, body, good=None, now=None):
    """Raise SourceError unless the body is a plausible, complete copy of this list."""
    now = now or utcnow()
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        raise SourceError("not valid UTF-8")
    if re.match(r"\s*(?:<!doctype|<html|<\?xml|\{)", text[:500], re.I):
        raise SourceError("returned a web page or JSON, not a list")
    parsed = parse_source(src, text)
    if parsed.total < src["min_rules"]:
        raise SourceError(f"only {parsed.total} usable rules, expected at least {src['min_rules']}")
    declared = DECLARED.search(text[:20000])
    if declared:
        want = int(declared.group(1).replace(",", ""))
        if parsed.lines < want * 0.98:
            raise SourceError(f"truncated: header declares {want} entries, found {parsed.lines}")
    if parsed.total / max(parsed.lines, 1) < src.get("min_usable_ratio", 0.9):
        raise SourceError(f"only {parsed.total} of {parsed.lines} lines are usable")
    if good and not src.get("accept_rebaseline"):
        change = parsed.total / good["rules"] - 1
        if change < -src.get("max_shrink", 0.25):
            raise SourceError(f"shrank by {-change:.0%} against the last known good copy")
        if change > src.get("max_growth", 0.5):
            raise SourceError(f"grew by {change:.0%} against the last known good copy")
    modified = upstream_date(text)
    if modified and (now - modified).days > src.get("max_age_days", 30):
        raise SourceError(f"upstream has not updated since {modified:%Y-%m-%d}")
    return parsed, modified


def read_meta(folder, sid):
    try:
        meta = json.loads((Path(folder) / f"{sid}.json").read_text())
        body = (Path(folder) / f"{sid}.txt").read_bytes()
        return meta if hashlib.sha256(body).hexdigest() == meta["sha256"] else None
    except (OSError, ValueError, KeyError):
        return None


def fetch_one(src, state, now, allow_http=False, timeout=60, retries=3):
    sid = src["id"]
    good_dir, cand = Path(state) / "good", Path(state) / "candidate"
    good = read_meta(good_dir, sid)
    try:
        body = download(src["url"], timeout, retries, allow_http)
        parsed, modified = inspect(src, body, good, now)
        meta = dict(id=sid, status="fresh", sha256=hashlib.sha256(body).hexdigest(), bytes=len(body),
                    rules=parsed.total, fetched_at=now.isoformat(),
                    upstream_modified=modified.isoformat() if modified else None, error=None)
        # An unchanged body keeps its first-seen time, so identical content builds identically.
        if good and good["sha256"] == meta["sha256"]:
            meta["fetched_at_content"] = good.get("fetched_at_content", good["fetched_at"])
        else:
            meta["fetched_at_content"] = meta["fetched_at"]
        (cand / f"{sid}.txt").write_bytes(body)
    except SourceError as e:
        if not good:
            return dict(id=sid, status="missing", error=str(e))
        age = (now - datetime.fromisoformat(good["fetched_at"])).days
        shutil.copyfile(good_dir / f"{sid}.txt", cand / f"{sid}.txt")
        meta = dict(good, status="last_known_good", error=str(e), age_days=age)
        if age > src.get("max_lkg_days", 14):
            meta["status"] = "expired"
    (cand / f"{sid}.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    return meta


def save_published(state, site):
    """Keep the lists as published, to hold a failing add-on at its last good version."""
    keep = Path(state) / "good" / "lists"
    keep.mkdir(parents=True, exist_ok=True)
    for path in sorted((Path(site) / "filters").glob("*.txt")):
        tmp = keep / f".{path.name}.tmp"
        shutil.copyfile(path, tmp)
        tmp.replace(keep / path.name)


def fetch_all(sources, state, now=None, **kw):
    now = now or utcnow()
    cand = Path(state) / "candidate"
    shutil.rmtree(cand, ignore_errors=True)
    cand.mkdir(parents=True)
    (Path(state) / "good").mkdir(exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        result = list(pool.map(lambda s: fetch_one(s, state, now, **kw), sources.values()))
    health = {m["id"]: m for m in result}
    (cand / "health.json").write_text(json.dumps(health, indent=1, sort_keys=True) + "\n")
    return health


def promote(state):
    """Record the candidate set as last known good. Only called after every gate has passed."""
    good, cand = Path(state) / "good", Path(state) / "candidate"
    for meta_path in sorted(cand.glob("*.json")):
        if meta_path.name == "health.json":
            continue
        meta = json.loads(meta_path.read_text())
        if meta["status"] != "fresh":
            continue
        for suffix in ("txt", "json"):
            tmp = good / f".{meta['id']}.{suffix}.tmp"
            shutil.copyfile(cand / f"{meta['id']}.{suffix}", tmp)
            tmp.replace(good / f"{meta['id']}.{suffix}")
