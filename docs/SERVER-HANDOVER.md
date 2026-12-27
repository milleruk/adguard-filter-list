# Production server: investigation and handover

**Nothing on the server has been changed or disabled. Part 1 only reads.**

## What is known from the repository

| Dependency | Evidence | Confidence |
| --- | --- | --- |
| Working copy at `/home/adguard-filter-list/` | `script.sh` | Likely |
| An older copy at `/opt/adguard-filter-list/` | `script.sh` before 11 August 2025 | Possible |
| Global `hostlist-compiler` in `/usr/local/bin` | `script.sh` | Likely; version unknown, last good build used 1.0.29 |
| Twice-daily job at about 01:00 and 13:00 UTC | Commit times since August 2025 | Confirmed; scheduler unknown |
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

## Part 3: controlled handover (needs approval, in this order)

1. Tag the current list: `git tag v1-final 47a7ee5 && git push origin v1-final`. Use the newer commit if the hotfix is merged.
2. Merge V2 with both `MILLERDNS_PAGES_ENABLED` and `V2_PUBLISH_ENABLED` unset. Scheduled builds run and report, but nothing publishes.
3. Watch at least seven clean daily runs.
4. Pause the server job by commenting out its schedule. Keep the script and folder.
5. Wait 24 hours and confirm that no commits arrive from the server.
6. Create the `production` environment with the owner as required reviewer, then set `V2_PUBLISH_ENABLED` to `true`.
7. Start the workflow by hand with **first_migration** ticked and approve it.
8. Check the public URL in a real AdGuard Home.
9. After 30 clean days, revoke the server's GitHub credential and archive its files.

Never let both publish at once. The server runs `git add *` and pushes to `main`, so it could overwrite or block V2.
