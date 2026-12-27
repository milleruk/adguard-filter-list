"""Compose profiles from the candidate snapshots. No network access, no wall-clock time."""
import hashlib
import json
from pathlib import Path

from . import fetch, rules

HOMEPAGE = "https://github.com/milleruk/adguard-filter-list"


def read_rules(root, names):
    """Project rule files: one rule per line, with the reason after ' # '."""
    out = []
    for name in names:
        for line in (Path(root) / name).read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line.split(" # ", 1)[0].strip())
    return out


def body_hash(lines):
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def compose(profile, parsed, root, guard=frozenset()):
    """Return (sections, detail). `guard` holds threat-intelligence domains exceptions may not unblock."""
    domains, patterns, exceptions = set(), set(), {}
    for sid in profile["sources"]:
        p = parsed[sid]
        domains |= p.domains
        patterns |= p.patterns
        if profile.get("upstream_exceptions", False):
            for e in p.exceptions:
                exceptions.setdefault(e, sid)
    project = rules.parse("\n".join(read_rules(root, profile.get("block_files", []))), "adblock", True, False, True)
    domains |= project.domains
    patterns |= project.patterns
    denied = set(read_rules(root, profile.get("denied_exception_files", [])))
    unused_denials = sorted(denied - set(exceptions))
    dropped = [dict(rule=e, reason="denied by project review") for e in exceptions if e in denied]
    kept = {e: s for e, s in exceptions.items() if e not in denied}
    for e in list(kept):
        host = rules.exception_host(e)
        if host and any(p in guard for p in rules.parents(host)):
            dropped.append(dict(rule=e, reason="host is on the threat-intelligence list"))
            del kept[e]
    for e in read_rules(root, profile.get("allow_files", [])):
        kept[e] = "project"
    before = len(domains)
    domains = rules.compress(domains)
    # Exceptions from one source that override a deliberate listing by another: reported for review.
    conflicts = []
    for e, sid in sorted(kept.items()):
        host = rules.exception_host(e)
        if host and sid != "project":
            others = [o for o in profile["sources"] if o != sid and any(p in parsed[o].domains for p in rules.parents(host))]
            if others:
                conflicts.append(dict(rule=e, kept_from=sid, also_blocked_by=others))
    sections = (sorted(kept), sorted(patterns), sorted(domains))
    return sections, dict(domains_before_compression=before, dropped_exceptions=sorted(dropped, key=lambda d: d["rule"]),
                          exception_conflicts=conflicts, unused_denials=unused_denials)


def render(profile, sections, sources, version, modified):
    exc, pat, dom = sections
    head = [f"! Title: milleruk AdGuard filter list - {profile['name']}",
            f"! Description: {profile['description']}",
            f"! Homepage: {HOMEPAGE}", "! License: GPL-3.0",
            f"! Profile: {profile['id']}", f"! Version: {version}", f"! Last modified: {modified}",
            f"! Number of entries: {len(exc) + len(pat) + len(dom)}", "! Sources:"]
    head += [f"!   {sources[s]['name']} ({sources[s]['licence']}) {sources[s]['homepage']}" for s in profile["sources"]]
    return head, exc + pat + [f"||{d}^" for d in dom]


def build(sources, profiles, state, dist, root):
    cand, dist = Path(state) / "candidate", Path(dist)
    health = json.loads((cand / "health.json").read_text())
    parsed, meta = {}, {}
    for sid, src in sources.items():
        m = fetch.read_meta(cand, sid)
        if m:
            meta[sid] = m
            parsed[sid] = fetch.parse_source(src, (cand / f"{sid}.txt").read_text(encoding="utf-8"))
    guard = set()
    for sid, src in sources.items():
        if src.get("exception_guard") and sid in parsed:
            guard |= parsed[sid].domains
    dist.mkdir(parents=True, exist_ok=True)
    stats = dict(schema=1, profiles={}, sources={}, reference={})
    built = {}
    for pid, profile in profiles.items():
        missing = [s for s in profile["sources"] if s not in parsed]
        if missing:
            stats["profiles"][pid] = dict(complete=False, missing_sources=missing)
            continue
        sections, detail = compose(profile, parsed, root, guard if profile["type"] == "base" else frozenset())
        modified = max(meta[s]["fetched_at_content"] for s in profile["sources"])
        lines = render(profile, sections, sources, "", "")[1]
        digest = body_hash(lines)
        head, lines = render(profile, sections, sources, f"{modified[:10].replace('-', '.')}-{digest[:8]}", modified)
        data = ("\n".join(head + lines) + "\n").encode()
        tmp = dist / f".{pid}.txt.tmp"
        tmp.write_bytes(data)
        tmp.replace(dist / f"{pid}.txt")
        exc, pat, dom = sections
        built[pid] = sections
        stats["profiles"][pid] = dict(
            complete=True, status=profile["status"], rules=len(lines), domains=len(dom), patterns=len(pat),
            exceptions=len(exc), bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), body_sha256=digest,
            modified=modified, sources=profile["sources"],
            stale_sources=[s for s in profile["sources"] if health[s]["status"] != "fresh"], **detail)
    std = rules.Matcher(built["standard"][2]).domains if "standard" in built else set()
    for sid, src in sources.items():
        p = parsed.get(sid)
        stats["sources"][sid] = dict(
            name=src["name"], role=src["role"], licence=src["licence"], status=health[sid]["status"],
            error=health[sid].get("error"), upstream_modified=meta.get(sid, {}).get("upstream_modified"),
            sha256=meta.get(sid, {}).get("sha256"), rules=p.total if p else 0, exceptions=len(p.exceptions) if p else 0,
            rejected=dict(sorted(p.rejected.items())) if p else {})
        if p and src["role"] == "reference" and std:
            covered = sum(any(x in std for x in rules.parents(d)) for d in p.domains)
            stats["reference"][sid] = dict(domains=len(p.domains), covered_by_standard=covered,
                                           share=round(covered / len(p.domains), 4))
    (dist / "build-stats.json").write_text(json.dumps(stats, indent=1, sort_keys=True) + "\n")
    return stats, built, health
