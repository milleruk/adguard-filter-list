# Launch plan

Each stage needs the owner's approval. Stages 0 to 4 do not change what current subscribers receive.

| Stage | Action | Ready when | Undo |
| --- | --- | --- | --- |
| 0 | **Done; 24-hour check and external backup outstanding.** Retire the server job ([LEGACY-RETIREMENT.md](LEGACY-RETIREMENT.md)); verify again after 24 hours | Procedure approved | `legacy-retire.sh rollback`, until stage 1 |
| 1 | Merge V2 into `main`, both switches unset | Trial passed; stage 0 verified after 24 hours; backup copied off the server | Revert the merge |
| 2 | Seven clean daily builds | Every run green | n/a |
| 3 | Replace the preview with the live dashboard and lists ([DOMAIN.md](DOMAIN.md)) | Domain verified | Switch Pages off |
| 4 | Announce the change; wait at least 14 days | Add-ons live at `/filters/` | Withdraw the notice |
| 5 | Confirm that the server job is still off | `verify` passes | n/a |
| 6 | Replace the original list: `V2_PUBLISH_ENABLED`, first migration | Notice period over | [ROLLBACK.md](ROLLBACK.md) |
| 7 | Archive the server's old files; its credential is revoked after stage 2 | 30 clean days | n/a |

## Approved public beta exception — 27 December 2026

The owner approved an accelerated, opt-in public beta after the redesigned site passed local checks. The owner confirmed the private legacy backup was copied off-container and checksums verified, HTTPS is enforced, and both publishing variables are unset. The main branch has been confirmed unchanged since retirement. Merge only after the integrated V2 dashboard passes CI. Enable `MILLERDNS_PAGES_ENABLED` alone; keep `V2_PUBLISH_ENABLED` unset. Keep the public beta label until migration. Run the 24-hour retirement verification as originally planned, monitor seven daily builds, and finish real-device sign-in, banking, updates and streaming checks before declaring a stable release or changing the original URL. The original 14-day announcement and approval gates still apply to migration.

## One-off setup

- [ ] Tag the last V1 commit `v1-final`
- [ ] Create the `production` environment, with the owner as required reviewer
- [ ] At stage 3, limit the `github-pages` environment to `main`. Until then it allows only `landing`
- [ ] Create the `false positive` label
- [ ] Set the repository's website to `https://dns.miller.host`

## Do not launch if

- A list, or its AdGuard Home test, fails
- The trial finds an unresolved fault in banking, sign-in, updates or streaming
- The server job is running, or has pushed to `main` since stage 0
- HTTPS is not enforced

## Handling reports

1. Confirm the name and rule against the current list.
2. Prefer an exact exception (`@@|host^`). Add the reason, and a test in `tests/fixtures/allow/`.
3. If the source list is wrong, report it there too.
4. Do not unblock names that only serve ads or tracking. Explain how to allow them locally.
5. Aim to answer within three days. Remove personal details that people post by mistake.
