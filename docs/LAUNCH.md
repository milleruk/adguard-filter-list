# Launch plan

Each stage needs the owner's approval. Stages 1 to 4 do not change what current subscribers receive.

| Stage | Action | Ready when | Undo |
| --- | --- | --- | --- |
| 1 | Merge V2 into `main`, both switches unset | Trial passed; server job understood | Revert the merge |
| 2 | Seven clean daily builds | Every run green | n/a |
| 3 | DNS, HTTPS and Pages ([DOMAIN.md](DOMAIN.md)) | Domain verified | Switch Pages off |
| 4 | Announce the change; wait at least 14 days | Add-ons live at `/filters/` | Withdraw the notice |
| 5 | Pause the server job; wait 24 hours | No commits from the server | Turn it back on |
| 6 | Replace the original list: `V2_PUBLISH_ENABLED`, first migration | Notice period over | [ROLLBACK.md](ROLLBACK.md) |
| 7 | Retire the server job and its credential | 30 clean days | n/a |

## One-off setup

- [ ] Tag the last V1 commit `v1-final`
- [ ] Create the `production` environment, with the owner as required reviewer
- [ ] Limit the `github-pages` environment to `main`
- [ ] Create the `false positive` label
- [ ] Set `"live": true` in `config/site.json` at stage 3, which removes the preview banner
- [ ] Set the repository's website to `https://dns.miller.host`

## Do not launch if

- A list, or its AdGuard Home test, fails
- The trial finds an unresolved fault in banking, sign-in, updates or streaming
- The server job is still running at stage 6
- HTTPS is not enforced

## Handling reports

1. Confirm the name and rule against the current list.
2. Prefer an exact exception (`@@|host^`). Add the reason, and a test in `tests/fixtures/allow/`.
3. If the source list is wrong, report it there too.
4. Do not unblock names that only serve ads or tracking. Explain how to allow them locally.
5. Aim to answer within three days. Remove personal details that people post by mistake.
