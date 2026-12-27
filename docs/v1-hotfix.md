# V1 hotfix: restore reviewed exceptions

**Status: for review. Not merged, not published.**

Commit `2e46e95` (11 August 2025) deleted all 318 exception rules from `blocklist`. This branch restores 147.

| Decision | Rules | Reason |
| --- | ---: | --- |
| Restored | 144 | Blocked by V1, still justified, and not listed by HaGeZi Multi, HaGeZi Threat Intelligence or OISD |
| Restored, narrowed | 4 | As above, but limited to the exact host because V1 deliberately blocks subdomains beneath it |
| Held | 73 | Ad or tracking endpoint, independently blocked today, withdrawn upstream, or a VPN/Tor policy question for V2 |
| Not needed | 94 | V1 does not block the host, so the exception changes nothing |
| Rejected | 3 | Broad `.top` exceptions that would unblock arbitrary domains |

One restored rule existed in two spellings, so 148 decisions give 147 rules. Every decision, with its reason and
evidence, is in [`v1-exception-review.csv`](v1-exception-review.csv).

## Evidence

- Compared 1,368,843 hostnames before and after in AdGuard's DNS engine: every V1 domain, today's AdGuard, HaGeZi
  Multi and OISD domains, and a subdomain probe for each exception.
- 270 became unblocked: 135 reviewed hosts, 6 hosts under reviewed wildcard exceptions, and 129 subdomain probes.
- None of the 270 is on HaGeZi Multi or Threat Intelligence. Nothing became newly blocked.

## Merge condition

The production job deletes every line starting `@@` on each run, even when the compile fails. This branch changes
`script.sh` to put the reviewed set back, and the result is stable when run repeatedly. **If the server runs a different
script, the exceptions will vanish within about 12 hours.** Confirm which script it runs before merging.

## Rollback

`git revert <merge commit>` restores the previous list and script.
