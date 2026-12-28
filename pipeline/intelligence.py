"""Read-only intelligence derived from the exact assembled subscription files."""
import gzip
import hashlib
import json
from pathlib import Path


def rules_in(path):
    with Path(path).open(encoding="utf-8") as source:
        return {line for raw in source if (line := raw.strip()) and line[0] not in "!#["}


def assemble(directory, state, profiles, checked):
    """Index unique rule strings with a bit per profile, and compare to last validated build."""
    directory, state = Path(directory), Path(state)
    index = {}
    metrics = []
    for i, profile in enumerate(profiles):
        pid = profile["id"]
        current = rules_in(directory / "filters" / f"{pid}.txt")
        prior_path = state / "good/lists" / f"{pid}.txt"
        previous = rules_in(prior_path) if prior_path.is_file() else None
        for rule in current:
            index[rule] = index.get(rule, 0) | (1 << i)
        metrics.append(dict(id=pid, rules=len(current),
                            added=len(current - previous) if previous is not None else None,
                            removed=len(previous - current) if previous is not None else None))
    # Sorted, deterministic, compressed, content-addressed. No source URLs or query data.
    data = gzip.compress("".join(f"{mask:x}\t{rule}\n" for rule, mask in sorted(index.items())).encode(), mtime=0)
    digest = hashlib.sha256(data).hexdigest()
    filename = f"lookup-{digest[:16]}.tsv.gz"
    (directory / filename).write_bytes(data)
    unique = len(index)
    memberships = sum(p["rules"] for p in metrics)
    summary = dict(checked=checked, unique=unique, memberships=memberships,
                   repeated=memberships - unique, held=sum(p["state"] == "held" for p in profiles))
    history_path = state / "good/intelligence-history.json"
    try:
        history = json.loads(history_path.read_text()) if history_path.is_file() else []
        if not isinstance(history, list) or any(
            not isinstance(entry, dict) or not isinstance(entry.get("checked"), str)
            or any(not isinstance(entry.get(k), int) for k in ("unique", "memberships", "repeated", "held"))
            for entry in history
        ):
            history = []
    except (OSError, ValueError):
        # Optional history must never prevent a new release after a corrupt cache.
        history = []
    # One observed validated candidate per UTC day, not fabricated historical data.
    daily = {entry["checked"][:10]: entry for entry in history}
    daily[checked[:10]] = summary
    history = [daily[k] for k in sorted(daily)[-30:]]
    return dict(schema=1, index=dict(file=filename, bytes=len(data), sha256=digest),
                profiles=metrics, summary=summary, history=history)


def remember(state, site):
    """Called only after the AdGuard compatibility gate, alongside existing promotion."""
    status = json.loads((Path(site) / "status.json").read_text())
    if not status.get("live") or not status.get("intelligence"):
        return
    path = Path(state) / "good/intelligence-history.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(status["intelligence"]["history"], indent=1) + "\n")
    tmp.replace(path)
