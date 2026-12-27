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
| Domain, HTTPS and DNS | Live with the coming-soon page only | `docs/DOMAIN.md` |
| Real apps, TVs, consoles | Outstanding | Trial checklist |

## Phase 4: server

| Item | Status | Evidence |
| --- | --- | --- |
| Legacy job retired | Done 27 December 2026 | Owner ran `legacy-retire.sh`; all 11 checks passed |
| Public list and `main` after retirement | Unchanged at 22:44 UTC | Checked from GitHub: `main` at `554db91`, 1,041,358 rules |
| Server disk | Expanded from 20 to 25 GiB; 5.8 GB free, 76% used | Reported by the owner; all 11 checks passed again |
| Retirement backup | Intact on the server; external copy outstanding | Reported by the owner |
| Coming-soon page | Live over HTTPS since 27 December 2026 | Checked from outside; all 14 list addresses return the "not found" page |
| V2 merge and list publication | Not authorised | |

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
| 13 | Copy the retirement backup off the server | Project owner | 4 |
| 14 | Repeat `legacy-retire.sh verify` 24 hours after retirement | Project owner | 4 |
| 15 | Find what is using the server's disk space | Project owner | 4 |
| 16 | Revoke the server's GitHub credential after seven clean V2 builds | Project owner | 4 |
| 7 | App and device behaviour is untested beyond DNS | V2 and project owner | 3 |
| 8 | Bank exceptions need testing with real bank sign-ins | Project owner | 3 |
| 9 | `v2-build.yml` cannot run until it is on `main` | V2 | 4 |
| 10 | Pages, the `production` environment and the two switches need setting up | Project owner | 4 |

Closed: 1 (push access), 2 (server investigation), 3 (Ultimate and Facebook), 4 (upstream exceptions), 5 (list addresses), 6 (dating bundled with adult), 11 (Cloudflare proxy), 12 (server job retired).
