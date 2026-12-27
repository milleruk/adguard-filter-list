# MillerDNS pipeline

Python 3.11 or later, standard library only.

```
fetch -> candidate/ -> build -> validate -> AdGuard Home test -> promote -> good/
            ^                                                        |
            +------------ last known good copy, on failure ----------+
                                                  site -> GitHub Pages (off by default)
                                                  publish (off by default) -> blocklist
```

| Command | Purpose |
| --- | --- |
| `python -m pipeline run` | Fetch, build and validate into `dist/` |
| `python -m pipeline build` | Rebuild from saved copies, with no network |
| `python -m pipeline site` | Assemble the dashboard and lists into `site_out/` |
| `python -m pipeline site --preview` | Assemble the public preview, which contains no lists or addresses |
| `python -m pipeline promote` | Save the current copies as last known good; refuses if a gate failed |
| `python -m pipeline publish --target blocklist` | Place Standard; refuses unless switched on and passed |
| `python -m unittest` | Unit and failure-injection tests |
| `python tests/agh_compat.py --site site_out` | Subscribe the real AdGuard Home to every list and resolve fixtures |
| `python tests/dashboard_check.py site_out` | Test the dashboard in a browser |

## Source checks

A download is refused, and the last known good copy used, when it fails, is cut short, is a web page, has too few usable
rules, has fewer entries than its header declares, shrinks or grows past its limit, or has gone stale upstream. A last
known good copy expires after 14 days, and the build then fails.

To accept a genuine large change, set `"accept_rebaseline": true` on the source for one build, then remove it.

## Release gates

Every required source present; rule floors and ceilings; minimum exceptions; DNS syntax only; no protected domain
blocked; every fixture satisfied; no more than 25% change against the published list (warning at 10%).

## Exceptions

AdGuard Home applies an exception in any list to every list. So:

- add-on lists carry no exceptions
- an upstream exception is dropped if its host is on the threat-intelligence list
- `rules/exceptions-denied.txt` drops upstream exceptions that would unblock ad networks
- `rules/allow.txt` holds the project's own, each with a reason
- exceptions that override another source's listing are reported in `build-stats.json` for review

## Reproducibility

The version and date come from the content, not the clock. The same saved copies always give identical bytes. If no
rule changed, nothing is written and nothing is committed.

`dist/` and `state/` are never committed. Only `blocklist` will be, on publication.

## Why an empty list must never be served

Tested on four AdGuard Home versions: if a list address returns an error or a web page, AdGuard Home keeps the last good copy.
If it returns an **empty file**, AdGuard Home accepts it and blocks nothing. The minimum-rule gates exist to prevent this.
