"""Assemble the GitHub Pages site: the lists, their checksums, status data and the dashboard."""
import hashlib
import json
import re
import shutil
from pathlib import Path

from . import config, fetch, intelligence, validate


class SiteError(Exception):
    pass


def header(path):
    out = {}
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if not line.startswith("!"):
                break
            key, _, value = line[2:].partition(": ")
            out[key] = value.strip()
    return out


def keep_only(html, stage):
    """Keep the text marked for this stage and drop the other, so the page is right even without JavaScript."""
    other = "live" if stage == "preview" else "preview"
    html = re.sub(rf"<!--{other}-->.*?<!--/{other}-->", "", html, flags=re.S)
    return re.sub(rf"<!--/?{stage}-->", "", html)


def original_is_standard(root):
    """Whether the original address (blocklist on main) already serves MillerDNS Standard."""
    base = validate.baseline(Path(root) / "blocklist")
    return bool(base and base["profile"] == "standard")


def assemble(sources, profiles, root, state, dist, out, run_url="", commit="", now=None, live=False, preview=False):
    """A public preview shows everything except the lists: no files, checksums or addresses are written.

    Otherwise every list is either this build's, if it passed, or its last published copy, marked as held."""
    if live and preview:
        raise SiteError("a site cannot be both live and a preview")
    root, dist, out = Path(root), Path(dist), Path(out)
    cfg = config.site(root)
    report = json.loads((dist / "validation.json").read_text())
    stats = json.loads((dist / "build-stats.json").read_text())
    health = json.loads((Path(state) / "candidate/health.json").read_text())
    for pid, p in profiles.items():
        if (preview or p.get("required")) and not report[pid]["passed"]:
            raise SiteError(f"{pid} did not pass validation")
    tmp = out.with_name(out.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(root / "site", tmp)
    for page in tmp.glob("*.html"):
        text = keep_only(page.read_text(encoding="utf-8"), "preview" if preview else "live")
        for asset in ("style.css", "app.js", "intelligence.css", "intelligence.js"):  # a new version gets a new address, so browsers never mix old and new
            if (tmp / asset).is_file():
                mark = hashlib.sha256((tmp / asset).read_bytes()).hexdigest()[:10]
                text = text.replace(f'{asset}"', f'{asset}?v={mark}"')
        page.write_text(text, encoding="utf-8")
    if not preview:
        (tmp / "filters").mkdir()
    listed, sums = [], []
    for pid, p in profiles.items():
        passed = report[pid]["passed"]
        src = dist / f"{pid}.txt" if passed else Path(state) / "good/lists" / f"{pid}.txt"
        if not src.is_file():
            raise SiteError(f"{pid} failed validation and has no earlier published copy")
        data = src.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if passed and digest != stats["profiles"][pid]["sha256"]:
            raise SiteError(f"{pid} does not match the checksum recorded at build time")
        if not preview:
            (tmp / "filters" / f"{pid}.txt").write_bytes(data)
        sums.append(f"{digest}  {pid}.txt")
        head, base = header(src), validate.baseline(src)
        listed.append(dict(
            id=pid, name=p["name"], type=p["type"], description=p["description"], audience=p["audience"],
            includes=p["includes"], url=f"{cfg['base_url']}/filters/{pid}.txt", state="passed" if passed else "held",
            problem=None if passed else report[pid]["errors"][0], rules=base["rules"], exceptions=base["exceptions"],
            bytes=len(data), sha256=digest, version=head["Version"], updated=head["Last modified"],
            sources=[s for s in p["sources"]]))
    if preview:
        for p in listed:
            for key in ("url", "sha256", "version"):
                del p[key]
            p["state"] = "not available"
    else:
        (tmp / "filters/SHA256SUMS").write_text("\n".join(sums) + "\n")
    status = dict(
        schema=1, name=cfg["name"], live=live, preview=preview, migrated=original_is_standard(root), legacy_url=cfg["legacy_url"], repository=cfg["repository"],
        checked=(now or fetch.utcnow()).isoformat(), run_url=run_url, commit=commit, profiles=listed,
        totals=dict(rules=sum(p["rules"] for p in listed), source_rules=sum(s["rules"] for s in stats["sources"].values()),
                    hosts_tested=len({h for pat in profiles["standard"].get("must_allow", []) for f in root.glob(pat)
                                      for h in validate.read_fixture(f)})),
        sources=[dict(id=sid, name=s["name"], homepage=s["homepage"], licence=s["licence"], role=s["role"],
                      status=health[sid]["status"], problem=health[sid].get("error"), rules=stats["sources"][sid]["rules"],
                      updated=stats["sources"][sid]["upstream_modified"]) for sid, s in sources.items()])
    if live:
        status["intelligence"] = intelligence.assemble(tmp, state, listed, status["checked"])
    if preview:
        del status["legacy_url"], status["migrated"]
        status["note"] = "Validation results from a test build. Not live figures. No list is available yet."
    (tmp / "status.json").write_text(json.dumps(status, indent=1) + "\n")
    (tmp / ".nojekyll").touch()
    shutil.rmtree(out, ignore_errors=True)
    tmp.replace(out)
    return status
