# Programme tracker

Updated 27 December 2026.

| Phase | Status | Next gate |
| --- | --- | --- |
| 0 Discovery | Accepted | |
| 1 Build architecture | Accepted | |
| 2 Filtering profiles | Accepted | |
| 3 Quality assurance | Automated tests complete; private trial ready | Trial results |
| 4 Publication | Prepared, switched off | Owner approval, by stage in LAUNCH.md |

## Phase 3

| Item | Status | Evidence |
| --- | --- | --- |
| Four AdGuard Home versions | Done | `tests/launch_check.py` |
| Selected-device trial and rollback | Tool tested; trial not started | `docs/TRIAL.md`, `tools/millerdns_trial.py` |
| Migration and rollback at the same address | Rehearsed locally | `tests/launch_check.py` |
| Banking exceptions | Purpose verified; apps not tested | `docs/BANKING.md` |
| Domain, HTTPS and DNS | Domain verified; Cloudflare proxy must be turned off; Pages not enabled | `docs/DOMAIN.md` |
| Real apps, TVs, consoles | Outstanding | Trial checklist |

## Phase 2

| Item | Status | Evidence |
| --- | --- | --- |
| Branches pushed and verified | Done | Commits matched `fcf614b` and `c7663fa` |
| CI for both branches | Done | `V2 checks` workflow, jobs `checks` and `hotfix` |
| Facebook sign-in in Ultimate | Fixed | `rules/allow-ultimate.txt`, `facebook-signin.txt` fixture |
| Adult, Gambling and Dating split; Family combined | Done | `config/profiles.json`, category fixtures |
| One address per list | Done, not live | `docs/PROFILES.md`; tested by subscription over HTTP |
| Inheritance, conflicts and combinations | Done | `tests/agh_compat.py` |
| MillerDNS branding | Done | List titles, dashboard, docs |
| Dashboard | Done, not live | `site/`, `tests/dashboard_check.py` |

## Open issues

| No. | Issue | Owner | Phase |
| --- | --- | --- | --- |
| 2 | Server may run a script that is not in the repository | Project owner | 1 |
| 7 | App and device behaviour is untested beyond DNS | V2 and project owner | 3 |
| 8 | Bank exceptions need testing with real bank sign-ins | Project owner | 3 |
| 11 | Turn off the Cloudflare proxy on `dns.miller.host` | Project owner | 4 |
| 9 | `v2-build.yml` cannot run until it is on `main` | V2 | 4 |
| 10 | Pages, the `production` environment and the two switches need setting up | Project owner | 4 |

Closed: 1 (push access), 3 (Ultimate and Facebook), 4 (upstream exceptions), 5 (list addresses), 6 (dating bundled with adult).
