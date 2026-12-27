# Retiring the legacy job

**For approval. Nothing here has been run on the server.** Use [`tools/legacy-retire.sh`](../tools/legacy-retire.sh), one step
at a time, as root on the server. No operating system upgrade is needed.

## Why it must stop before V2 is merged

The old script pulls `main`, tries to compile, removes every `@@` line, commits and pushes. It carries on when compiling fails.
In a rehearsal, one run after V2 Standard was live removed all 212 exceptions from the published list.

Stopping it does not change what subscribers receive. `blocklist` itself has not changed since August 2025, and its data dates
from December 2024. Only `invalid_domains.txt` stops updating.

## Steps

Start at about ten past the hour. Runs start on the hour and have been finishing about four minutes later.

| Step | Command | Changes |
| --- | --- | --- |
| 1 | `bash legacy-retire.sh check` | Nothing. Continue only if it says READY. |
| 2 | `bash legacy-retire.sh disable` | Saves the crontab and script, then comments out one crontab line |
| 3 | `bash legacy-retire.sh drain` | Nothing. Waits for a run in progress; never kills it. |
| 4 | `bash legacy-retire.sh backup` | Writes a checked archive to `/root/legacy-retirement` |
| 5 | `bash legacy-retire.sh guard` | Adds one Git hook that blocks pushes from the old copy |
| 6 | `bash legacy-retire.sh verify` | Nothing. Must say PASSED. Repeat after 24 hours. |

The working copy is archived after the drain, so it is not copied while a run is writing to it.

## If a run will not finish

`drain` gives up after 30 minutes and lists what is running. Look at it with `ps -o pid,etime,args -p PID`. If it has been stuck
for more than an hour, stop only the listed process IDs with `kill PID`, then run `drain` again. Never use `killall` or `pkill node`.

## Rollback

`bash legacy-retire.sh rollback` removes the hook and restores the crontab line. It keeps the backup.

It refuses once V2 is on `main`, because the old job would damage V2. From then on, use [ROLLBACK.md](ROLLBACK.md) for the list,
or revert the merge first.

## Working copy and the V2 merge

- The merge happens on GitHub. Do not pull, reset, clean or merge in the old working copy.
- `data/` stays where it is and is also in the archive. Do not commit it: nobody has reviewed its contents for publication.
- Before merging, confirm that `main` has not moved since the drain, and that V2 still merges without conflicts.

## Restored containers

A container restored from an older backup brings back the active crontab line, without the hook. Run `check` before connecting it to
the internet for long, and before the next hour starts. Revoking the credential is the only complete protection.

## Credential

Revoke it after V2 is merged and seven daily builds are clean. After the merge the old job must not run again, so the credential
has no rollback value.

1. Run `check` and note the credential type. Its value stays hidden.
2. On GitHub, find it: **Settings**, **Developer settings**, **Personal access tokens**; or **SSH and GPG keys**; or **Deploy keys**
   in the repository. Check when it was last used.
3. Make sure nothing else uses it, then revoke it on GitHub.
4. Remove it from the server.

V2 does not need a stored credential. GitHub gives each run its own short-lived one.
