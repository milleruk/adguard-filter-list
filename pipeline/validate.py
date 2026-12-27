"""Release gates. Any error blocks publication; warnings are reported."""
import re
from pathlib import Path

from . import rules

MAX_FILE = 50 * 1024 * 1024


def read_fixture(path):
    out = []
    for line in Path(path).read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            out.append(line)
    return out


def baseline(path):
    """Read a previously published V2 list: (profile, rule count, exception count), or None."""
    path = Path(path)
    if not path.is_file():
        return None
    profile, count, exc = None, 0, 0
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.startswith("! Profile: "):
                profile = line.split(": ", 1)[1].strip()
            elif line.strip() and not line.startswith("!"):
                count += 1
                exc += line.startswith("@@")
    return dict(profile=profile, rules=count, exceptions=exc)


def validate_profile(profile, stats, sections, health, root, base=None):
    errors, warnings = [], []
    if not stats.get("complete"):
        return [f"incomplete: missing sources {', '.join(stats['missing_sources'])}"], []
    exc, pat, dom = sections[:3]
    n = stats["rules"]
    for sid in profile["sources"]:
        h = health[sid]
        if h["status"] == "expired":
            errors.append(f"{sid}: last known good copy is {h['age_days']} days old ({h['error']})")
        elif h["status"] == "last_known_good":
            warnings.append(f"{sid}: using last known good copy ({h['error']})")
    if n < profile["min_rules"]:
        errors.append(f"{n} rules, below the floor of {profile['min_rules']}")
    if profile.get("max_rules") and n > profile["max_rules"]:
        errors.append(f"{n} rules, above the ceiling of {profile['max_rules']}")
    if len(exc) < profile.get("min_exceptions", 0):
        errors.append(f"{len(exc)} exceptions, below the floor of {profile['min_exceptions']}")
    if stats["bytes"] > MAX_FILE:
        errors.append("file is larger than 50 MiB")
    for rule in exc + pat:
        reason = rules.check_pattern(rule[2:] if rule.startswith("@@") else rule)
        if reason:
            errors.append(f"unusable rule ({reason}): {rule}")
    if profile["type"] == "addon" and exc:
        errors.append("add-on lists must not contain exceptions: AdGuard Home applies them to every list")
    protected = set(read_fixture(Path(root) / "config/protected-domains.txt"))
    hit = sorted(protected & set(dom))
    if hit:
        errors.append(f"blocks protected domains: {', '.join(hit[:10])}")
    matcher = rules.Matcher(dom, pat, exc)
    for name in profile.get("must_allow", []):
        for path in sorted(Path(root).glob(name)):
            for host in read_fixture(path):
                verdict, rule = matcher.match(host)
                if verdict == "block":
                    errors.append(f"{path.stem}: blocks {host} via {rule}")
    for name in profile.get("must_block", []):
        for path in sorted(Path(root).glob(name)):
            for host in read_fixture(path):
                verdict, rule = matcher.match(host)
                if verdict != "block":
                    errors.append(f"{path.stem}: does not block {host}")
    guarded = stats.get("addon_overrides", {}).get("shield")
    if guarded:
        errors.append(f"exceptions would override MillerDNS Shield: {', '.join(guarded[:5])}")
    if base and base["profile"] == profile["id"]:
        change = n / max(base["rules"], 1) - 1
        if abs(change) > profile.get("block_change", 0.25):
            errors.append(f"rule count changed by {change:+.1%} against the published list")
        elif abs(change) > profile.get("warn_change", 0.10):
            warnings.append(f"rule count changed by {change:+.1%} against the published list")
        if base["exceptions"] and len(exc) < base["exceptions"] * 0.5:
            errors.append(f"exceptions fell from {base['exceptions']} to {len(exc)}")
    return errors, warnings


def validate_all(profiles, stats, built, health, root, published=None):
    report = {}
    for pid, profile in profiles.items():
        base = baseline(Path(published) / f"{pid}.txt") if published else None
        e, w = validate_profile(profile, stats["profiles"][pid], built.get(pid), health, root, base)
        report[pid] = dict(passed=not e, required=profile.get("required", False), errors=e, warnings=w)
    return report


def markdown(stats, report, health):
    icon = {True: "PASS", False: "FAIL"}
    out = ["## Profiles", "", "| Profile | Gate | Rules | Exceptions | Size |", "| --- | --- | ---: | ---: | ---: |"]
    for pid, r in report.items():
        s = stats["profiles"][pid]
        out.append(f"| {pid} | {icon[r['passed']]} | {s.get('rules', 0):,} | {s.get('exceptions', 0)} | {s.get('bytes', 0) / 1048576:.1f} MiB |")
    out += ["", "## Sources", "", "| Source | Status | Rules | Upstream updated | Problem |", "| --- | --- | ---: | --- | --- |"]
    for sid, s in stats["sources"].items():
        out.append(f"| {sid} | {s['status']} | {s['rules']:,} | {(s['upstream_modified'] or 'not stated')[:10]} | {s['error'] or ''} |")
    notes = [f"- **{pid}** {kind}: {m}" for pid, r in report.items() for kind in ("errors", "warnings") for m in r[kind][:20]]
    if notes:
        out += ["", "## Messages", ""] + [re.sub(r"[|]", r"\\|", n) for n in notes]
    return "\n".join(out) + "\n"
