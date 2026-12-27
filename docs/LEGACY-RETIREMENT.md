# Retiring the legacy job

**Completed on 27 December 2026.** The owner ran it and all 11 checks passed, then passed again after a disk expansion. Still to do:
copy the backup off the server, and repeat `verify` after 24 hours.

The procedure used [`tools/legacy-retire.sh`](../tools/legacy-retire.sh), one step
at a time, as root on the server. No operating system upgrade is needed.

## Why it must stop before V2 is merged

The old script pulls `main`, tries to compile, removes every `@@` line, commits and pushes. It carries on when compiling fails.
In a rehearsal, one run after V2 Standard was live removed all 212 exceptions from the published list.

Stopping it does not change what subscribers receive. `blocklist` itself has not changed since August 2025, and its data dates
from December 2024. Only `invalid_domains.txt` stops updating.

## Steps

Start at about ten past the hour. Runs start on the hour and have been finishing about four minutes later. If `check` reports a run over an hour old, do steps 3 and 4; otherwise skip them.

| Step | Command | Changes |
| --- | --- | --- |
| 1 | `bash legacy-retire.sh check` | Nothing. Continue only if it says READY. |
| 2 | `bash legacy-retire.sh disable` | Saves the crontab and script, then comments out one crontab line |
| 3 | `bash legacy-retire.sh stuck` | Nothing. Shows the stuck run and the exact command to end it. |
| 4 | `bash legacy-retire.sh terminate PID...` | Blocks pushes, then ends that one run |
| 5 | `bash legacy-retire.sh drain` | Nothing. Waits for a normal run to finish; never kills it. |
| 6 | `bash legacy-retire.sh backup` | Writes a checked archive to `/root/legacy-retirement` |
| 7 | `bash legacy-retire.sh guard` | Blocks pushes from the old copy, if step 4 has not already |
| 8 | `bash legacy-retire.sh verify` | Nothing. Must say PASSED. Repeat after 24 hours. |

The working copy is archived after the drain, so it is not copied while a run is writing to it.

## Ending a stuck run

**Never end only the compiler.** The script has `|| true` after its pipeline, so when the compiler exits it carries on: it strips
the list, commits and pushes. In rehearsal, ending only Node caused a push to `main`.

`terminate` does this instead:

1. Refuses unless the schedule is off, the listed IDs are exactly the whole process tree and the whole session, the run is over an
   hour old and idle, no other legacy run is active, and neither Git nor AdGuard Home is in the tree.
2. Saves details of the stuck run to `stuck-run.txt`.
3. Blocks pushes.
4. Freezes every process with `SIGSTOP` and confirms that all are stopped.
5. Ends the shell and script with `SIGKILL`, and confirms that they are gone.
6. Ends the compiler and its helpers while they are still frozen, so `sort` cannot write to `invalid_domains.txt`.
7. Confirms that nothing was committed, staged, written or pushed, and that AdGuard Home did not restart.

An ordinary `kill` is not used, because it lets a process react.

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

1. The server uses Git's `store` helper over HTTPS, so expect a token in `/root/.git-credentials`. `check` shows its type, not its value.
2. On GitHub, find it: **Settings**, **Developer settings**, **Personal access tokens**; or **SSH and GPG keys**; or **Deploy keys**
   in the repository. Check when it was last used.
3. Make sure nothing else uses it, then revoke it on GitHub.
4. Remove only the GitHub line from that file.

V2 does not need a stored credential. GitHub gives each run its own short-lived one.
