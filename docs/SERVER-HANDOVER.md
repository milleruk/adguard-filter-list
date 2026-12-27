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

Run as root, or with `sudo`, and keep the output. **Check it for tokens before sharing it.**

```bash
# Which machine is this, and is the working copy here?
hostname; date -u; timedatectl | grep 'Time zone'
ls -ld /home/adguard-filter-list /opt/adguard-filter-list 2>/dev/null

# Scheduler: cron
for u in $(cut -d: -f1 /etc/passwd); do crontab -l -u "$u" 2>/dev/null | sed "s/^/$u: /"; done | grep -v ': #'
grep -rn 'adguard\|hostlist\|script.sh' /etc/cron* /var/spool/cron 2>/dev/null

# Scheduler: systemd, containers
systemctl list-timers --all --no-pager
grep -rln 'adguard-filter\|hostlist-compiler' /etc/systemd /usr/lib/systemd 2>/dev/null
docker ps -a --format '{{.Names}} {{.Image}} {{.Status}}' 2>/dev/null

# The code that writes invalid_domains.txt
grep -rIl --exclude-dir=node_modules --exclude-dir=.git 'invalid_domains' /home /opt /root /usr/local /etc 2>/dev/null

# Does the server run the repository's script unmodified?
cd /home/adguard-filter-list
git status --short; git log -1 --oneline; git diff HEAD -- script.sh hostlist-compiler-config.json
sha256sum script.sh    # repository version: 55238410a4b4e42d1a1641c9c6129f59635f64a7b432c7aa8775fc8509f92f5d

# Tool versions
hostlist-compiler --version; node --version; npm ls -g --depth=0

# How it authenticates. Prints the type only, with any embedded token masked.
git remote get-url origin | sed -E 's#//[^@/]+@#//***@#'
git config --get credential.helper; ls -l ~/.ssh/*.pub 2>/dev/null

# Recent runs
journalctl -u cron -u crond --since '2 days ago' --no-pager 2>/dev/null | grep -i 'adguard\|script' | tail -20
```

To see why the compile fails without touching the live folder:

```bash
T=$(mktemp -d); cp /home/adguard-filter-list/hostlist-compiler-config.json "$T"; cd "$T"
hostlist-compiler -c hostlist-compiler-config.json -o test.txt > run.log 2>&1; echo "exit $?"; tail -5 run.log
```

## Part 2: what to send back

1. The scheduler entry and the user it runs as
2. The script it runs, and any difference from the repository
3. The script that writes `invalid_domains.txt`
4. The credential type (deploy key, personal token or other), not its value
5. Whether anything else on the server reads that folder

## Part 3: controlled handover (needs approval, in this order)

1. Tag the current list: `git tag v1-final 47a7ee5 && git push origin v1-final`. Use the newer commit if the hotfix is merged.
2. Merge V2 with `V2_PUBLISH_ENABLED` unset. Scheduled builds run and report, but nothing publishes.
3. Watch at least seven clean daily runs.
4. Pause the server job by commenting out its schedule. Keep the script and folder.
5. Wait 24 hours and confirm that no commits arrive from the server.
6. Create the `production` environment with the owner as required reviewer, then set `V2_PUBLISH_ENABLED` to `true`.
7. Start the workflow by hand with **first_migration** ticked and approve it.
8. Check the public URL in a real AdGuard Home.
9. After 30 clean days, revoke the server's GitHub credential and archive its files.

Never let both publish at once. The server runs `git add *` and pushes to `main`, so it could overwrite or block V2.
