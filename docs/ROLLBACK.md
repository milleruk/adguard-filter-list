# Rollback

The public URL serves `blocklist` from `main`, so rollback is one ordinary commit. History is never rewritten.
AdGuard Home installs pick it up at their next filter update.

## Automatic protection

A failed build changes nothing: the publish job does not run, and the list already on `main` stays live.

## Return to the previous V2 build

```bash
gh variable set V2_PUBLISH_ENABLED --body false     # first, or the next build republishes
git checkout main && git pull
git log --oneline -5 -- blocklist                   # find the last good commit
git checkout <good-commit> -- blocklist
git commit -m "Roll back blocklist to <good-commit>" && git push
```

## Return to V1

As above, using `git checkout v1-final -- blocklist`.

## Afterwards

1. Confirm the result: `curl -sL 'https://github.com/milleruk/adguard-filter-list/blob/main/blocklist?raw=true' | head -8`
2. Add the hostname that broke to `tests/fixtures/allow/`, so the same fault cannot pass again.
3. Fix it in `rules/allow.txt` or `rules/exceptions-denied.txt`, wait for the checks to pass, then turn publishing back on.

`test_rollback_restores_v1_byte_for_byte` runs this procedure in a scratch repository on every build.
