# Production server: investigation and handover

**Nothing on the server has been changed or disabled. Part 1 only reads.**

## What is known from the repository

| Dependency | Evidence | Confidence |
| --- | --- | --- |
| Working copy at `/home/adguard-filter-list/` | `script.sh` | Likely |
| An older copy at `/opt/adguard-filter-list/` | `script.sh` before 11 August 2025 | Possible |
| Global `hostlist-compiler` in `/usr/local/bin` | `script.sh` | Likely; version unknown, last good build used 1.0.29 |
| Hourly job in root's crontab | Reported by the owner | Confirmed |
| Stored GitHub credential with write access to `main` | Commits are pushed as MillerUk | Confirmed; type unknown |
| Code that writes `invalid_domains.txt` | No file in the repository creates it | Confirmed missing from version control |
| Hosts named `agh` and `milkyway` | Early commit author addresses | Historical only |

## Part 1: find the job (read-only)

Run [`tools/server-check.sh`](../tools/server-check.sh) as root. It only reads. It masks tokens, passwords, email and IP
addresses, but **read the output before sharing it**.

```bash
sudo bash server-check.sh > server-check.txt 2>&1
less server-check.txt
```

## Part 2: what to send back

1. The scheduler entry and the user it runs as
2. The script it runs, and any difference from the repository
3. The script that writes `invalid_domains.txt`
4. The credential type (deploy key, personal token or other), not its value
5. Whether anything else on the server reads that folder

## Part 3: handover

The investigation is complete and the job was retired on 27 December 2026. It was one hourly line in root's crontab, with its output
discarded. The local script differs
from the repository, ignores compile failures and has no lock. There is also an untracked `data/` folder.

Most runs find nothing to commit, which is why commits usually appear only twice a day.

See [LEGACY-RETIREMENT.md](LEGACY-RETIREMENT.md), then [LAUNCH.md](LAUNCH.md). The old job must stay off once V2 is merged.
